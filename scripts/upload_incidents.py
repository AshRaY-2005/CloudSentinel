
import json
import sys
from pathlib import Path
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.storage.dynamodb_client import upload_incidents

INCIDENT_FILE = ROOT / "data" / "evaluation" / "incidents.jsonl"


def load_incidents():
    incidents = []

    with open(INCIDENT_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                incident = json.loads(
                    line,
                    parse_float=Decimal
                )
                incidents.append(incident)

    return incidents


def main():
    incidents = load_incidents()

    print(f"Loaded incidents: {len(incidents)}")

    uploaded = upload_incidents(incidents)

    print(f"Successfully uploaded: {uploaded}")
    print("DynamoDB upload completed!")


if __name__ == "__main__":
    main()
