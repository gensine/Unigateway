# This file defines what valid request/response data looks like
from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime, timezone


def _ensure_utc(value: Optional[datetime]) -> Optional[datetime]:
    if value is not None and value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value

# Shared properties
class ServiceBase(BaseModel):
    name: str
    base_url: str
    health_path: str = "/health"
    interval_seconds: int = 30
    sla_threshold_ms: int = 1000
    owner_team: str
    environment: str
    is_active: bool = True

# Properties to receive via API on creation
class ServiceCreate(ServiceBase):
    pass

# Properties to receive via API on update
class ServiceUpdate(ServiceBase):
    pass

# Properties to return via API
class ServiceResponse(ServiceBase):
    id: int
    created_at: datetime

    # For the frontend dashboard - these are populated dynamically from HealthCheck data
    status: str = "unknown"
    latency_ms: Optional[int] = None
    uptime_pct: float = 100.0
    last_checked: Optional[datetime] = None

    @field_validator("created_at", "last_checked", mode="after")
    @classmethod
    def normalize_utc_dates(cls, value: Optional[datetime]) -> Optional[datetime]:
        return _ensure_utc(value)

    class Config:
        from_attributes = True

# Alert Rule Schemas
class AlertRuleBase(BaseModel):
    condition: str
    threshold: Optional[int] = None
    failures: int = 3
    channel: str
    is_active: bool = True

class AlertRuleCreate(AlertRuleBase):
    service_id: int

class AlertRuleUpdate(BaseModel):
    condition: Optional[str] = None
    threshold: Optional[int] = None
    failures: Optional[int] = None
    channel: Optional[str] = None
    is_active: Optional[bool] = None

class AlertRuleResponse(AlertRuleBase):
    id: int
    service_id: int

    class Config:
        from_attributes = True

# Alert Event Schemas
class AlertEventResponse(BaseModel):
    id: int
    rule_id: int
    triggered_at: datetime
    resolved_at: Optional[datetime] = None
    status: str
    details: str

    @field_validator("triggered_at", "resolved_at", mode="after")
    @classmethod
    def normalize_utc_dates(cls, value: Optional[datetime]) -> Optional[datetime]:
        return _ensure_utc(value)

    class Config:
        from_attributes = True

