from sqlalchemy import Column, Integer, String

from database import Base


class EmployeeLeave(Base):
    __tablename__ = "employee_leaves"

    leave_id = Column(Integer, primary_key=True, index=True)
    employee_name = Column(String, nullable=False)
    department = Column(String, nullable=False)
    leave_type = Column(String, nullable=False)
    number_of_days = Column(Integer, nullable=False)
    approval_status = Column(String, nullable=False, default="Pending")
