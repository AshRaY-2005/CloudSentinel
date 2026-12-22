
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.detection.rules import detect_event_rules


def test_sql_injection_detection():
    event = {
        "event_id": "EVT-000001",
        "timestamp": "2026-12-21T09:00:00Z",
        "source_ip": "192.168.1.10",
        "endpoint": "/api/products",
        "request_payload": "' OR '1'='1"
    }

    findings = detect_event_rules(event)

    assert any(f.rule_id == "SQL_INJECTION" for f in findings)
