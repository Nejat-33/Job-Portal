from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends, HTTPException, Query, APIRouter, BackgroundTasks
from app.core.database import get_db
from app.models.models import Job, User, Application, ApplicationStatus
from app.schemas.jobSchemas import JobCreate, JobOut
from app.api.auth import get_current_user
from sqlalchemy import select, update
from app.services.email import send_acceptance_notification
from app.services.moderation import validate_job_safety


job_router = APIRouter(prefix= "/jobs", tags=["jobs"])


@job_router.post("/", response_model=JobOut)
async def create_job(job: JobCreate, user : User = Depends(get_current_user),db: AsyncSession = Depends(get_db)):

    if user.role != "recruiter":
        raise HTTPException(status_code=403, detail="only recriters can post jobs")
    
    is_safe, reason = validate_job_safety(job.description)
    if not is_safe:
        raise HTTPException(status_code=400, detail=reason)
    

    if job.num_positions > 50:
         raise HTTPException(status_code=400, detail="Standard accounts limited to 50 hires per post.")
    
    new_job = Job(
        **job.model_dump(), recruiter_id = user.id
    )

    db.add(new_job)
    await db.commit()
    await db.refresh(new_job)
    return new_job



@job_router.get("/", response_model=list[JobOut])
async def get_jobs(db: AsyncSession = Depends(get_db), skip: int = 0, limit: int = 10,
                    search : str | None =  Query(None, min_length=3)):
    
    query = select(Job)

    if search:
        query = query.where(Job.title.ilike(f"%{search}%"))
    query = query.offset(skip).limit(limit).order_by(Job.created_at.desc())

    result = await db.execute(query)
    return result.scalars().all() 


@job_router.get('/{job_id}/get_all')
async def get_all_candidate(job_id: int, db: AsyncSession = Depends(get_db)):
    qry = select(Application).where(Application.job_id == job_id, Application.status == ApplicationStatus.APPLIED)
    result = await db.execute(qry)
    apps = result.scalars.all()
    return apps


@job_router.get("/{job_id}/short_listed")
async def short_listed_candidate(job_id: int, db: AsyncSession = Depends(get_db)):

    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one()

    shortlist_limit = job.num_position * 3

    query = (select(Application).where(Application.job_id == job_id, Application.status == ApplicationStatus.APPLIED)
             .order_by(Application.phase_1_score.desc()).limit(shortlist_limit))
    
    result = await db.execute(query)
    top_app = result.scalars().all()
    toplisted_id = [top.id for top in top_app]

    for app in top_app:
        app.status = ApplicationStatus.SHORTLISTED
    
    reject_qry = (
        update(Application)
        .where(Job.id == job_id)
        .where(Application.status.not_in(toplisted_id))
        .values(status = ApplicationStatus.REJECTED)
    )
    
    await db.execute(reject_qry)
    await db.commit()
    return {"shortlisted_count": len(top_app), "target_positions": job.num_positions}


@job_router.get("/{job_id}/final_winner")
async def get_final_candidate(job_id: int, db: AsyncSession = Depends(get_db)):

    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one()

    query = (
        select(User).join(Application).order_by(Application.phase_2_score.desc())
        .limit(job.num_position)
    )

    result2 = await db.execute(query)
    winner = result2.scalars().all()

    return winner



@job_router.post("/{job_id}/confirmation-selecttion")
async def confirm_selction(job_id : int, background_task : BackgroundTasks , db: AsyncSession = Depends(get_db)):
    job = await db.execute(select(Job).where(Job.id == job_id))

    query =select(Application).where(Application.job_id == job_id, Application.status == ApplicationStatus.SHORTLISTED).order_by(
        Application.phase_2_score.desc()).limit(job.num_position)
    
    result = await db.execute(query)
    apps = result.scalars().all()
    winners_id = [app.id for app in apps]

    for app in apps:
        if app.status != ApplicationStatus.SELECTED:
            app.status = ApplicationStatus.SELECTED

            user = await db.get(User, app.candidate_id)

            background_task(
                 send_acceptance_notification,
                 user.email,
                 job.title,
                 user.full_name
            )
    
    regection_qy = (
         update(Application).where(Application.job_id == job_id).
         where(Application.id.not_in(winners_id)).values(status = ApplicationStatus.REJECTED)
     )
    await db.execute(regection_qy)
    await db.commit()
    return {"message": "Hiring process finalized."}

@job_router.get('/get_all_my_post')
async def get_all_my_post(current_user, db: AsyncSession = Depends(get_db)):
    qry = select(Job).where(Job.recruiter_id == current_user).order_by(Job.created_at.desc())
    result = await db.execute(qry)
    return result.scalars().all()
