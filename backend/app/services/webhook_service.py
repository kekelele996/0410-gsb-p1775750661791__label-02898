import logging
import json
import hashlib
import hmac
import asyncio
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import aiohttp

from app.models.webhook import Webhook, WebhookLog, WebhookStatus, WebhookEvent
from app.schemas.webhook import WebhookCreate, WebhookUpdate

logger = logging.getLogger(__name__)


class WebhookService:
    """Webhook服务"""
    
    async def create_webhook(self, db: AsyncSession, user_id: int, webhook_data: WebhookCreate) -> Webhook:
        """创建Webhook"""
        webhook = Webhook(
            user_id=user_id,
            name=webhook_data.name,
            url=str(webhook_data.url),
            secret=webhook_data.secret,
            events=webhook_data.events
        )
        db.add(webhook)
        await db.commit()
        await db.refresh(webhook)
        logger.info(f"Created webhook: {webhook.name} for user {user_id}")
        return webhook
    
    async def get_webhooks(self, db: AsyncSession, user_id: int) -> List[Webhook]:
        """获取用户所有Webhook"""
        result = await db.execute(
            select(Webhook).where(Webhook.user_id == user_id).order_by(Webhook.created_at.desc())
        )
        return result.scalars().all()
    
    async def get_webhook(self, db: AsyncSession, webhook_id: int, user_id: int) -> Optional[Webhook]:
        """获取单个Webhook"""
        result = await db.execute(
            select(Webhook).where(Webhook.id == webhook_id, Webhook.user_id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def get_active_webhooks_for_event(self, db: AsyncSession, event: str, user_id: Optional[int] = None) -> List[Webhook]:
        """获取指定事件的活跃Webhook"""
        query = select(Webhook).where(Webhook.status == WebhookStatus.ACTIVE)
        if user_id:
            query = query.where(Webhook.user_id == user_id)
        result = await db.execute(query)
        webhooks = result.scalars().all()
        return [w for w in webhooks if event in json.loads(w.events)]
    
    async def update_webhook(self, db: AsyncSession, webhook_id: int, user_id: int, webhook_data: WebhookUpdate) -> Optional[Webhook]:
        """更新Webhook"""
        webhook = await self.get_webhook(db, webhook_id, user_id)
        if not webhook:
            return None
        
        update_data = webhook_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if field == "url" and value:
                setattr(webhook, field, str(value))
            else:
                setattr(webhook, field, value)
        
        await db.commit()
        await db.refresh(webhook)
        logger.info(f"Updated webhook: {webhook.id}")
        return webhook
    
    async def delete_webhook(self, db: AsyncSession, webhook_id: int, user_id: int) -> bool:
        """删除Webhook"""
        webhook = await self.get_webhook(db, webhook_id, user_id)
        if not webhook:
            return False
        
        await db.delete(webhook)
        await db.commit()
        logger.info(f"Deleted webhook: {webhook_id}")
        return True
    
    async def get_webhook_logs(self, db: AsyncSession, webhook_id: int, limit: int = 50) -> List[WebhookLog]:
        """获取Webhook日志"""
        result = await db.execute(
            select(WebhookLog)
            .where(WebhookLog.webhook_id == webhook_id)
            .order_by(WebhookLog.created_at.desc())
            .limit(limit)
        )
        return result.scalars().all()
    
    def _generate_signature(self, secret: str, payload: str) -> str:
        """生成签名"""
        return hmac.new(
            secret.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()
    
    async def _send_single_webhook(self, session: aiohttp.ClientSession, webhook: Webhook, event: str, data: Dict[str, Any]) -> WebhookLog:
        """发送单个Webhook请求"""
        request_body = json.dumps({
            "event": event,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "data": data
        }, ensure_ascii=False)
        
        headers = {"Content-Type": "application/json"}
        if webhook.secret:
            headers["X-Webhook-Signature"] = self._generate_signature(webhook.secret, request_body)
        
        log = WebhookLog(
            webhook_id=webhook.id,
            event=event,
            request_body=request_body[:2000]
        )
        
        try:
            async with session.post(
                webhook.url,
                headers=headers,
                data=request_body.encode("utf-8"),
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                log.response_status = response.status
                response_text = await response.text()
                log.response_body = response_text[:2000] if response_text else None
                logger.info(f"Webhook sent: {webhook.id}, event: {event}, status: {response.status}")
        except Exception as e:
            log.error_message = str(e)[:500]
            logger.error(f"Webhook failed: {webhook.id}, event: {event}, error: {e}")
        
        return log
    
    async def send_webhook_notification(self, db: AsyncSession, event: str, user_id: Optional[int] = None, **data: Any) -> None:
        """发送Webhook通知给所有订阅该事件的用户"""
        webhooks = await self.get_active_webhooks_for_event(db, event, user_id)
        if not webhooks:
            return
        
        async with aiohttp.ClientSession() as session:
            tasks = [
                self._send_single_webhook(session, webhook, event, data)
                for webhook in webhooks
            ]
            logs = await asyncio.gather(*tasks, return_exceptions=True)
            
            for log in logs:
                if isinstance(log, WebhookLog):
                    db.add(log)
            
            if logs:
                await db.commit()
                logger.info(f"Processed {len(logs)} webhook(s) for event: {event}")


webhook_service = WebhookService()
