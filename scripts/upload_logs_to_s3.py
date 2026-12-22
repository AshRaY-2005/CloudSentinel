
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.storage.s3_client import upload_file

LOG_FILE = ROOT / "data/raw/security_logs.jsonl"


def main():
    if not LOG_FILE.exists():
        raise FileNotFoundError(LOG_FILE)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    s3_key = f"raw-logs/batches/security_logs_{timestamp}.jsonl"

    uploaded_key = upload_file(LOG_FILE, s3_key=s3_key)

    print("Raw logs uploaded successfully!")
    print("Bucket: cloudsentinel-raw-logs")
    print("S3 key:", uploaded_key)


if __name__ == "__main__":
    main()
