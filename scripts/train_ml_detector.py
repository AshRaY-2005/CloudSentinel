
import sys
import json
import joblib

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.preprocessing.parser import parse_jsonl
from app.detection.feature_extractor import extract_features
from app.detection.ml_detector import MLAnomalyDetector


DATA_PATH = ROOT / "data/processed/normalized_logs.jsonl"
GROUND_TRUTH_PATH = ROOT / "data/evaluation/ground_truth.jsonl"
MODEL_PATH = ROOT / "data/evaluation/isolation_forest.pkl"


# Load events and labels
events = parse_jsonl(DATA_PATH)

with open(GROUND_TRUTH_PATH, "r", encoding="utf-8") as file:
    labels = {
        row["event_id"]: row["label"]
        for row in map(json.loads, file)
    }


# Identify IPs that have only NORMAL events.
# Labels are used only to select clean training data.
normal_ips = set()

ip_labels = {}

for event in events:
    ip = event["source_ip"]
    label = labels.get(event["event_id"])

    ip_labels.setdefault(ip, set()).add(label)

for ip, ip_label_set in ip_labels.items():
    if ip_label_set == {"NORMAL"}:
        normal_ips.add(ip)


normal_events = [
    event for event in events
    if event["source_ip"] in normal_ips
]

# Extract behavioural features
training_features = extract_features(normal_events)

if len(training_features) < 2:
    raise ValueError("Not enough normal IP groups to train the model.")

# Train Isolation Forest
detector = MLAnomalyDetector()
detector.train(training_features)

# Save trained model
MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
joblib.dump(detector, MODEL_PATH)

print("ML model trained successfully!")
print("Normal IP groups:", len(training_features))
print("Model saved to:", MODEL_PATH)
