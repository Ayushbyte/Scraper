from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.workers.job_queue import job_queue

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.get("/{job_id}")
def get_job(job_id: str):
    state = job_queue.get(job_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return {
        "job_id": state.job_id,
        "status": state.status,
        "result": state.result,
        "error": state.error,
    }

