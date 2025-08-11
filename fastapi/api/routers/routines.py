from pydantic import BaseModel
from typing import List, Optional
from fastapi import APIRouter
from sqlalchemy.orm import joinedload
from api.models import Routine, Workout
from api.deps import db_dependecy, user_dependency

router = APIRouter(
    prefix="/routines",
    tags=["routines"]
)

class RoutineBase(BaseModel):
    name: str
    description: Optional[str] = None

class RoutineCreate(RoutineBase):
    workouts: List[int] = [] # List of workout IDs to associate with the routine

@router.get("/")
def get_routines(db: db_dependecy, user: user_dependency):
    routines = db.query(Routine).options(joinedload(Routine.workouts)).filter(Routine.user_id == user.get("id")).all()
    return routines

@router.post("/")
def create_routine(db: db_dependecy, user: user_dependency, routine: RoutineCreate):
    db_routine = Routine(name=routine.name, description=routine.description, user_id=user.get("id"))
    for workout_id in routine.workouts:
        workout = db.query(Workout).filter(Workout.id == workout_id).first()
        if workout:
            db_routine.workouts.append(workout)
    db.add(db_routine)
    db.commit()
    db.refresh(db_routine)
    db_routines = db.query(Routine).options(joinedload(Routine.workouts)).filter(Routine.id == db_routine.id).first()
    return db_routines

@router.delete("/")
def delete_routine(db: db_dependecy, user: user_dependency, routine_id: int):
    db_routine = db.query(Routine).filter(Routine.id == routine_id, Routine.user_id == user.get("id")).first()
    if db_routine:
        db.delete(db_routine)
        db.commit()
        return db_routine
    else:
        return {"message": "Routine not found"}