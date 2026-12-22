
from pydantic import ValidationError

from app.schemas.events import SecurityEvent


def validate_events(events):

    valid_events = []
    invalid_events = []

    seen_ids = set()

    for event in events:

        try:

            validated = SecurityEvent.model_validate(event)

            if validated.event_id in seen_ids:
                raise ValueError("Duplicate event ID")

            seen_ids.add(validated.event_id)

            valid_events.append(
                validated.model_dump(mode="json")
            )

        except (ValidationError, ValueError) as error:

            invalid_events.append({
                "event": event,
                "error": str(error)
            })

    return valid_events, invalid_events
