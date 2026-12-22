
import json
import sys
from pathlib import Path
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.storage.sns_client import send_high_severity_alerts

INCIDENT_FILE = ROOT / "data" / "evaluation" / "incidents.jsonl"


def main():
    incidents = []

    with open(INCIDENT_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                incidents.append(
                    json.loads(line, parse_float=Decimal)
                )

    high_count = sum(
        incident["severity"] == "HIGH"
        for incident in incidents
    )

    print(f"Total incidents: {len(incidents)}")
    print(f"HIGH severity incidents: {high_count}")

    sent = send_high_severity_alerts(incidents)

    print(f"Email alerts sent: {sent}")


if __name__ == "__main__":
    main()
