
import sys
import json
import time
import tempfile
import hashlib
import os

from pathlib import Path
from urllib.parse import unquote_plus
from decimal import Decimal

import boto3
import joblib
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.preprocessing.parser import parse_jsonl
from app.detection.feature_extractor import extract_features
from app.detection.incident_manager import create_incidents
from app.storage.dynamodb_client import upload_incidents
from app.storage.sns_client import send_high_severity_alerts


load_dotenv()

AWS_REGION = "ap-southeast-2"
QUEUE_URL = os.getenv("SQS_QUEUE_URL")
MODEL_PATH = ROOT / "data/evaluation/isolation_forest.pkl"

if not QUEUE_URL:
    raise ValueError("SQS_QUEUE_URL is missing from .env")


sqs = boto3.client("sqs", region_name=AWS_REGION)
s3 = boto3.client("s3", region_name=AWS_REGION)

detector = joblib.load(MODEL_PATH)


def convert_floats(value):
    if isinstance(value, float):
        return Decimal(str(value))

    if isinstance(value, dict):
        return {k: convert_floats(v) for k, v in value.items()}

    if isinstance(value, list):
        return [convert_floats(v) for v in value]

    return value


def process_s3_record(record):
    bucket = record["s3"]["bucket"]["name"]
    key = unquote_plus(record["s3"]["object"]["key"])

    print(f"Downloading: s3://{bucket}/{key}")

    with tempfile.TemporaryDirectory() as temp_dir:
        local_path = Path(temp_dir) / "security_logs.jsonl"

        s3.download_file(bucket, key, str(local_path))

        events = parse_jsonl(local_path)
        features = extract_features(events)

        if not features:
            print("No features extracted. Skipping detection.")
            return

        ml_results = detector.predict(features)

        sequencer = record["s3"]["object"].get("sequencer")

        if not sequencer:
            raise ValueError("S3 event is missing its sequencer.")

        batch_source = f"{bucket}/{key}/{sequencer}"

        batch_id = hashlib.sha256(
            batch_source.encode()
        ).hexdigest()[:12]

        incidents = create_incidents(
            ml_results,
            features,
            batch_id=batch_id
        )

        incidents = convert_floats(incidents)
        new_incidents = upload_incidents(incidents)

        alerts_sent = send_high_severity_alerts(new_incidents)

        print(f"Events processed: {len(events)}")
        print(f"IP groups analyzed: {len(features)}")
        print(f"Anomalies detected: {len(incidents)}")
        print(f"New incidents stored: {len(new_incidents)}")
        print(f"HIGH alerts sent: {alerts_sent}")


def process_message(message):
    body = json.loads(message["Body"])

    # Ignore S3 notification validation messages
    if body.get("Event") == "s3:TestEvent":
        print("S3 test event received. Skipping.")
        return

    records = body.get("Records", [])

    if not records:
        raise ValueError("SQS message contains no S3 event records.")

    for record in records:
        if record.get("eventSource") != "aws:s3":
            continue

        if not record.get("eventName", "").startswith("ObjectCreated:"):
            continue

        process_s3_record(record)


def main():
    print("CloudSentinel SQS worker started...")

    while True:
        response = sqs.receive_message(
            QueueUrl=QUEUE_URL,
            MaxNumberOfMessages=5,
            WaitTimeSeconds=20
        )

        messages = response.get("Messages", [])

        for message in messages:
            try:
                process_message(message)

                sqs.delete_message(
                    QueueUrl=QUEUE_URL,
                    ReceiptHandle=message["ReceiptHandle"]
                )

                print("SQS message processed and deleted.")

            except Exception as error:
                print(f"Processing failed: {error}")
                print("Message will remain in the queue for retry.")

        time.sleep(1)


if __name__ == "__main__":
    main()
