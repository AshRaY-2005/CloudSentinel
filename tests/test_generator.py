import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.generator.generate_logs import generate_dataset
from app.generator.scenarios import TOTAL_EVENTS


def test_dataset_count():

    events, labels = generate_dataset()

    assert len(events) == TOTAL_EVENTS
    assert len(labels) == TOTAL_EVENTS


def test_unique_event_ids():

    events, _ = generate_dataset()

    ids = [event["event_id"] for event in events]

    assert len(ids) == len(set(ids))


def test_ground_truth_labels():

    _, labels = generate_dataset()

    allowed = {"NORMAL", "SUSPICIOUS", "MALICIOUS"}

    assert all(item["label"] in allowed for item in labels)