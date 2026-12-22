
import numpy as np
from sklearn.ensemble import IsolationForest

from app.detection.risk_scorer import calculate_risk_score


FEATURE_COLUMNS = [
    "request_count",
    "failed_logins",
    "unique_users",
    "unique_endpoints",
    "error_count",
    "suspicious_path_count",
    "sql_pattern_count",
    "traversal_pattern_count",
]


class MLAnomalyDetector:

    def __init__(self):
        self.model = IsolationForest(
            n_estimators=200,
            contamination=0.10,
            random_state=42
        )

    def train(self, feature_rows):
        X = np.array([
            [row[column] for column in FEATURE_COLUMNS]
            for row in feature_rows
        ])

        self.model.fit(X)

    def predict(self, feature_rows):

        X = np.array([
            [row[column] for column in FEATURE_COLUMNS]
            for row in feature_rows
        ])

        predictions = self.model.predict(X)
        scores = self.model.decision_function(X)

        results = []

        for row, prediction, score in zip(
            feature_rows, predictions, scores
        ):

            is_anomaly = bool(prediction == -1)

            risk = calculate_risk_score(
                features=row,
                anomaly_score=float(score),
                is_anomaly=is_anomaly
            )

            results.append({
                "source_ip": row["source_ip"],
                "is_anomaly": is_anomaly,
                "anomaly_score": float(score),
                "risk_score": risk["risk_score"],
                "severity": risk["severity"]
            })

        return results
