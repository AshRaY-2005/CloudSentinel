
from datetime import datetime, timezone


def normalize_event(event):

    normalized = event.copy()

    # Normalize IP formatting and validate it.
    from ipaddress import ip_address

    normalized["source_ip"] = str(
        ip_address(normalized["source_ip"])
    )

    # Normalize timestamp to UTC.
    timestamp = datetime.fromisoformat(
        normalized["timestamp"].replace("Z", "+00:00")
    )

    normalized["timestamp"] = (
        timestamp.astimezone(timezone.utc)
        .isoformat()
        .replace("+00:00", "Z")
    )

    # Normalize endpoint and method.
    normalized["endpoint"] = normalized["endpoint"].strip()
    normalized["http_method"] = normalized["http_method"].upper()

    normalized["event_type"] = normalized["event_type"].upper()

    return normalized


def normalize_events(events):

    return [
        normalize_event(event)
        for event in events
    ]
