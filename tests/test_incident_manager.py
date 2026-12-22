
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.detection.incident_manager import create_incidents


def test_create_incidents():

    ml_results = [
        {
            "source_ip": "192.168.1.10",
            "is_anomaly": True,
            "anomaly_score": -0.2,
            "risk_score": 75,
            "severity": "HIGH"
        },
        {
            "source_ip": "192.168.1.20",
            "is_anomaly": False,
            "anomaly_score": 0.1,
            "risk_score": 0,
            "severity": "LOW"
        }
    ]

    features = [
        {
            "source_ip": "192.168.1.10",
            "request_count": 60,
            "failed_logins": 15
        },
        {
            "source_ip": "192.168.1.20",
            "request_count": 5,
            "failed_logins": 0
        }
    ]

    incidents = create_incidents(ml_results, features)

    assert len(incidents) == 1
    assert incidents[0]["severity"] == "HIGH"
    assert incidents[0]["status"] == "OPEN"
