
import sys
import json
import joblib

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.preprocessing.parser import parse_jsonl
from app.detection.feature_extractor import extract_features


DATA_PATH = ROOT / "data/processed/normalized_logs.jsonl"
MODEL_PATH = ROOT / "data/evaluation/isolation_forest.pkl"
OUTPUT_PATH = ROOT / "data/evaluation/ml_detection_results.jsonl"


# Load events
events = parse_jsonl(DATA_PATH)

# Extract features for all IPs
features = extract_features(events)

# Load trained model
detector = joblib.load(MODEL_PATH)

# Predict anomalies
predictions = detector.predict(features)

# Save results
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    for result in predictions:
        file.write(json.dumps(result) + "\n")

anomaly_count = sum(
    result["is_anomaly"] for result in predictions
)

print("ML detection completed!")
print("Total IP groups:", len(predictions))
print("Anomalous IP groups:", anomaly_count)
print("Normal IP groups:", len(predictions) - anomaly_count)
print("Results saved to:", OUTPUT_PATH)
