
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.detection.risk_scorer import calculate_risk_score


def test_normal_ip_has_zero_risk():

    features = {
        "failed_logins": 0,
        "request_count": 5,
        "suspicious_path_count": 0,
        "sql_pattern_count": 0,
        "traversal_pattern_count": 0,
        "unique_users": 1
    }

    result = calculate_risk_score(features, 0.1, False)

    assert result["risk_score"] == 0
    assert result["severity"] == "LOW"


def test_high_risk_ip():

    features = {
        "failed_logins": 15,
        "request_count": 60,
        "suspicious_path_count": 2,
        "sql_pattern_count": 1,
        "traversal_pattern_count": 1,
        "unique_users": 8
    }

    result = calculate_risk_score(features, -0.2, True)

    assert result["risk_score"] == 100
    assert result["severity"] == "HIGH"
