from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

import crud
import models
import schemas
from database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Employee Leave Policy Management System")


def find_leave_or_404(db: Session, leave_id: int):
    leave = crud.get_leave_by_id(db, leave_id)
    if leave is None:
        raise HTTPException(status_code=404, detail=f"Leave request with ID {leave_id} not found")
    return leave


@app.get("/")
def home():
    return {"message": "Employee Leave Policy Management System is running"}


@app.post("/leaves", response_model=schemas.LeaveResponse, status_code=201)
def apply_for_leave(leave_data: schemas.LeaveCreate, db: Session = Depends(get_db)):
    return crud.create_leave(db, leave_data)


@app.get("/leaves", response_model=list[schemas.LeaveResponse])
def get_all_leaves(db: Session = Depends(get_db)):
    return crud.get_all_leaves(db)


@app.get("/leaves/pending", response_model=list[schemas.LeaveResponse])
def get_pending_leaves(db: Session = Depends(get_db)):
    return crud.get_pending_leaves(db)


@app.get("/leaves/{leave_id}", response_model=schemas.LeaveResponse)
def get_leave(leave_id: int, db: Session = Depends(get_db)):
    return find_leave_or_404(db, leave_id)


@app.put("/leaves/{leave_id}", response_model=schemas.LeaveResponse)
def update_leave_status(leave_id: int, status_data: schemas.LeaveStatusUpdate, db: Session = Depends(get_db)):
    leave = find_leave_or_404(db, leave_id)
    return crud.update_leave_status(db, leave, status_data.approval_status)


@app.delete("/leaves/{leave_id}")
def delete_leave(leave_id: int, db: Session = Depends(get_db)):
    leave = find_leave_or_404(db, leave_id)
    crud.delete_leave(db, leave)
    return {"message": f"Leave request with ID {leave_id} deleted successfully"}
