
import json
from pathlib import Path

from sklearn.metrics import classification_report, confusion_matrix

ROOT = Path(__file__).resolve().parents[1]

LABELS_PATH = ROOT / "data/evaluation/ground_truth.jsonl"
RULE_PATH = ROOT / "data/evaluation/detection_results.jsonl"
HYBRID_PATH = ROOT / "data/evaluation/hybrid_detection_results.jsonl"


def load_jsonl(path):
    with open(path, "r", encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


labels = load_jsonl(LABELS_PATH)
rule_results = load_jsonl(RULE_PATH)
hybrid_results = load_jsonl(HYBRID_PATH)

# Ground truth
actual_labels = {
    row["event_id"]: int(row["label"] != "NORMAL")
    for row in labels
}

y_true = []
rule_predictions = []
ml_predictions = []
hybrid_predictions = []

for result in hybrid_results:
    event_id = result["event_id"]

    y_true.append(actual_labels[event_id])
    rule_predictions.append(
        int(event_id in {
            finding["event_id"] for finding in rule_results
        })
    )
    ml_predictions.append(int(result["ml_anomaly"]))
    hybrid_predictions.append(int(result["hybrid_detected"]))


def evaluate(name, predictions):
    print(f"\n{'=' * 15} {name} {'=' * 15}")

    print(classification_report(
        y_true,
        predictions,
        labels=[0, 1],
        target_names=["NORMAL", "ATTACK"],
        zero_division=0
    ))

    print("Confusion Matrix:")
    print(confusion_matrix(y_true, predictions, labels=[0, 1]))


evaluate("RULE-BASED", rule_predictions)
evaluate("ML-ONLY", ml_predictions)
evaluate("HYBRID", hybrid_predictions)
