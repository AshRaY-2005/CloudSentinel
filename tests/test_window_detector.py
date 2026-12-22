import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from datetime import datetime, timezone, timedelta

from app.detection.window_detector import detect_window_anomalies


def test_brute_force_detection():
    start = datetime(2026, 12, 21, 9, 0, tzinfo=timezone.utc)

    events = []

    for i in range(10):
        events.append({
            "event_id": f"EVT-{i}",
            "timestamp": start + timedelta(seconds=i * 2),
            "source_ip": "10.0.0.1",
            "event_type": "LOGIN_FAILURE",
        })

    findings = detect_window_anomalies(events)

    assert any(f.rule_id == "BRUTE_FORCE" for f in findings)


def test_high_frequency_detection():
    start = datetime(2026, 12, 21, 9, 0, tzinfo=timezone.utc)

    events = []

    for i in range(20):
        events.append({
            "event_id": f"EVT-{i}",
            "timestamp": start + timedelta(seconds=i * 2),
            "source_ip": "10.0.0.2",
            "event_type": "HTTP_REQUEST",
        })

    findings = detect_window_anomalies(events)

    assert any(
        f.rule_id == "HIGH_REQUEST_FREQUENCY"
        for f in findings
    )
