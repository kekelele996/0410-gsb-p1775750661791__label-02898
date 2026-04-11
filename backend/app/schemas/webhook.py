from pydantic import BaseModel, Field, HttpUrl
from typing import Optional
from datetime import datetime


class WebhookBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Webhook名称")
    url: str = Field(..., description="回调URL")
    secret: Optional[str] = Field(None, max_length=100, description="签名密钥")
    is_enabled: Optional[bool] = Field(True, description="是否启用")
    retry_count: Optional[int] = Field(3, ge=0, le=10, description="重试次数")
    timeout: Optional[int] = Field(10, ge=1, le=60, description="超时时间(秒)")


class WebhookCreate(WebhookBase):
    pass


class WebhookUpdate(WebhookBase):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    url: Optional[str] = Field(None)


class Webhook(WebhookBase):
    id: int
    user_id: int
    status: str
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class WebhookLogBase(BaseModel):
    pass


class WebhookLog(WebhookLogBase):
    id: int
    webhook_id: int
    alert_id: int
    url: str
    status_code: Optional[int]
    error_message: Optional[str]
    is_success: bool
    created_at: datetime

    class Config:
        from_attributes = True


class WebhookPayload(BaseModel):
    """推送到Webhook的payload结构"""
    alert_id: int
    alert_name: str
    alert_type: str
    symbol: str
    target_price: float
    triggered_price: float
    message: str
    triggered_at: str
    user_id: int
