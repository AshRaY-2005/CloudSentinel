
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.generator.generate_logs import (
    generate_dataset,
    save_dataset
)


def main():

    print("Starting CloudSentinel dataset generation...")

    events, labels = generate_dataset()

    save_dataset(events, labels)

    print("\nDataset generation completed successfully.")


if __name__ == "__main__":
    main()
