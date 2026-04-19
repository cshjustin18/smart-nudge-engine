from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import DispatchQueueLog

router = APIRouter(prefix="/dispatch-logs", tags=["dispatch_logs"])


@router.get("/")
def list_dispatch_logs(db: Session = Depends(get_db)):
    rows = db.query(DispatchQueueLog).all()
    return [
        {
            "dispatch_id": row.dispatch_id,
            "agent_id": row.agent_id,
            "task_id": row.task_id,
            "template_id": row.template_id,
            "channel_type": row.channel_type,
            "scheduled_dispatch_time": row.scheduled_dispatch_time,
            "status": row.status,
            "tracking_token": row.tracking_token,
            "provider_message_id": row.provider_message_id,
            "retry_count": row.retry_count,
            "last_error": row.last_error,
            "sent_timestamp": row.sent_timestamp,
            "opened_timestamp": row.opened_timestamp,
        }
        for row in rows
    ]


@router.get("/{dispatch_id}")
def get_dispatch_log(dispatch_id: int, db: Session = Depends(get_db)):
    row = db.query(DispatchQueueLog).filter(DispatchQueueLog.dispatch_id == dispatch_id).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Dispatch log not found")

    return {
        "dispatch_id": row.dispatch_id,
        "agent_id": row.agent_id,
        "task_id": row.task_id,
        "template_id": row.template_id,
        "channel_type": row.channel_type,
        "scheduled_dispatch_time": row.scheduled_dispatch_time,
        "status": row.status,
        "tracking_token": row.tracking_token,
        "provider_message_id": row.provider_message_id,
        "retry_count": row.retry_count,
        "last_error": row.last_error,
        "sent_timestamp": row.sent_timestamp,
        "opened_timestamp": row.opened_timestamp,
    }