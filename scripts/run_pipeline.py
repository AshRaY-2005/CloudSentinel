
import sys
import json
import joblib

from pathlib import Path
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.preprocessing.parser import parse_jsonl
from app.detection.feature_extractor import extract_features
from app.detection.incident_manager import create_incidents
from app.storage.dynamodb_client import upload_incidents
from app.storage.sns_client import send_high_severity_alerts


DATA_PATH = ROOT / "data/processed/normalized_logs.jsonl"
MODEL_PATH = ROOT / "data/evaluation/isolation_forest.pkl"

RESULTS_PATH = ROOT / "data/evaluation/ml_detection_results.jsonl"
INCIDENTS_PATH = ROOT / "data/evaluation/incidents.jsonl"


def convert_floats(value):
    if isinstance(value, float):
        return Decimal(str(value))
    if isinstance(value, dict):
        return {
            key: convert_floats(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [convert_floats(item) for item in value]
    return value


def save_jsonl(file_path, records):
    with open(file_path, "w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record) + "\n")


def main():
    print("\n=== CLOUDSENTINEL PIPELINE STARTED ===")

    # 1. Load normalized events
    events = parse_jsonl(DATA_PATH)
    print("Events loaded:", len(events))

    # 2. Extract features
    features = extract_features(events)
    print("IP groups:", len(features))

    # 3. Load trained model
    detector = joblib.load(MODEL_PATH)

    # 4. Run ML detection
    ml_results = detector.predict(features)

    # 5. Create incidents
    incidents = create_incidents(ml_results, features)

    save_jsonl(RESULTS_PATH, ml_results)
    save_jsonl(INCIDENTS_PATH, incidents)

    print("Anomalies detected:", len(incidents))

    # 6. Upload only new incidents
    dynamodb_incidents = [
        convert_floats(incident)
        for incident in incidents
    ]

    new_incidents = upload_incidents(dynamodb_incidents)

    print("New incidents stored:", len(new_incidents))
    print("Existing incidents skipped:", len(incidents) - len(new_incidents))

    # 7. Send alerts only for newly stored HIGH incidents
    alerts_sent = send_high_severity_alerts(new_incidents)

    print("HIGH severity alerts sent:", alerts_sent)

    print("\n=== PIPELINE COMPLETED ===")


if __name__ == "__main__":
    main()
