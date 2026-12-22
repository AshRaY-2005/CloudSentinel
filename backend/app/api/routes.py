
from fastapi import APIRouter, HTTPException, Query
from fastapi import APIRouter, HTTPException, Query, Body
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from backend.app.generator.generate_logs import generate_dataset
from backend.app.storage.s3_client import upload_file
from backend.app.storage.s3_client import (
    list_log_batches,
    get_logs_from_batch
)
from backend.app.storage.dynamodb_client import (
    get_incidents,
    get_incident_by_id,
    update_incident_status
)
from backend.app.storage.dynamodb_client import (
    get_incidents,
    get_incident_by_id
)

router = APIRouter(prefix="/api", tags=["CloudSentinel"])


@router.get("/health")
def health():
    return {"status": "healthy", "service": "CloudSentinel"}


@router.get("/incidents")
def list_incidents(
    limit: int = Query(default=100, ge=1, le=500)
):
    incidents = get_incidents()
    return {
        "count": len(incidents),
        "incidents": incidents[:limit]
    }


@router.get("/incidents/{incident_id}")
def incident_detail(incident_id: str):
    incident = get_incident_by_id(incident_id)

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    return incident


@router.get("/stats")
def dashboard_stats():
    incidents = get_incidents()

    severity_counts = {
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0
    }

    total_events = 0

    for incident in incidents:
        severity = incident.get("severity", "LOW")
        if severity in severity_counts:
            severity_counts[severity] += 1

        features = incident.get("features", {})
        total_events += int(features.get("request_count", 0))

    return {
        "total_incidents": len(incidents),
        "total_events_in_incident_groups": total_events,
        "severity_counts": severity_counts,
        "open_incidents": sum(
            1 for incident in incidents
            if incident.get("status") == "OPEN"
        )
    }

@router.patch("/incidents/{incident_id}/status")
def change_incident_status(
    incident_id: str,
    status: str = Body(embed=True)
):
    allowed_statuses = {"OPEN", "INVESTIGATING", "RESOLVED"}

    if status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Status must be OPEN, INVESTIGATING, or RESOLVED"
        )

    incident = update_incident_status(incident_id, status)

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    return {
        "message": "Incident status updated",
        "incident": incident
    }
@router.get("/logs/batches")
def get_log_batches(
    limit: int = Query(default=20, ge=1, le=100)
):
    batches = list_log_batches(limit)

    return {
        "count": len(batches),
        "batches": batches
    }


@router.get("/logs")
def get_security_logs(
    batch: str = Query(...),
    limit: int = Query(default=200, ge=1, le=1000)
):
    try:
        logs = get_logs_from_batch(batch, limit)
        return {
            "count": len(logs),
            "logs": logs
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
@router.post("/logs/generate")
def generate_and_upload_logs():
    try:
        # Generate a fresh batch with recent timestamps
        events, _ = generate_dataset(
            seed=None,
            base_time=datetime.now(timezone.utc) - timedelta(days=1)
        )

        # Create a unique batch file
        batch_id = datetime.now(timezone.utc).strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        project_root = Path(__file__).resolve().parents[3]

        file_path = (
            project_root
            / "data"
            / "raw"
            / "batches"
            / f"security_logs_{batch_id}.jsonl"
        )

        file_path.parent.mkdir(parents=True, exist_ok=True)

        # Save raw events only — never upload ground-truth labels
        with open(file_path, "w", encoding="utf-8") as file:
            for event in events:
                file.write(json.dumps(event) + "\n")

        # Upload to S3 and trigger the existing pipeline
        s3_key = f"raw-logs/batches/{file_path.name}"
        uploaded_key = upload_file(file_path, s3_key=s3_key)

        return {
            "message": "Logs generated and uploaded successfully",
            "event_count": len(events),
            "batch": uploaded_key
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )