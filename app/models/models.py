from sqlalchemy import Integer, UniqueConstraint,Text, String, ForeignKey, DateTime, Boolean
from app.core.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
import enum
from sqlalchemy import Enum

class UserRole(str, enum.Enum):
    CANDIDATE = "candidate"
    RECRUITER = "recruiter"
    ADMIN = "admin"

class Employment_type(str, enum.Enum):
    FULL_TIME = "full-time"
    CONTRACT = "contract"
    PART_TIME= "part-time"

class ApplicationStatus(str, enum.Enum):
    APPLIED = "applied"      
    SHORTLISTED = "shortlisted" 
    SELECTED = "selected"    
    REJECTED = "rejected"

class User(Base):
    __tablename__ =  "users"
 
    id : Mapped[int] =  mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(index=True)
    full_name: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.CANDIDATE)
    is_active: Mapped[bool] = mapped_column(Boolean , default=True)
    phone_number: Mapped[int] = mapped_column(unique=True)
    applications :Mapped[list["Application"]] = relationship(back_populates="candidate")
    posted_job : Mapped[list["Job"]] = relationship(back_populates="recruiter")


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(Text)
    salary_range: Mapped[str | None] = mapped_column(String)
    employment_type: Mapped[Employment_type] = mapped_column(Enum(Employment_type))
    num_position : Mapped[int] = mapped_column(default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime, default =lambda:datetime.now(timezone.utc))
    phase1_keywords: Mapped[str] = mapped_column(Text)
    phase1_min_exprience: Mapped[int] = mapped_column(default=0)
    phase2_criteria: Mapped[str] = mapped_column(Text)

    required_skills: Mapped[str] = mapped_column(Text)

    recruiter_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    recruiter: Mapped["User"] = relationship(back_populates="posted_job")
    applications : Mapped[list["Application"]] = relationship(back_populates="job")


class Application(Base):
    __tablename__ = "application"

    id : Mapped [int]= mapped_column(Integer, index=True, primary_key=True)
    job_id : Mapped[int] = mapped_column(ForeignKey("jobs.id"))
    candidate_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    status:Mapped[ApplicationStatus] = mapped_column(Enum(ApplicationStatus), default=ApplicationStatus.APPLIED)
    resume_url: Mapped[str] = mapped_column(String(500))

    phase_1_score: Mapped[float] = mapped_column(default=0.0)
    phase_2_score: Mapped[float] = mapped_column(default=0.0)
    recruiter_paid: Mapped[bool] = mapped_column(default=False)
    match_finalized: Mapped[bool] = mapped_column(default=False)
    applied_at: Mapped[datetime] = mapped_column(DateTime, default= lambda : datetime.now(timezone.utc))
    
    candidate: Mapped["User"] = relationship(back_populates="applications")
    job: Mapped["Job"] = relationship(back_populates="applications")

    __table_args__ = (UniqueConstraint("job_id", "candidate_id", name= "_job_candidate_uc"), )




