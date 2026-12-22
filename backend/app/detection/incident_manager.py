
from datetime import datetime, timezone


def create_incidents(ml_results, feature_rows, batch_id=None):

    feature_map = {
        row["source_ip"]: row
        for row in feature_rows
    }

    incidents = []

    for result in ml_results:

        if not result["is_anomaly"]:
            continue

        features = feature_map[result["source_ip"]]

        source_ip = result["source_ip"]

        incident_id = f"INC-{source_ip}"
        if batch_id:
            incident_id = f"INC-{source_ip}-{batch_id}"

        incident = {
            "incident_id": incident_id,
            "source_ip": source_ip,
            "detected_at": datetime.now(timezone.utc).isoformat(),
            "anomaly_score": result["anomaly_score"],
            "risk_score": result["risk_score"],
            "severity": result["severity"],
            "status": "OPEN",
            "features": {
                key: value
                for key, value in features.items()
                if key != "source_ip"
            }
        }

        incidents.append(incident)

    return incidents
