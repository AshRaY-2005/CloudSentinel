
import sys
import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.preprocessing.parser import parse_jsonl
from app.detection.rule_engine import run_rule_engine


def main():
    input_path = ROOT / "data/processed/normalized_logs.jsonl"
    output_path = ROOT / "data/evaluation/detection_results.jsonl"

    events = parse_jsonl(input_path)

    print(f"Loaded events: {len(events)}")

    findings = run_rule_engine(events)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        for finding in findings:
            file.write(
                json.dumps(finding.model_dump(mode="json")) + "\n"
            )

    counts = Counter(f.rule_id for f in findings)

    print(f"Total findings: {len(findings)}")
    print("\nDetection breakdown:")

    for rule, count in counts.items():
        print(f"{rule}: {count}")

    print(f"\nResults saved to: {output_path}")


if __name__ == "__main__":
    main()
