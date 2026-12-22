
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.detection.feature_extractor import extract_features


def test_feature_extraction():

    events = [
        {
            "source_ip": "192.168.1.10",
            "event_type": "LOGIN_FAILURE",
            "user_id": "user_1",
            "endpoint": "/login",
            "status_code": 401,
            "request_payload": ""
        },
        {
            "source_ip": "192.168.1.10",
            "event_type": "HTTP_REQUEST",
            "user_id": "user_2",
            "endpoint": "/api/products",
            "status_code": 200,
            "request_payload": ""
        }
    ]

    result = extract_features(events)

    assert len(result) == 1
    assert result[0]["request_count"] == 1
    assert result[0]["failed_logins"] == 1
    assert result[0]["unique_users"] == 2
    assert result[0]["unique_endpoints"] == 2
