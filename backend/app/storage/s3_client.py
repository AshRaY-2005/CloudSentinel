import boto3
from pathlib import Path

AWS_REGION = "ap-southeast-2"
BUCKET_NAME = "cloudsentinel-raw-logs"


def upload_file(file_path):
    file_path = Path(file_path)

    s3 = boto3.client("s3", region_name=AWS_REGION)

    s3_key = (
        f"raw-logs/{file_path.name}"
    )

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