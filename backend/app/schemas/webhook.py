from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, Dict, Any, List
from datetime import datetime


class WebhookChannelCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    url: HttpUrl
    method: str = Field(default="POST", pattern="^(GET|POST|PUT|PATCH)$")
    headers: Optional[Dict[str, str]] = Field(default_factory=dict)
    secret: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = Field(default=None, max_length=500)


class WebhookChannelUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    url: Optional[HttpUrl] = None
    method: Optional[str] = Field(default=None, pattern="^(GET|POST|PUT|PATCH)$")
    headers: Optional[Dict[str, str]] = None
    secret: Optional[str] = Field(default=None, max_length=255)
    status: Optional[str] = Field(default=None, pattern="^(active|disabled)$")
    description: Optional[str] = Field(default=None, max_length=500)


class WebhookChannelResponse(BaseModel):
    id: int
    user_id: int
    name: str
    url: str
    method: str
    headers: Dict[str, str]
    status: str
    description: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class WebhookChannelDetailResponse(WebhookChannelResponse):
    secret: Optional[str] = None


class WebhookLogResponse(BaseModel):
    id: int
    channel_id: int
    alert_id: Optional[int] = None
    payload: Dict[str, Any]
    response_status: Optional[int] = None
    response_body: Optional[str] = None
    success: bool
    error_message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class WebhookTestRequest(BaseModel):
    message: Optional[str] = Field(default="这是一条测试消息", max_length=500)


class WebhookTestResponse(BaseModel):
    success: bool
    status_code: Optional[int] = None
    response: Optional[str] = None
    error: Optional[str] = None
