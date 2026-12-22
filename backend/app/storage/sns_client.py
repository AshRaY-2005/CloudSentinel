
import os
import boto3
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = "ap-southeast-2"
SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN")


def send_high_severity_alerts(incidents):
    if not SNS_TOPIC_ARN:
        raise ValueError("SNS_TOPIC_ARN is missing from .env")

    sns = boto3.client("sns", region_name=AWS_REGION)

    sent_count = 0

    for incident in incidents:
        if incident["severity"] != "HIGH":
            continue

        message = (
            "CloudSentinel HIGH SEVERITY ALERT\n\n"
            f"Incident ID: {incident['incident_id']}\n"
            f"Source IP: {incident['source_ip']}\n"
            f"Risk Score: {incident['risk_score']}\n"
            f"Anomaly Score: {incident['anomaly_score']}\n"
            f"Detected At: {incident['detected_at']}\n"
            f"Status: {incident['status']}\n\n"
            "Please investigate this incident."
        )

        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject="CloudSentinel: HIGH Severity Incident",
            Message=message
        )

        sent_count += 1

    return sent_count
