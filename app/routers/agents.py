from datetime import time
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Agent

router = APIRouter(prefix="/agents", tags=["agents"])


class AgentCreate(BaseModel):
    agent_name: str
    email: Optional[EmailStr] = None
    line_user_id: Optional[str] = None
    push_device_token: Optional[str] = None
    timezone: str = "Asia/Taipei"
    peak_learning_time: time


class AgentUpdate(BaseModel):
    agent_name: Optional[str] = None
    email: Optional[EmailStr] = None
    line_user_id: Optional[str] = None
    push_device_token: Optional[str] = None
    timezone: Optional[str] = None
    peak_learning_time: Optional[time] = None


@router.post("/")
def create_agent(payload: AgentCreate, db: Session = Depends(get_db)):
    agent = Agent(
        agent_name=payload.agent_name,
        email=payload.email,
        line_user_id=payload.line_user_id,
        push_device_token=payload.push_device_token,
        timezone=payload.timezone,
        peak_learning_time=payload.peak_learning_time,
    )
    db.add(agent)
    db.commit()
    db.refresh(agent)

    return {
        "agent_id": agent.agent_id,
        "agent_name": agent.agent_name,
        "email": agent.email,
        "line_user_id": agent.line_user_id,
        "push_device_token": agent.push_device_token,
        "timezone": agent.timezone,
        "peak_learning_time": agent.peak_learning_time,
    }


@router.get("/")
def list_agents(db: Session = Depends(get_db)):
    rows = db.query(Agent).all()
    return [
        {
            "agent_id": row.agent_id,
            "agent_name": row.agent_name,
            "email": row.email,
            "line_user_id": row.line_user_id,
            "push_device_token": row.push_device_token,
            "timezone": row.timezone,
            "peak_learning_time": row.peak_learning_time,
        }
        for row in rows
    ]


@router.get("/{agent_id}")
def get_agent(agent_id: int, db: Session = Depends(get_db)):
    agent = db.query(Agent).filter(Agent.agent_id == agent_id).first()
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")

    return {
        "agent_id": agent.agent_id,
        "agent_name": agent.agent_name,
        "email": agent.email,
        "line_user_id": agent.line_user_id,
        "push_device_token": agent.push_device_token,
        "timezone": agent.timezone,
        "peak_learning_time": agent.peak_learning_time,
    }


@router.put("/{agent_id}")
def update_agent(agent_id: int, payload: AgentUpdate, db: Session = Depends(get_db)):
    agent = db.query(Agent).filter(Agent.agent_id == agent_id).first()
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")

    if payload.agent_name is not None:
        agent.agent_name = payload.agent_name
    if payload.email is not None:
        agent.email = payload.email
    if payload.line_user_id is not None:
        agent.line_user_id = payload.line_user_id
    if payload.push_device_token is not None:
        agent.push_device_token = payload.push_device_token
    if payload.timezone is not None:
        agent.timezone = payload.timezone
    if payload.peak_learning_time is not None:
        agent.peak_learning_time = payload.peak_learning_time

    db.commit()
    db.refresh(agent)

    return {
        "message": "agent updated",
        "agent_id": agent.agent_id,
    }