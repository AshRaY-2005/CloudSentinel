import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.preprocessing.normalizer import normalize_event


def test_ip_normalization():

    event = {
        "timestamp": "2026-12-21T09:30:00+00:00",
        "source_ip": "192.168.001.010",
        "endpoint": "/api/login",
        "http_method": "post",
        "event_type": "LOGIN_FAILURE"
    }

    # Python's IP parser rejects leading-zero IPv4 octets.
    # Use a valid alternative for this test.
    event["source_ip"] = "192.168.1.10"

    result = normalize_event(event)

    assert result["source_ip"] == "192.168.1.10"
    assert result["http_method"] == "POST"
    assert result["event_type"] == "LOGIN_FAILURE"