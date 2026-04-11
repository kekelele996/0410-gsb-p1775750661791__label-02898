import logging
import json
import hmac
import hashlib
from typing import List, Optional, Dict, Any
from datetime import datetime
import httpx
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.webhook import Webhook, WebhookLog, WebhookStatus
from app.schemas.webhook import WebhookCreate, WebhookUpdate, WebhookPayload
from app.core.database import AsyncSessionLocal

logger = logging.getLogger(__name__)


class WebhookService:
    """Webhook服务 - 渠道管理和推送执行"""

    async def create_webhook(self, db: AsyncSession, user_id: int, webhook_data: WebhookCreate) -> Webhook:
        """创建webhook渠道"""
        webhook = Webhook(
            user_id=user_id,
            **webhook_data.model_dump()
        )
        db.add(webhook)
        await db.commit()
        await db.refresh(webhook)
        logger.info(f"Created webhook: {webhook.name} for user {user_id}")
        return webhook

    async def get_webhooks(self, db: AsyncSession, user_id: int) -> List[Webhook]:
        """获取用户所有webhook渠道"""
        result = await db.execute(
            select(Webhook)
            .where(Webhook.user_id == user_id)
            .order_by(Webhook.created_at.desc())
        )
        return result.scalars().all()

    async def get_webhook(self, db: AsyncSession, webhook_id: int, user_id: int) -> Optional[Webhook]:
        """获取单个webhook渠道"""
        result = await db.execute(
            select(Webhook)
            .where(Webhook.id == webhook_id, Webhook.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def update_webhook(self, db: AsyncSession, webhook_id: int, user_id: int, webhook_data: WebhookUpdate) -> Optional[Webhook]:
        """更新webhook渠道"""
        webhook = await self.get_webhook(db, webhook_id, user_id)
        if not webhook:
            return None

        update_data = webhook_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(webhook, field, value)

        await db.commit()
        await db.refresh(webhook)
        logger.info(f"Updated webhook: {webhook_id}")
        return webhook

    async def delete_webhook(self, db: AsyncSession, webhook_id: int, user_id: int) -> bool:
        """删除webhook渠道"""
        webhook = await self.get_webhook(db, webhook_id, user_id)
        if not webhook:
            return False

        await db.delete(webhook)
        await db.commit()
        logger.info(f"Deleted webhook: {webhook_id}")
        return True

    async def get_user_enabled_webhooks(self, db: AsyncSession, user_id: int) -> List[Webhook]:
        """获取用户启用的webhook渠道"""
        result = await db.execute(
            select(Webhook).where(
                Webhook.user_id == user_id,
                Webhook.is_enabled == True,
                Webhook.status == WebhookStatus.ACTIVE
            )
        )
        return result.scalars().all()

    def _generate_signature(self, payload: str, secret: str) -> str:
        """生成请求签名"""
        if not secret:
            return ""
        return hmac.new(
            secret.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()

    async def _send_single_webhook(self, webhook: Webhook, payload: Dict[str, Any], alert_id: int) -> bool:
        """发送单个webhook通知"""
        payload_str = json.dumps(payload, default=str)
        signature = self._generate_signature(payload_str, webhook.secret or "")
        
        headers = {
            "Content-Type": "application/json",
            "X-Webhook-Signature": f"sha256={signature}",
            "X-Webhook-Event": "alert_triggered"
        }

        async with AsyncSessionLocal() as log_db:
            for attempt in range(webhook.retry_count + 1):
                try:
                    async with httpx.AsyncClient(timeout=webhook.timeout) as client:
                        response = await client.post(
                            webhook.url,
                            content=payload_str,
                            headers=headers
                        )
                    
                    log = WebhookLog(
                        webhook_id=webhook.id,
                        alert_id=alert_id,
                        url=webhook.url,
                        request_body=payload_str,
                        response_body=response.text,
                        status_code=response.status_code,
                        is_success=response.is_success
                    )
                    log_db.add(log)
                    await log_db.commit()

                    if response.is_success:
                        logger.info(f"Webhook {webhook.id} sent successfully on attempt {attempt + 1}")
                        return True
                    else:
                        logger.warning(f"Webhook {webhook.id} failed with status {response.status_code} on attempt {attempt + 1}")
                
                except Exception as e:
                    error_msg = str(e)[:500]
                    log = WebhookLog(
                        webhook_id=webhook.id,
                        alert_id=alert_id,
                        url=webhook.url,
                        request_body=payload_str,
                        error_message=error_msg,
                        is_success=False
                    )
                    log_db.add(log)
                    await log_db.commit()
                    logger.warning(f"Webhook {webhook.id} failed with error on attempt {attempt + 1}: {e}")
            
            return False

    async def send_alert_webhooks(self, user_id: int, alert: Any, current_price: float, message: str) -> None:
        """给用户发送预警webhook通知"""
        async with AsyncSessionLocal() as db:
            webhooks = await self.get_user_enabled_webhooks(db, user_id)
            
            if not webhooks:
                return

            payload = WebhookPayload(
                alert_id=alert.id,
                alert_name=alert.name,
                alert_type=alert.alert_type.value,
                symbol=alert.symbol,
                target_price=alert.target_price,
                triggered_price=current_price,
                message=message,
                triggered_at=datetime.now().isoformat(),
                user_id=user_id
            )

            for webhook in webhooks:
                await self._send_single_webhook(webhook, payload.model_dump(), alert.id)


webhook_service = WebhookService()
