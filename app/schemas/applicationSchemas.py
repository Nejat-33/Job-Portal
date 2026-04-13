from pydantic import BaseModel, ConfigDict
from app.models.models import ApplicationStatus
from datetime import datetime

class ApplicationCreate(BaseModel):
    job_id: int
    resume_url: str
    candidate_id: int
    
class ApplicationOut(BaseModel):
    id: int
    job_id: int
    candidate_id: int
    status: ApplicationStatus
    applied_at: datetime
    resume_url: str

    model_config = ConfigDict(from_attributes=True)
