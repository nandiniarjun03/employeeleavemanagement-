from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class LeaveCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    employee_name: str = Field(min_length=1, max_length=100)
    department: str = Field(min_length=1, max_length=100)
    leave_type: str = Field(min_length=1, max_length=50)
    number_of_days: int = Field(ge=1, le=30)
    approval_status: Literal["Pending", "Approved", "Rejected"] = "Pending"


class LeaveStatusUpdate(BaseModel):
    approval_status: Literal["Pending", "Approved", "Rejected"]


class LeaveResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    leave_id: int
    employee_name: str
    department: str
    leave_type: str
    number_of_days: int
    approval_status: str
