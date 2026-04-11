from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import logging

from app.core.database import get_db
from app.core.exceptions import NotFoundError
from app.api.deps import get_current_user
from app.models.user import User
from app.services.webhook_service import webhook_service
from app.schemas.webhook import (
    WebhookChannelCreate,
    WebhookChannelUpdate,
    WebhookChannelResponse,
    WebhookChannelDetailResponse,
    WebhookLogResponse,
    WebhookTestRequest,
    WebhookTestResponse,
)

router = APIRouter(prefix="/webhooks", tags=["Webhook"])
logger = logging.getLogger(__name__)


@router.post("", response_model=WebhookChannelResponse)
async def create_webhook_channel(
    channel_data: WebhookChannelCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """创建 Webhook 渠道"""
    channel = await webhook_service.create_channel(db, current_user.id, channel_data)
    return WebhookChannelResponse.model_validate(channel)


@router.get("", response_model=List[WebhookChannelResponse])
async def get_webhook_channels(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取我的 Webhook 渠道列表"""
    channels = await webhook_service.get_channels(db, current_user.id, skip, limit)
    return [WebhookChannelResponse.model_validate(c) for c in channels]


@router.get("/{channel_id}", response_model=WebhookChannelDetailResponse)
async def get_webhook_channel(
    channel_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取单个 Webhook 渠道详情"""
    channel = await webhook_service.get_channel(db, channel_id, current_user.id)
    if not channel:
        raise NotFoundError(
            message="Webhook 渠道不存在",
            detail=f"ID为{channel_id}的Webhook渠道不存在或无权访问",
        )
    return WebhookChannelDetailResponse.model_validate(channel)


@router.put("/{channel_id}", response_model=WebhookChannelResponse)
async def update_webhook_channel(
    channel_id: int,
    channel_data: WebhookChannelUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新 Webhook 渠道"""
    channel = await webhook_service.update_channel(
        db, channel_id, current_user.id, channel_data
    )
    if not channel:
        raise NotFoundError(
            message="Webhook 渠道不存在",
            detail=f"ID为{channel_id}的Webhook渠道不存在或无权访问",
        )
    return WebhookChannelResponse.model_validate(channel)


@router.delete("/{channel_id}")
async def delete_webhook_channel(
    channel_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除 Webhook 渠道"""
    success = await webhook_service.delete_channel(db, channel_id, current_user.id)
    if not success:
        raise NotFoundError(
            message="Webhook 渠道不存在",
            detail=f"ID为{channel_id}的Webhook渠道不存在或无权访问",
        )
    return {"code": "SUCCESS", "message": "删除成功"}


@router.post("/{channel_id}/test", response_model=WebhookTestResponse)
async def test_webhook_channel(
    channel_id: int,
    test_data: Optional[WebhookTestRequest] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """测试 Webhook 渠道"""
    channel = await webhook_service.get_channel(db, channel_id, current_user.id)
    if not channel:
        raise NotFoundError(
            message="Webhook 渠道不存在",
            detail=f"ID为{channel_id}的Webhook渠道不存在或无权访问",
        )

    if test_data is None:
        test_data = WebhookTestRequest()

    result = await webhook_service.test_channel(db, channel, test_data)
    return WebhookTestResponse(**result)


@router.get("/{channel_id}/logs", response_model=List[WebhookLogResponse])
async def get_webhook_logs(
    channel_id: int,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取 Webhook 渠道的推送日志"""
    channel = await webhook_service.get_channel(db, channel_id, current_user.id)
    if not channel:
        raise NotFoundError(
            message="Webhook 渠道不存在",
            detail=f"ID为{channel_id}的Webhook渠道不存在或无权访问",
        )

    logs = await webhook_service.get_logs(db, current_user.id, channel_id, skip, limit)
    return [WebhookLogResponse.model_validate(log) for log in logs]


@router.get("/logs/all", response_model=List[WebhookLogResponse])
async def get_all_webhook_logs(
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取所有 Webhook 推送日志"""
    logs = await webhook_service.get_logs(db, current_user.id, None, skip, limit)
    return [WebhookLogResponse.model_validate(log) for log in logs]
