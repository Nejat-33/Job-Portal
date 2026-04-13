from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.models import User, Application
from app.api.auth import get_current_user
from app.core.database import get_db
from sqlalchemy import select
from app.models.models import Job
from app.services.email import send_application_alert
from app.services.score import rank_candidate
from app.services.save_file import save_file


app_router = APIRouter(prefix="/apply", tags=["applications"])


@app_router.post("/{job_id}")
async def apply_for_job(job_id : int, background_task: BackgroundTasks, file : UploadFile = File(...),
                        db: AsyncSession = Depends(get_db),current_user: User = Depends(get_current_user)):

    if current_user.role != "candidate":
        raise HTTPException(status_code=401, detail="only candidate can apply to job")
    
    if file.content_type != "application/pdf":
        raise HTTPException("only pdf resume file accepted")
    
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalars().first()


    if not job:
        raise HTTPException("Job is not found")
    
    resume = await save_file(file, user_id = current_user.id)

    new_application = Application(
        job_id = job_id,
        resume_url = resume,
        candidate_id = current_user.id
    )
    db.add(new_application)
    await db.commit()
    await db.refresh(new_application)

    recruiter_email = job.recruiter.email

    background_task.add_task(send_application_alert, recruiter_email, job.title , current_user.full_name)
    background_task.add_task(rank_candidate, new_application.id,job_id, file.file.read())

    return {"message": "Application submitted. Our system is currently ranking your profile."}


@app_router.get('/get_my_app')
async def get_my_application(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    qry = select(Application).where(Application.candidate_id == current_user)

    result = await db.execute(qry)
    return result.scalars().all()




async def rank_phase_1(application_id: int, job_id: int, resume_text: str, db: AsyncSession):
    job = await db.get(Job, job_id)
    
    required_terms = [term.strip().lower() for term in job.phase1_keywords.split(",")]
    resume_lower = resume_text.lower()
    
    matches = sum(1 for term in required_terms if term in resume_lower)
    
    total_required = len(required_terms)
    score = (matches / total_required) * 100 if total_required > 0 else 0
    
    app = await db.get(Application, application_id)
    app.phase_1_score = score
    await db.commit()