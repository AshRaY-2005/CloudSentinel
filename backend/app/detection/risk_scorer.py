
def calculate_risk_score(features, anomaly_score, is_anomaly):

    if not is_anomaly:
        return {
            "risk_score": 0,
            "severity": "LOW"
        }

    score = 0

    # Failed login activity
    if features["failed_logins"] >= 10:
        score += 25
    elif features["failed_logins"] >= 5:
        score += 15

    # High request frequency
    if features["request_count"] >= 50:
        score += 25
    elif features["request_count"] >= 20:
        score += 15

    # Suspicious endpoints
    if features["suspicious_path_count"] > 0:
        score += 20

    # SQL injection indicators
    if features["sql_pattern_count"] > 0:
        score += 25

    # Directory traversal indicators
    if features["traversal_pattern_count"] > 0:
        score += 25

    # Multiple usernames
    if features["unique_users"] >= 5:
        score += 10

    # Anomaly strength
    # More negative Isolation Forest scores indicate stronger anomalies.
    if anomaly_score <= -0.15:
        score += 10

    score = min(score, 100)

    if score >= 70:
        severity = "HIGH"
    elif score >= 30:
        severity = "MEDIUM"
    else:
        severity = "LOW"

    return {
        "risk_score": score,
        "severity": severity
    }
