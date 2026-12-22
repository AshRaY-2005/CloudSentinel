
from fastapi import APIRouter, HTTPException, Query
from fastapi import APIRouter, HTTPException, Query, Body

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
