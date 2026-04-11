from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict
import logging

from app.core.database import get_db
from app.core.exceptions import NotFoundError
from app.api.deps import get_current_user
from app.models.user import User
from app.models.webhook import WebhookEvent, WebhookStatus
from app.services.webhook_service import webhook_service
from app.schemas.webhook import WebhookCreate, WebhookUpdate, WebhookResponse, WebhookLogResponse

router = APIRouter(prefix="/webhooks", tags=["Webhook"])
logger = logging.getLogger(__name__)


@router.get("/events")
async def get_webhook_events():
    """获取支持的Webhook事件列表"""
    return {
        "code": "SUCCESS",
        "data": [
            {
                "value": WebhookEvent.ALERT_TRIGGERED,
                "label": "预警触发",
                "description": "当价格预警条件满足时触发"
            }
        ]
    }


@router.get("/statuses")
async def get_webhook_statuses():
    """获取Webhook状态列表"""
    return {
        "code": "SUCCESS",
        "data": [
            {
                "value": WebhookStatus.ACTIVE,
                "label": "启用"
            },
            {
                "value": WebhookStatus.INACTIVE,
                "label": "禁用"
            }
        ]
    }


@router.post("", response_model=WebhookResponse)
async def create_webhook(
    webhook_data: WebhookCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建Webhook"""
    webhook = await webhook_service.create_webhook(db, current_user.id, webhook_data)
    return WebhookResponse.model_validate(webhook)


@router.get("", response_model=List[WebhookResponse])
async def get_webhooks(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取我的Webhook列表"""
    webhooks = await webhook_service.get_webhooks(db, current_user.id)
    return [WebhookResponse.model_validate(w) for w in webhooks]


@router.get("/{webhook_id}", response_model=WebhookResponse)
async def get_webhook(
    webhook_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取单个Webhook详情"""
    webhook = await webhook_service.get_webhook(db, webhook_id, current_user.id)
    if not webhook:
        raise NotFoundError(message="Webhook不存在", detail=f"ID为{webhook_id}的Webhook不存在或无权访问")
    return WebhookResponse.model_validate(webhook)


@router.put("/{webhook_id}", response_model=WebhookResponse)
async def update_webhook(
    webhook_id: int,
    webhook_data: WebhookUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新Webhook"""
    webhook = await webhook_service.update_webhook(db, webhook_id, current_user.id, webhook_data)
    if not webhook:
        raise NotFoundError(message="Webhook不存在", detail=f"ID为{webhook_id}的Webhook不存在或无权访问")
    return WebhookResponse.model_validate(webhook)


@router.delete("/{webhook_id}")
async def delete_webhook(
    webhook_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除Webhook"""
    success = await webhook_service.delete_webhook(db, webhook_id, current_user.id)
    if not success:
        raise NotFoundError(message="Webhook不存在", detail=f"ID为{webhook_id}的Webhook不存在或无权访问")
    return {"code": "SUCCESS", "message": "删除成功"}


@router.get("/{webhook_id}/logs", response_model=List[WebhookLogResponse])
async def get_webhook_logs(
    webhook_id: int,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取Webhook推送日志"""
    webhook = await webhook_service.get_webhook(db, webhook_id, current_user.id)
    if not webhook:
        raise NotFoundError(message="Webhook不存在", detail=f"ID为{webhook_id}的Webhook不存在或无权访问")
    logs = await webhook_service.get_webhook_logs(db, webhook_id, limit)
    return [WebhookLogResponse.model_validate(l) for l in logs]
