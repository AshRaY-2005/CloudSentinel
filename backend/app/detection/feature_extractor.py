
import re
from collections import defaultdict


SQL_PATTERN = re.compile(
    r"'\s*OR\s*'?\d|UNION\s+(ALL\s+)?SELECT|DROP\s+TABLE|SELECT.+FROM",
    re.IGNORECASE
)

TRAVERSAL_PATTERN = re.compile(
    r"\.\./|\.\.\\|%2e%2e|%252e%252e",
    re.IGNORECASE
)

SUSPICIOUS_PATHS = [
    "/admin",
    "/.env",
    "/config",
    "/wp-admin"
]


def extract_features(events):
    ip_groups = defaultdict(list)

    for event in events:
        ip_groups[event["source_ip"]].append(event)

    feature_rows = []

    for ip, ip_events in ip_groups.items():

        features = {
            "source_ip": ip,
            "request_count": 0,
            "failed_logins": 0,
            "unique_users": set(),
            "unique_endpoints": set(),
            "error_count": 0,
            "suspicious_path_count": 0,
            "sql_pattern_count": 0,
            "traversal_pattern_count": 0,
        }

        for event in ip_events:

            if event["event_type"] == "HTTP_REQUEST":
                features["request_count"] += 1

            if event["event_type"] == "LOGIN_FAILURE":
                features["failed_logins"] += 1

            features["unique_users"].add(event["user_id"])
            features["unique_endpoints"].add(event["endpoint"])

            if event["status_code"] >= 400:
                features["error_count"] += 1

            endpoint = event["endpoint"].lower()
            payload = event.get("request_payload", "")

            if any(path in endpoint for path in SUSPICIOUS_PATHS):
                features["suspicious_path_count"] += 1

            if SQL_PATTERN.search(payload):
                features["sql_pattern_count"] += 1

            if TRAVERSAL_PATTERN.search(payload):
                features["traversal_pattern_count"] += 1

        features["unique_users"] = len(features["unique_users"])
        features["unique_endpoints"] = len(features["unique_endpoints"])

        feature_rows.append(features)

    return feature_rows
