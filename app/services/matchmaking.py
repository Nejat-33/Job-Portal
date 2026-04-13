from fastapi import BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.models import Application, User, Job
from app.services.email import send_info_to_candidate, send_info_to_recruiter



async def check_and_release_contact_info(application_id: int, db: AsyncSession, background_tasks: BackgroundTasks):
    app = await db.get(Application, application_id)
    
    if app.recruiter_paid:

        candidate = await db.get(User, app.candidate_id)
        job = await db.get(Job, app.job_id)
        recruiter = await db.get(User, job.recruiter_id)
        

        app.match_finalized = True
        await db.commit()


        background_tasks.add_task(send_info_to_candidate, candidate, recruiter, job)
        background_tasks.add_task(send_info_to_recruiter, recruiter, candidate,app.resume_url,  job)

