
import sys
import json
import joblib

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.preprocessing.parser import parse_jsonl
from app.detection.rule_engine import run_rule_engine
from app.detection.feature_extractor import extract_features


DATA_PATH = ROOT / "data/processed/normalized_logs.jsonl"
MODEL_PATH = ROOT / "data/evaluation/isolation_forest.pkl"
OUTPUT_PATH = ROOT / "data/evaluation/hybrid_detection_results.jsonl"


# Load events
events = parse_jsonl(DATA_PATH)

# 1. Rule-based detection
rule_findings = run_rule_engine(events)

rule_detected_ids = {
    finding.event_id for finding in rule_findings
}

# 2. ML detection
features = extract_features(events)

detector = joblib.load(MODEL_PATH)
ml_predictions = detector.predict(features)

anomalous_ips = {
    result["source_ip"]
    for result in ml_predictions
    if result["is_anomaly"]
}

# 3. Combine both methods at event level
results = []

for event in events:
    rule_detected = event["event_id"] in rule_detected_ids
    ml_detected = event["source_ip"] in anomalous_ips

    results.append({
        "event_id": event["event_id"],
        "source_ip": event["source_ip"],
        "rule_detected": rule_detected,
        "ml_anomaly": ml_detected,
        "hybrid_detected": rule_detected or ml_detected
    })

# Save results
with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    for result in results:
        file.write(json.dumps(result) + "\n")

print("Hybrid detection completed!")
print("Total events:", len(results))
print("Rule detections:", sum(r["rule_detected"] for r in results))
print("ML detections:", sum(r["ml_anomaly"] for r in results))
print("Hybrid detections:", sum(r["hybrid_detected"] for r in results))
print("Saved to:", OUTPUT_PATH)
