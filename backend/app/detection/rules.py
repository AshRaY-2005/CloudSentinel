
import re
import uuid

from app.detection.models import DetectionFinding


SQL_PATTERNS = [
    r"'\s*OR\s*'?\d",
    r"\bUNION\s+(ALL\s+)?SELECT\b",
    r"\bDROP\s+TABLE\b",
    r"\bINSERT\s+INTO\b",
    r"\bSELECT\b.+\bFROM\b",
    r"--",
    r";\s*DROP\b",
]

TRAVERSAL_PATTERNS = [
    r"\.\./",
    r"\.\.\\",
    r"%2e%2e",
    r"%252e%252e",
    r"%2f",
    r"%5c",
]

SUSPICIOUS_ENDPOINTS = [
    "/admin",
    "/.env",
    "/config",
    "/wp-admin",
]


def create_finding(event, rule_id, severity, description, evidence):
    return DetectionFinding(
        finding_id=str(uuid.uuid4()),
        rule_id=rule_id,
        event_id=event["event_id"],
        source_ip=event["source_ip"],
        timestamp=event["timestamp"],
        severity=severity,
        description=description,
        evidence=evidence,
    )


def detect_sql_injection(event):
    payload = event.get("request_payload", "")

    for pattern in SQL_PATTERNS:
        if re.search(pattern, payload, re.IGNORECASE):
            return create_finding(
                event,
                "SQL_INJECTION",
                "HIGH",
                "Potential SQL injection detected",
                {"matched_pattern": pattern, "payload": payload},
            )

    return None


def detect_directory_traversal(event):
    target = event.get("endpoint", "") + " " + event.get("request_payload", "")

    for pattern in TRAVERSAL_PATTERNS:
        if re.search(pattern, target, re.IGNORECASE):
            return create_finding(
                event,
                "DIRECTORY_TRAVERSAL",
                "HIGH",
                "Potential directory traversal detected",
                {"matched_pattern": pattern, "target": target},
            )

    return None


def detect_suspicious_endpoint(event):
    endpoint = event.get("endpoint", "").lower()

    for suspicious in SUSPICIOUS_ENDPOINTS:
        if endpoint.startswith(suspicious):
            return create_finding(
                event,
                "SUSPICIOUS_ENDPOINT",
                "MEDIUM",
                "Request to a sensitive endpoint",
                {"endpoint": endpoint},
            )

    return None


def detect_event_rules(event):
    findings = []

    detectors = [
        detect_sql_injection,
        detect_directory_traversal,
        detect_suspicious_endpoint,
    ]

    for detector in detectors:
        finding = detector(event)

        if finding:
            findings.append(finding)

    return findings
