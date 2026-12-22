
from app.detection.rules import detect_event_rules
from app.detection.window_detector import detect_window_anomalies


def run_rule_engine(events):
    findings = []

    # Event-level detection
    for event in events:
        findings.extend(detect_event_rules(event))

    # Window-level detection
    findings.extend(detect_window_anomalies(events))

    return findings
