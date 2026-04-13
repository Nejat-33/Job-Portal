from sqlalchemy import select
from app.models.models import Job, Application
from fastapi import HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from .extractPdf import extract_text_from_pdf


def score_application(job_requirment: str, candidate_resume_text: str):
    req_set = set(job_requirment.lower().split(", "))
    resume_str = set(candidate_resume_text.lower().split())

    matches = req_set.intersection(resume_str)

    if not req_set:
        return 0.0
    
    score = (len(matches)/ len(req_set))*100

    return round(score, 2)



async def rank_pase1(app_id: int, job_id: int, resume_text: int, db: AsyncSession = Depends(get_db)):

    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalars().first()

    if not job:
        raise HTTPException("job noy found")
    
    job_requirment = job.phase1_keywords

    resume = extract_text_from_pdf(resume_text)

    score = score_application(job_requirment, resume)

    result2 = await db.execute(select(Application).where(Application.id == app_id))
    application = result2.scalar_one()

    application.phase_1_score = score
    await db.commit()
    
    return {"status": "success"}