
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from datetime import datetime, timezone

from app.detection.rule_engine import run_rule_engine


def test_rule_engine_detects_sql_injection():
    events = [{
        "event_id": "EVT-001",
        "timestamp": datetime.now(timezone.utc),
        "source_ip": "10.0.0.1",
        "event_type": "HTTP_REQUEST",
        "endpoint": "/api/products",
        "request_payload": "' OR '1'='1",
    }]

    findings = run_rule_engine(events)

    assert any(f.rule_id == "SQL_INJECTION" for f in findings)
