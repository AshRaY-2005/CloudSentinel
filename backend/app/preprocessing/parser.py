
import json


def parse_jsonl(file_path):

    events = []

    with open(file_path, "r", encoding="utf-8") as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            try:
                event = json.loads(line)
                events.append(event)

            except json.JSONDecodeError as error:

                print(
                    f"Invalid JSON at line {line_number}: {error}"
                )

    return events
