from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import logging

from app.core.database import get_db
from app.core.exceptions import NotFoundError
from app.api.deps import get_current_user
from app.models.user import User
from app.services.webhook_service import webhook_service
from app.schemas.webhook import WebhookCreate, WebhookUpdate, Webhook

router = APIRouter(prefix="/webhooks", tags=["Webhook"])
logger = logging.getLogger(__name__)


@router.post("", response_model=Webhook)
async def create_webhook(
    webhook_data: WebhookCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建Webhook渠道"""
    webhook = await webhook_service.create_webhook(db, current_user.id, webhook_data)
    return webhook


@router.get("", response_model=List[Webhook])
async def get_webhooks(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取我的Webhook渠道列表"""
    webhooks = await webhook_service.get_webhooks(db, current_user.id)
    return webhooks


@router.get("/{webhook_id}", response_model=Webhook)
async def get_webhook(
    webhook_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取单个Webhook详情"""
    webhook = await webhook_service.get_webhook(db, webhook_id, current_user.id)
    if not webhook:
        raise NotFoundError(message="Webhook不存在", detail=f"ID为{webhook_id}的Webhook不存在或无权访问")
    return webhook


@router.put("/{webhook_id}", response_model=Webhook)
async def update_webhook(
    webhook_id: int,
    webhook_data: WebhookUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新Webhook渠道"""
    webhook = await webhook_service.update_webhook(db, webhook_id, current_user.id, webhook_data)
    if not webhook:
        raise NotFoundError(message="Webhook不存在", detail=f"ID为{webhook_id}的Webhook不存在或无权访问")
    return webhook


@router.delete("/{webhook_id}")
async def delete_webhook(
    webhook_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除Webhook渠道"""
    success = await webhook_service.delete_webhook(db, webhook_id, current_user.id)
    if not success:
        raise NotFoundError(message="Webhook不存在", detail=f"ID为{webhook_id}的Webhook不存在或无权访问")
    return {"code": "SUCCESS", "message": "删除成功"}
