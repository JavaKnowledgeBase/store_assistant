from fastapi import APIRouter, BackgroundTasks, HTTPException, status

from app.models.schemas import PipelineJobAccepted, PipelineJobStatus, PipelineRunRequest
from app.services.pipeline_jobs import create_job, execute_pipeline_job, get_job

router = APIRouter(prefix="/pipeline", tags=["pipeline"])


@router.post("/run", response_model=PipelineJobAccepted, status_code=status.HTTP_202_ACCEPTED)
def run_pipeline(payload: PipelineRunRequest, background_tasks: BackgroundTasks) -> PipelineJobAccepted:
    # Async entrypoint: accept request, enqueue background orchestration, return job id.
    job_id = create_job()
    background_tasks.add_task(execute_pipeline_job, job_id, payload.model_dump())
    return PipelineJobAccepted(job_id=job_id, status="queued")


@router.get("/jobs/{job_id}", response_model=PipelineJobStatus)
def get_pipeline_job(job_id: str) -> PipelineJobStatus:
    # Poll endpoint for frontend/clients to track async execution state.
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Pipeline job not found")
    return PipelineJobStatus(
        job_id=job["job_id"],
        status=job["status"],
        created_at=job["created_at"],
        updated_at=job["updated_at"],
        result=job["result"],
        error=job["error"],
    )
