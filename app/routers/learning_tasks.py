from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import LearningTask, Agent

router = APIRouter(prefix="/learning-tasks", tags=["learning_tasks"])


class LearningTaskCreate(BaseModel):
    agent_id: int
    task_type: str  # mandatory_module / recall_quiz
    module_title: str
    due_at: datetime
    status: str = "pending"


class LearningTaskUpdate(BaseModel):
    task_type: Optional[str] = None
    module_title: Optional[str] = None
    due_at: Optional[datetime] = None
    status: Optional[str] = None


@router.post("/")
def create_learning_task(payload: LearningTaskCreate, db: Session = Depends(get_db)):
    agent = db.query(Agent).filter(Agent.agent_id == payload.agent_id).first()
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")

    if payload.task_type not in {"mandatory_module", "recall_quiz"}:
        raise HTTPException(status_code=400, detail="Invalid task_type")

    if payload.status not in {"pending", "completed", "cancelled"}:
        raise HTTPException(status_code=400, detail="Invalid status")

    task = LearningTask(
        agent_id=payload.agent_id,
        task_type=payload.task_type,
        module_title=payload.module_title,
        due_at=payload.due_at,
        status=payload.status,
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    return {
        "task_id": task.task_id,
        "agent_id": task.agent_id,
        "task_type": task.task_type,
        "module_title": task.module_title,
        "due_at": task.due_at,
        "status": task.status,
    }


@router.get("/")
def list_learning_tasks(db: Session = Depends(get_db)):
    rows = db.query(LearningTask).all()
    return [
        {
            "task_id": row.task_id,
            "agent_id": row.agent_id,
            "task_type": row.task_type,
            "module_title": row.module_title,
            "due_at": row.due_at,
            "status": row.status,
        }
        for row in rows
    ]


@router.get("/{task_id}")
def get_learning_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(LearningTask).filter(LearningTask.task_id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Learning task not found")

    return {
        "task_id": task.task_id,
        "agent_id": task.agent_id,
        "task_type": task.task_type,
        "module_title": task.module_title,
        "due_at": task.due_at,
        "status": task.status,
    }


@router.put("/{task_id}")
def update_learning_task(task_id: int, payload: LearningTaskUpdate, db: Session = Depends(get_db)):
    task = db.query(LearningTask).filter(LearningTask.task_id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Learning task not found")

    if payload.task_type is not None:
        if payload.task_type not in {"mandatory_module", "recall_quiz"}:
            raise HTTPException(status_code=400, detail="Invalid task_type")
        task.task_type = payload.task_type

    if payload.module_title is not None:
        task.module_title = payload.module_title

    if payload.due_at is not None:
        task.due_at = payload.due_at

    if payload.status is not None:
        if payload.status not in {"pending", "completed", "cancelled"}:
            raise HTTPException(status_code=400, detail="Invalid status")
        task.status = payload.status

    db.commit()
    db.refresh(task)

    return {
        "message": "learning task updated",
        "task_id": task.task_id,
    }