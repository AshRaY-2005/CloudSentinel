
import json
from pathlib import Path


def save_ground_truth(labels, output_path):

    output_path = Path(output_path)
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with output_path.open("w", encoding="utf-8") as file:

        for label in labels:
            file.write(
                json.dumps(label) + "\n"
            )


def load_ground_truth(input_path):

    labels = {}

    with open(input_path, "r", encoding="utf-8") as file:

        for line in file:
            record = json.loads(line)

            labels[record["event_id"]] = record["label"]

    return labels
