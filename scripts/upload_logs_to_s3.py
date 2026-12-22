import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.storage.s3_client import upload_file

LOG_FILE = ROOT / "data/raw/security_logs.jsonl"


def main():
    if not LOG_FILE.exists():
        raise FileNotFoundError(LOG_FILE)

    s3_key = upload_file(LOG_FILE)

    print("Raw logs uploaded successfully!")
    print("Bucket: cloudsentinel-raw-logs")
    print("S3 key:", s3_key)


if __name__ == "__main__":
    main()