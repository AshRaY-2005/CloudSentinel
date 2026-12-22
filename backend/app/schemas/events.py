
from datetime import datetime, timezone
from ipaddress import ip_address
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


EventType = Literal[
    "LOGIN_SUCCESS",
    "LOGIN_FAILURE",
    "HTTP_REQUEST",
    "LOGOUT"
]

class SecurityEvent(BaseModel):

    model_config = ConfigDict(extra="forbid")

    event_id: str
    timestamp: datetime
    source_ip: str
    user_id: str
    event_type: EventType
    endpoint: str
    http_method: Literal["GET", "POST", "PUT", "DELETE", "PATCH"]
    status_code: int = Field(ge=100, le=599)
    user_agent: str
    request_payload: str = ""

    @field_validator("timestamp")
    @classmethod
    def validate_timestamp(cls, value):
        if value.tzinfo is None:
            raise ValueError("Timestamp must include timezone information")
        return value.astimezone(timezone.utc)

    @field_validator("source_ip")
    @classmethod
    def validate_ip(cls, value):
        return str(ip_address(value))

    @field_validator("endpoint")
    @classmethod
    def validate_endpoint(cls, value):
        if not value.startswith("/"):
            raise ValueError("Endpoint must start with /")
        return value
