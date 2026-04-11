import logging
import hmac
import hashlib
import json
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
import httpx

from app.models.webhook import WebhookChannel, WebhookLog, WebhookStatus
from app.schemas.webhook import WebhookChannelCreate, WebhookChannelUpdate, WebhookTestRequest

logger = logging.getLogger(__name__)


class WebhookService:
    """Webhook 服务"""

    async def create_channel(
        self, db: AsyncSession, user_id: int, channel_data: WebhookChannelCreate
    ) -> WebhookChannel:
        """创建 Webhook 渠道"""
        channel = WebhookChannel(
            user_id=user_id,
            name=channel_data.name,
            url=str(channel_data.url),
            method=channel_data.method,
            headers=channel_data.headers or {},
            secret=channel_data.secret,
            description=channel_data.description,
        )
        db.add(channel)
        await db.commit()
        await db.refresh(channel)
        logger.info(f"Created webhook channel: {channel.name} for user {user_id}")
        return channel

    async def get_channels(
        self, db: AsyncSession, user_id: int, skip: int = 0, limit: int = 100
    ) -> List[WebhookChannel]:
        """获取用户的所有 Webhook 渠道"""
        result = await db.execute(
            select(WebhookChannel)
            .where(WebhookChannel.user_id == user_id)
            .order_by(desc(WebhookChannel.created_at))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_channel(
        self, db: AsyncSession, channel_id: int, user_id: int
    ) -> Optional[WebhookChannel]:
        """获取单个 Webhook 渠道"""
        result = await db.execute(
            select(WebhookChannel).where(
                WebhookChannel.id == channel_id, WebhookChannel.user_id == user_id
            )
        )
        return result.scalar_one_or_none()

    async def update_channel(
        self,
        db: AsyncSession,
        channel_id: int,
        user_id: int,
        channel_data: WebhookChannelUpdate,
    ) -> Optional[WebhookChannel]:
        """更新 Webhook 渠道"""
        channel = await self.get_channel(db, channel_id, user_id)
        if not channel:
            return None

        update_data = channel_data.model_dump(exclude_unset=True)
        if "url" in update_data and update_data["url"]:
            update_data["url"] = str(update_data["url"])

        for field, value in update_data.items():
            setattr(channel, field, value)

        await db.commit()
        await db.refresh(channel)
        logger.info(f"Updated webhook channel: {channel_id}")
        return channel

    async def delete_channel(self, db: AsyncSession, channel_id: int, user_id: int) -> bool:
        """删除 Webhook 渠道"""
        channel = await self.get_channel(db, channel_id, user_id)
        if not channel:
            return False

        await db.delete(channel)
        await db.commit()
        logger.info(f"Deleted webhook channel: {channel_id}")
        return True

    async def get_active_channels(self, db: AsyncSession, user_id: int) -> List[WebhookChannel]:
        """获取用户所有启用的 Webhook 渠道"""
        result = await db.execute(
            select(WebhookChannel).where(
                WebhookChannel.user_id == user_id,
                WebhookChannel.status == WebhookStatus.ACTIVE,
            )
        )
        return result.scalars().all()

    async def get_logs(
        self,
        db: AsyncSession,
        user_id: int,
        channel_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> List[WebhookLog]:
        """获取 Webhook 推送日志"""
        query = (
            select(WebhookLog)
            .join(WebhookChannel)
            .where(WebhookChannel.user_id == user_id)
        )
        if channel_id:
            query = query.where(WebhookLog.channel_id == channel_id)
        result = await db.execute(
            query.order_by(desc(WebhookLog.created_at)).offset(skip).limit(limit)
        )
        return result.scalars().all()

    def _generate_signature(self, payload: str, secret: str) -> str:
        """生成 HMAC-SHA256 签名"""
        return hmac.new(
            secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256
        ).hexdigest()

    async def send_webhook(
        self,
        db: AsyncSession,
        channel: WebhookChannel,
        payload: Dict[str, Any],
        alert_id: Optional[int] = None,
    ) -> WebhookLog:
        """发送 Webhook 通知"""
        payload_json = json.dumps(payload, ensure_ascii=False, default=str)
        headers = dict(channel.headers or {})
        headers["Content-Type"] = "application/json"

        # 如果设置了 secret，添加签名
        if channel.secret:
            signature = self._generate_signature(payload_json, channel.secret)
            headers["X-Webhook-Signature"] = f"sha256={signature}"

        log = WebhookLog(
            channel_id=channel.id,
            alert_id=alert_id,
            payload=payload,
            success=False,
        )

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                if channel.method == "GET":
                    response = await client.get(channel.url, headers=headers, params=payload)
                else:
                    response = await client.request(
                        channel.method, channel.url, headers=headers, content=payload_json
                    )

                log.response_status = response.status_code
                log.response_body = response.text[:2000]
                log.success = 200 <= response.status_code < 300

                if log.success:
                    logger.info(f"Webhook sent successfully to {channel.url[:50]}...")
                else:
                    log.error_message = f"HTTP {response.status_code}"
                    logger.warning(
                        f"Webhook failed: {channel.url[:50]}... - Status {response.status_code}"
                    )

        except httpx.TimeoutException:
            log.error_message = "Request timeout"
            logger.error(f"Webhook timeout: {channel.url[:50]}...")
        except httpx.ConnectError as e:
            log.error_message = f"Connection error: {str(e)}"
            logger.error(f"Webhook connection error: {channel.url[:50]}... - {e}")
        except Exception as e:
            log.error_message = str(e)[:500]
            logger.error(f"Webhook error: {channel.url[:50]}... - {e}")

        db.add(log)
        await db.commit()
        return log

    async def test_channel(
        self, db: AsyncSession, channel: WebhookChannel, test_data: WebhookTestRequest
    ) -> Dict[str, Any]:
        """测试 Webhook 渠道"""
        payload = {
            "event": "test",
            "message": test_data.message,
            "timestamp": datetime.now().isoformat(),
            "channel_name": channel.name,
        }

        log = await self.send_webhook(db, channel, payload)

        return {
            "success": log.success,
            "status_code": log.response_status,
            "response": log.response_body,
            "error": log.error_message,
        }

    async def send_alert_notification(
        self,
        db: AsyncSession,
        user_id: int,
        alert_id: int,
        alert_name: str,
        alert_type: str,
        target_price: float,
        current_price: float,
        message: str,
    ) -> List[WebhookLog]:
        """发送预警通知到用户的所有 Webhook 渠道"""
        channels = await self.get_active_channels(db, user_id)
        if not channels:
            return []

        payload = {
            "event": "alert_triggered",
            "alert_id": alert_id,
            "alert_name": alert_name,
            "alert_type": alert_type,
            "target_price": target_price,
            "current_price": current_price,
            "message": message,
            "symbol": "BTCUSDT",
            "timestamp": datetime.now().isoformat(),
        }

        logs = []
        for channel in channels:
            log = await self.send_webhook(db, channel, payload, alert_id)
            logs.append(log)

        return logs


webhook_service = WebhookService()
