
SCENARIOS = {
    "normal": {
        "count": 3500,
        "label": "NORMAL"
    },
    "brute_force": {
        "count": 600,
        "label": "MALICIOUS"
    },
    "sql_injection": {
        "count": 350,
        "label": "MALICIOUS"
    },
    "directory_traversal": {
        "count": 300,
        "label": "MALICIOUS"
    },
    "high_frequency": {
        "count": 250,
        "label": "SUSPICIOUS"
    }
}

TOTAL_EVENTS = sum(
    scenario["count"]
    for scenario in SCENARIOS.values()
)
