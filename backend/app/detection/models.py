
from datetime import datetime, timezone
from pydantic import BaseModel, Field


class DetectionFinding(BaseModel):
    finding_id: str
    rule_id: str
    event_id: str
    source_ip: str
    timestamp: datetime
    severity: str
    description: str
    evidence: dict = Field(default_factory=dict)
