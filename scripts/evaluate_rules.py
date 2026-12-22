
import sys
from pathlib import Path
from collections import defaultdict
from sklearn.metrics import classification_report, confusion_matrix

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.generator.ground_truth import load_ground_truth
from app.preprocessing.parser import parse_jsonl


def main():
    labels = load_ground_truth(
        ROOT / "data/evaluation/ground_truth.jsonl"
    )

    findings = parse_jsonl(
        ROOT / "data/evaluation/detection_results.jsonl"
    )

    detected_ids = {
        finding["event_id"] for finding in findings
    }

    y_true = []
    y_pred = []

    for event_id, label in labels.items():
        y_true.append(0 if label == "NORMAL" else 1)
        y_pred.append(1 if event_id in detected_ids else 0)

    print("Confusion Matrix:")
    print(confusion_matrix(y_true, y_pred))

    print("\nClassification Report:")
    print(classification_report(
        y_true,
        y_pred,
        target_names=["NORMAL", "ATTACK"],
        zero_division=0
    ))


if __name__ == "__main__":
    main()
