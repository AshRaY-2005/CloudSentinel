
import sys
import json

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.preprocessing.parser import parse_jsonl
from app.preprocessing.validator import validate_events
from app.preprocessing.normalizer import normalize_events


def main():

    raw_path = ROOT / "data/raw/security_logs.jsonl"

    processed_path = ROOT / "data/processed/normalized_logs.jsonl"

    print("Starting preprocessing...")

    # Step 1: Parse raw JSONL.
    events = parse_jsonl(raw_path)

    print(f"Parsed events: {len(events)}")

    # Step 2: Validate events.
    valid_events, invalid_events = validate_events(events)

    print(f"Valid events: {len(valid_events)}")
    print(f"Invalid events: {len(invalid_events)}")

    # Step 3: Normalize valid events.
    normalized_events = normalize_events(valid_events)

    # Step 4: Save normalized records.
    processed_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with processed_path.open("w", encoding="utf-8") as file:

        for event in normalized_events:
            file.write(json.dumps(event) + "\n")

    # Save invalid records separately for debugging.
    invalid_path = ROOT / "data/evaluation/invalid_events.jsonl"

    with invalid_path.open("w", encoding="utf-8") as file:

        for record in invalid_events:
            file.write(json.dumps(record) + "\n")

    print("\nPreprocessing completed.")
    print(f"Normalized events: {processed_path}")
    print(f"Rejected events: {invalid_path}")


if __name__ == "__main__":
    main()
