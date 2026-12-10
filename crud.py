from sqlalchemy.orm import Session

import models
import schemas


def create_leave(db: Session, leave_data: schemas.LeaveCreate):
    new_leave = models.EmployeeLeave(
        employee_name=leave_data.employee_name,
        department=leave_data.department,
        leave_type=leave_data.leave_type,
        number_of_days=leave_data.number_of_days,
        approval_status=leave_data.approval_status,
    )
    db.add(new_leave)
    db.commit()
    db.refresh(new_leave)
    return new_leave


def get_all_leaves(db: Session):
    return db.query(models.EmployeeLeave).all()


def get_leave_by_id(db: Session, leave_id: int):
    return db.query(models.EmployeeLeave).filter(models.EmployeeLeave.leave_id == leave_id).first()


def update_leave_status(db: Session, leave: models.EmployeeLeave, new_status: str):
    leave.approval_status = new_status
    db.commit()
    db.refresh(leave)
    return leave


def delete_leave(db: Session, leave: models.EmployeeLeave):
    db.delete(leave)
    db.commit()


def get_pending_leaves(db: Session):
    return db.query(models.EmployeeLeave).filter(models.EmployeeLeave.approval_status == "Pending").all()
