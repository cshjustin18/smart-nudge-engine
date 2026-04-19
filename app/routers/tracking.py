from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import DispatchQueueLog

router = APIRouter(prefix="/tracking", tags=["tracking"])


@router.post("/open/{tracking_token}")
def mark_open(tracking_token: str, db: Session = Depends(get_db)):
    dispatch = (
        db.query(DispatchQueueLog)
        .filter(DispatchQueueLog.tracking_token == tracking_token)
        .first()
    )

    if dispatch is None:
        raise HTTPException(status_code=404, detail="Dispatch record not found")

    dispatch.status = "opened"
    dispatch.opened_timestamp = datetime.now()

    db.commit()
    db.refresh(dispatch)

    return {
        "message": "open tracked",
        "dispatch_id": dispatch.dispatch_id,
        "opened_timestamp": dispatch.opened_timestamp,
    }