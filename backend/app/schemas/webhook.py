from pydantic import BaseModel, HttpUrl, field_validator, model_validator
from typing import Optional, List
from datetime import datetime
import json


class WebhookCreate(BaseModel):
    name: str
    url: HttpUrl
    secret: Optional[str] = None
    events: List[str]

    @field_validator("events")
    def validate_events(cls, v):
        if not v:
            raise ValueError("At least one event must be specified")
        return json.dumps(v)


class WebhookUpdate(BaseModel):
    name: Optional[str] = None
    url: Optional[HttpUrl] = None
    status: Optional[str] = None
    secret: Optional[str] = None
    events: Optional[List[str]] = None

    @field_validator("events")
    def validate_events(cls, v):
        if v is not None:
            if not v:
                raise ValueError("At least one event must be specified")
            return json.dumps(v)
        return v


class WebhookResponse(BaseModel):
    id: int
    user_id: int
    name: str
    url: str
    status: str
    events: List[str]
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
    
    @model_validator(mode="before")
    def convert_events(cls, data):
        if hasattr(data, "events"):
            events_str = data.events
        else:
            events_str = data.get("events") if isinstance(data, dict) else str(data)
        if isinstance(events_str, str):
            try:
                if hasattr(data, "events"):
                    data.events = json.loads(events_str)
                else:
                    data["events"] = json.loads(events_str)
            except:
                pass
        return data


class WebhookLogResponse(BaseModel):
    id: int
    webhook_id: int
    event: str
    response_status: Optional[int] = None
    error_message: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
