
import json
import random
import uuid

from datetime import datetime, timedelta, timezone
from pathlib import Path

from .scenarios import SCENARIOS
from .ground_truth import save_ground_truth
EVENT_COUNTER = 0

random.seed(42)

BASE_TIME = datetime(2026, 12, 21, 9, 0, tzinfo=timezone.utc)

USER_AGENTS = [
    "Mozilla/5.0 Chrome/120.0",
    "Mozilla/5.0 Firefox/121.0",
    "Mozilla/5.0 Safari/17.0",
    "Python-Requests/2.31"
]

NORMAL_ENDPOINTS = [
    "/",
    "/api/login",
    "/api/profile",
    "/api/products",
    "/api/orders",
    "/api/logout"
]

SQL_PAYLOADS = [
    "' OR '1'='1",
    "admin'--",
    "' UNION SELECT username,password FROM users--",
    "1 OR 1=1"
]

TRAVERSAL_PAYLOADS = [
    "../../../../etc/passwd",
    "..%2F..%2F..%2Fetc%2Fpasswd",
    "../../config/database.yml"
]

EVENT_COUNTER = 0

def new_event_id():
    global EVENT_COUNTER

    EVENT_COUNTER += 1

    return f"EVT-{EVENT_COUNTER:06d}"

def create_event(
    event_id,
    timestamp,
    source_ip,
    user_id,
    event_type,
    endpoint,
    method,
    status_code,
    payload=""
):

    return {
        "event_id": event_id,
        "timestamp": timestamp.isoformat().replace("+00:00", "Z"),
        "source_ip": source_ip,
        "user_id": user_id,
        "event_type": event_type,
        "endpoint": endpoint,
        "http_method": method,
        "status_code": status_code,
        "user_agent": random.choice(USER_AGENTS),
        "request_payload": payload
    }


def generate_normal_events(count):

    events = []
    labels = []

    for _ in range(count):

        event_id = new_event_id()

        timestamp = BASE_TIME + timedelta(
            seconds=random.randint(0, 86400)
        )

        source_ip = f"192.168.1.{random.randint(10, 200)}"
        user_id = f"user_{random.randint(1, 100)}"

        endpoint = random.choice(NORMAL_ENDPOINTS)

        if endpoint == "/api/login":
            event_type = random.choice(
                ["LOGIN_SUCCESS", "LOGIN_FAILURE"]
            )
            method = "POST"
            status = 200 if event_type == "LOGIN_SUCCESS" else 401

        elif endpoint == "/api/logout":
            event_type = "LOGOUT"
            method = "POST"
            status = 200

        else:
            event_type = "HTTP_REQUEST"
            method = "GET"
            status = random.choice([200, 200, 200, 404])

        event = create_event(
            event_id,
            timestamp,
            source_ip,
            user_id,
            event_type,
            endpoint,
            method,
            status
        )

        events.append(event)

        labels.append({
            "event_id": event_id,
            "label": "NORMAL",
            "scenario": "normal"
        })

    return events, labels


def generate_brute_force_events(count):

    events = []
    labels = []

    # Each group represents an attack from one source IP.
    groups = 20
    base_count = count // groups
    remainder = count % groups

    for group in range(groups):

        ip = f"10.0.{group}.15"

        user_id = f"target_{group}"

        start = BASE_TIME + timedelta(
            minutes=random.randint(0, 1200)
        )

        group_size = base_count + (1 if group < remainder else 0)

        for i in range(group_size):

            event_id = new_event_id()

            timestamp = start + timedelta(
                seconds=i * 2
            )

            event = create_event(
                event_id,
                timestamp,
                ip,
                user_id,
                "LOGIN_FAILURE",
                "/api/login",
                "POST",
                401
            )

            events.append(event)

            labels.append({
                "event_id": event_id,
                "label": "MALICIOUS",
                "scenario": "brute_force"
            })

    return events, labels


def generate_sql_injection_events(count):

    events = []
    labels = []

    for i in range(count):

        event_id = new_event_id()

        timestamp = BASE_TIME + timedelta(
            seconds=random.randint(0, 86400)
        )

        event = create_event(
            event_id,
            timestamp,
            f"172.16.1.{random.randint(1, 200)}",
            f"user_{random.randint(1, 100)}",
            "HTTP_REQUEST",
            "/api/products",
            "GET",
            400,
            random.choice(SQL_PAYLOADS)
        )

        events.append(event)

        labels.append({
            "event_id": event_id,
            "label": "MALICIOUS",
            "scenario": "sql_injection"
        })

    return events, labels


def generate_traversal_events(count):

    events = []
    labels = []

    for _ in range(count):

        event_id = new_event_id()

        timestamp = BASE_TIME + timedelta(
            seconds=random.randint(0, 86400)
        )

        event = create_event(
            event_id,
            timestamp,
            f"172.20.1.{random.randint(1, 200)}",
            f"user_{random.randint(1, 100)}",
            "HTTP_REQUEST",
            "/api/files",
            "GET",
            403,
            random.choice(TRAVERSAL_PAYLOADS)
        )

        events.append(event)

        labels.append({
            "event_id": event_id,
            "label": "MALICIOUS",
            "scenario": "directory_traversal"
        })

    return events, labels


def generate_high_frequency_events(count):

    events = []
    labels = []

    groups = 10
    base_count = count // groups
    remainder = count % groups

    for group in range(groups):

        ip = f"10.10.{group}.20"

        start = BASE_TIME + timedelta(
            minutes=random.randint(0, 1200)
        )

        group_size = base_count + (1 if group < remainder else 0)

        for i in range(group_size):

            event_id = new_event_id()

            timestamp = start + timedelta(
                seconds=i * 2
            )

            event = create_event(
                event_id,
                timestamp,
                ip,
                f"user_{group}",
                "HTTP_REQUEST",
                "/api/products",
                "GET",
                200
            )

            events.append(event)

            labels.append({
                "event_id": event_id,
                "label": "SUSPICIOUS",
                "scenario": "high_frequency"
            })

    return events, labels


def generate_dataset(seed=42, base_time=None):
    global EVENT_COUNTER, BASE_TIME

    EVENT_COUNTER = 0

    if seed is None:
        random.seed()
    else:
        random.seed(seed)

    if base_time is not None:
        BASE_TIME = base_time
    events = []
    labels = []

    generators = {
        "normal": generate_normal_events,
        "brute_force": generate_brute_force_events,
        "sql_injection": generate_sql_injection_events,
        "directory_traversal": generate_traversal_events,
        "high_frequency": generate_high_frequency_events
    }

    for scenario, config in SCENARIOS.items():

        generated_events, generated_labels = generators[scenario](
            config["count"]
        )

        events.extend(generated_events)
        labels.extend(generated_labels)

    # Shuffle events to simulate mixed application traffic.
    random.shuffle(events)

    # Sort ground truth by event ID for convenient inspection.
    labels.sort(key=lambda x: x["event_id"])

    return events, labels


def save_dataset(events, labels):

    raw_path = Path("data/raw/security_logs.jsonl")

    raw_path.parent.mkdir(parents=True, exist_ok=True)

    with raw_path.open("w", encoding="utf-8") as file:

        for event in events:
            file.write(json.dumps(event) + "\n")

    save_ground_truth(
        labels,
        "data/evaluation/ground_truth.jsonl"
    )

    print(f"Generated {len(events)} events.")
    print(f"Saved raw logs: {raw_path}")
    print("Saved ground truth: data/evaluation/ground_truth.jsonl")


if __name__ == "__main__":

    events, labels = generate_dataset()

    save_dataset(events, labels)
