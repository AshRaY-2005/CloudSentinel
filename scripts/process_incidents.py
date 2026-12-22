
import sys
import json
import joblib

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.preprocessing.parser import parse_jsonl
from app.detection.feature_extractor import extract_features
from app.detection.incident_manager import create_incidents


DATA_PATH = ROOT / "data/processed/normalized_logs.jsonl"
MODEL_PATH = ROOT / "data/evaluation/isolation_forest.pkl"

RESULTS_PATH = ROOT / "data/evaluation/ml_detection_results.jsonl"
INCIDENTS_PATH = ROOT / "data/evaluation/incidents.jsonl"


# Load events
events = parse_jsonl(DATA_PATH)

# Extract features
features = extract_features(events)

# Load trained model
detector = joblib.load(MODEL_PATH)

# Run anomaly detection
ml_results = detector.predict(features)

# Create incidents
incidents = create_incidents(ml_results, features)

# Save detection results
with open(RESULTS_PATH, "w", encoding="utf-8") as file:
    for result in ml_results:
        file.write(json.dumps(result) + "\n")

# Save incidents
with open(INCIDENTS_PATH, "w", encoding="utf-8") as file:
    for incident in incidents:
        file.write(json.dumps(incident) + "\n")


print("Incident processing completed!")
print("Total IP groups:", len(features))
print("Total anomalies:", len(incidents))
print("HIGH severity:", sum(i["severity"] == "HIGH" for i in incidents))
print("MEDIUM severity:", sum(i["severity"] == "MEDIUM" for i in incidents))
print("LOW severity:", sum(i["severity"] == "LOW" for i in incidents))
print("Incident file:", INCIDENTS_PATH)
