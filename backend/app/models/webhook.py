from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum


class WebhookStatus(str, enum.Enum):
    ACTIVE = "active"      # 启用
    DISABLED = "disabled"  # 禁用


class WebhookChannel(Base):
    """Webhook 渠道"""
    __tablename__ = "webhook_channels"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    url = Column(String(500), nullable=False)
    method = Column(String(10), default="POST")
    headers = Column(JSON, default=dict)
    secret = Column(String(255), nullable=True)
    status = Column(String(20), default=WebhookStatus.ACTIVE)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User")
    logs = relationship("WebhookLog", back_populates="channel", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<WebhookChannel(id={self.id}, name={self.name}, url={self.url[:50]}...)>"


class WebhookLog(Base):
    """Webhook 推送日志"""
    __tablename__ = "webhook_logs"

    id = Column(Integer, primary_key=True, index=True)
    channel_id = Column(Integer, ForeignKey("webhook_channels.id"), nullable=False)
    alert_id = Column(Integer, ForeignKey("alerts.id"), nullable=True)
    payload = Column(JSON, nullable=False)
    response_status = Column(Integer, nullable=True)
    response_body = Column(Text, nullable=True)
    success = Column(Boolean, default=False)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    channel = relationship("WebhookChannel", back_populates="logs")

    def __repr__(self):
        return f"<WebhookLog(id={self.id}, channel_id={self.channel_id}, success={self.success})>"
