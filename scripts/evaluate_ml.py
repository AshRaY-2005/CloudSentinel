
import json
from pathlib import Path

from sklearn.metrics import classification_report, confusion_matrix

ROOT = Path(__file__).resolve().parents[1]

EVENTS_PATH = ROOT / "data/processed/normalized_logs.jsonl"
LABELS_PATH = ROOT / "data/evaluation/ground_truth.jsonl"
PREDICTIONS_PATH = ROOT / "data/evaluation/ml_detection_results.jsonl"


def load_jsonl(path):
    with open(path, "r", encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


events = load_jsonl(EVENTS_PATH)
labels = load_jsonl(LABELS_PATH)
predictions = load_jsonl(PREDICTIONS_PATH)

# Map event IDs to ground-truth labels
event_labels = {
    row["event_id"]: row["label"]
    for row in labels
}

# Determine the true label for each IP group.
# An IP is an attack group if any of its events is non-NORMAL.
ip_labels = {}

for event in events:
    ip = event["source_ip"]
    label = event_labels[event["event_id"]]

    ip_labels.setdefault(ip, []).append(label)

# Compare actual and predicted IP-level labels
y_true = []
y_pred = []

for result in predictions:
    ip = result["source_ip"]

    actual = int(any(
        label != "NORMAL" for label in ip_labels[ip]
    ))

    predicted = int(result["is_anomaly"])

    y_true.append(actual)
    y_pred.append(predicted)

print("\nML ANOMALY DETECTION REPORT")
print(classification_report(
    y_true,
    y_pred,
    labels=[0, 1],
    target_names=["NORMAL", "ATTACK"],
    zero_division=0
))

print("Confusion Matrix:")
print(confusion_matrix(y_true, y_pred, labels=[0, 1]))
