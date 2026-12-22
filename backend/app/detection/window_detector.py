
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
import uuid

from app.detection.models import DetectionFinding


def detect_window_anomalies(events):
    findings = []
    reported = set()
    ip_events = defaultdict(deque)

    events = sorted(events, key=lambda e: e["timestamp"])

    for event in events:
        timestamp = event["timestamp"]

        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(
                timestamp.replace("Z", "+00:00")
            )

        ip = event["source_ip"]
        window = ip_events[ip]

        # Keep only events from the last 60 seconds
        while window and timestamp - window[0][0] > timedelta(seconds=60):
            window.popleft()

        window.append((timestamp, event))

        recent_events = [item[1] for item in window]

        failed_logins = [
            e for e in recent_events
            if e["event_type"] == "LOGIN_FAILURE"
        ]

        http_requests = [
            e for e in recent_events
            if e["event_type"] == "HTTP_REQUEST"
        ]

        # Brute-force detection
        if len(failed_logins) >= 10:
            for target in failed_logins:
                key = ("BRUTE_FORCE", target["event_id"])

                if key not in reported:
                    reported.add(key)

                    findings.append(DetectionFinding(
                        finding_id=str(uuid.uuid4()),
                        rule_id="BRUTE_FORCE",
                        event_id=target["event_id"],
                        source_ip=ip,
                        timestamp=target["timestamp"],
                        severity="HIGH",
                        description="Repeated login failures within 60 seconds",
                        evidence={"failed_attempts": len(failed_logins)}
                    ))

        # High-frequency detection
        if len(http_requests) >= 20:
            for target in http_requests:
                key = ("HIGH_REQUEST_FREQUENCY", target["event_id"])

                if key not in reported:
                    reported.add(key)

                    findings.append(DetectionFinding(
                        finding_id=str(uuid.uuid4()),
                        rule_id="HIGH_REQUEST_FREQUENCY",
                        event_id=target["event_id"],
                        source_ip=ip,
                        timestamp=target["timestamp"],
                        severity="MEDIUM",
                        description="High HTTP request frequency within 60 seconds",
                        evidence={"request_count": len(http_requests)}
                    ))

    return findings
