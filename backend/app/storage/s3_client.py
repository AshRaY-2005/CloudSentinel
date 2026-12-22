
import boto3
from pathlib import Path
import json

AWS_REGION = "ap-southeast-2"
BUCKET_NAME = "cloudsentinel-raw-logs"


def upload_file(file_path, s3_key=None):
    file_path = Path(file_path)

    s3 = boto3.client("s3", region_name=AWS_REGION)

    if s3_key is None:
        s3_key = f"raw-logs/{file_path.name}"

    s3.upload_file(
        str(file_path),
        BUCKET_NAME,
        s3_key
    )

    return s3_key


def download_file(s3_key, destination):
    s3 = boto3.client("s3", region_name=AWS_REGION)

    s3.download_file(
        BUCKET_NAME,
        s3_key,
        str(destination)
    )

def list_log_batches(limit=20):
    s3 = boto3.client("s3", region_name=AWS_REGION)

    response = s3.list_objects_v2(
        Bucket=BUCKET_NAME,
        Prefix="raw-logs/batches/"
    )

    batches = response.get("Contents", [])

    batches.sort(
        key=lambda item: item["LastModified"],
        reverse=True
    )

    return [
        {
            "key": item["Key"],
            "size": item["Size"],
            "uploaded_at": item["LastModified"].isoformat()
        }
        for item in batches[:limit]
        if item["Key"].endswith(".jsonl")
    ]


def get_logs_from_batch(s3_key, limit=200):
    if not s3_key.startswith("raw-logs/batches/") or not s3_key.endswith(".jsonl"):
        raise ValueError("Invalid log batch key")

    s3 = boto3.client("s3", region_name=AWS_REGION)

    response = s3.get_object(
        Bucket=BUCKET_NAME,
        Key=s3_key
    )

    content = response["Body"].read().decode("utf-8")

    logs = []

    for line in content.splitlines():
        if not line.strip():
            continue

        try:
            logs.append(json.loads(line))
        except json.JSONDecodeError:
            continue

    return logs[:limit]
