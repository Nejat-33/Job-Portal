from pydantic import BaseModel , ConfigDict, Field, field_validator
from typing import Optional
from datetime import datetime


class Job(BaseModel):
    title: str
    description: str
    salery: Optional[str] = None
    employment_type : str




class JobCreate(BaseModel):
    title: str = Field(..., min_length=5, max_length=100)
    description: str = Field(..., min_length=50) 
    employment_type: str
    phone_nummber: int

    min_salary: int = Field(..., gt=0)
    max_salary: int = Field(..., gt=0)
    

    agrees_to_fair_hiring: bool = Field(..., description="Must agree to non-discrimination policy")
    
    @field_validator('max_salary')
    def salary_range_must_be_valid(cls, v, values):
        if 'min_salary' in values and v < values['min_salary']:
            raise ValueError("Max salary cannot be less than min salary")
        return v



class JobOut(Job):
    id: int
    recriter_id : int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


