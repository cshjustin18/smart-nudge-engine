from datetime import time
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import AgentPreference

router = APIRouter(prefix="/preferences", tags=["preferences"])


class PreferenceCreateOrUpdate(BaseModel):
    preferred_channel: str
    dnd_start_time: Optional[time] = None
    dnd_end_time: Optional[time] = None
    is_opted_out: bool = False


@router.put("/{agent_id}")
def upsert_preferences(agent_id: int, payload: PreferenceCreateOrUpdate, db: Session = Depends(get_db)):
    pref = db.query(AgentPreference).filter(AgentPreference.agent_id == agent_id).first()

    if pref is None:
        pref = AgentPreference(agent_id=agent_id)
        db.add(pref)

    pref.preferred_channel = payload.preferred_channel
    pref.dnd_start_time = payload.dnd_start_time
    pref.dnd_end_time = payload.dnd_end_time
    pref.is_opted_out = payload.is_opted_out

    db.commit()
    db.refresh(pref)

    return {
        "message": "preferences updated",
        "agent_id": pref.agent_id,
        "preferred_channel": pref.preferred_channel,
    }


@router.get("/{agent_id}")
def get_preferences(agent_id: int, db: Session = Depends(get_db)):
    pref = db.query(AgentPreference).filter(AgentPreference.agent_id == agent_id).first()
    if pref is None:
        raise HTTPException(status_code=404, detail="Preference not found")

    return {
        "agent_id": pref.agent_id,
        "preferred_channel": pref.preferred_channel,
        "dnd_start_time": pref.dnd_start_time,
        "dnd_end_time": pref.dnd_end_time,
        "is_opted_out": pref.is_opted_out,
    }