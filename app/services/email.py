from email.message import EmailMessage
from app.core.config import setting
import smtplib


def send_application_alert(to_email: str, job_title: str, candidate_name: str):
    msg = EmailMessage()
    msg.set_content(f"Hello! {candidate_name} has just applied for the '{job_title}' position.")
    msg["Subject"] = "New Application: {job_title}"
    msg["From"] = setting.EMAIL_FORM
    msg["To"] = to_email

    with smtplib.SMTP(setting.SMTP_SERVER, setting.SMTP_PORT) as server:
        server.starttls()
        server.login(setting.SMTP_USER, setting.SMTP_PASSWORD)
        server.send_message(msg)



async def send_info_to_candidate( candidate, recruiter, job):
    content = (
        f"Congratulations! You've matched for {job.title}.\n"
        f"Recruiter Name: {recruiter.full_name}\n"
        f"Phone: {recruiter.phone_number}\n"
        f"Address: {recruiter.company_address}\n"
    )
    
    msg = EmailMessage()
    msg.set_content(content)
    msg["Subject"] =  f"Job Offer Update: {job.title}"
    msg["From"] = setting.EMAIL_FROM
    msg["To"] = candidate.email

    with smtplib.SMTP(setting.SMTP_SERVER, setting.SMTP_PORT) as server:
        server.starttls()
        server.login(setting.SMTP_USER, setting.SMTP_PASSWORD)
        server.send_message(msg)


async def send_info_to_recruiter(recruiter, candidate,resume_url, job):
    msg = EmailMessage()
    msg["Subject"] = f"MATCH FINALIZED: Contact Details for {job.title}"
    msg["From"] = setting.EMAIL_FROM
    msg["To"] = recruiter.email

    content = f"""
    Hello,

    The payment for the position '{job_title}' has been confirmed. 

    --- CANDIDATE DETAILS ---
    Name: {candidate.full_name}
    Email: {candidate.email}
    Phone: {candidate.phone_number}
    Resume: {resume_url}
    --------------------------

    Thank you for using Nova ATS.
    """
    msg.set_content(content)

    with smtplib.SMTP(setting.SMTP_SERVER, setting.SMTP_PORT) as server:
        server.starttls()
        server.login(setting.SMTP_USER, setting.SMTP_PASSWORD)
        server.send_message(msg)
 