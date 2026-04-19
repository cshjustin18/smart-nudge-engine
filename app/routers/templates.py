from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import NotificationTemplate

router = APIRouter(prefix="/templates", tags=["templates"])


class TemplateCreate(BaseModel):
    trigger_type: str
    channel_type: str
    title_template: Optional[str] = None
    message_body_string: str
    is_active: bool = True


@router.post("/")
def create_template(payload: TemplateCreate, db: Session = Depends(get_db)):
    row = NotificationTemplate(
        trigger_type=payload.trigger_type,
        channel_type=payload.channel_type,
        title_template=payload.title_template,
        message_body_string=payload.message_body_string,
        is_active=payload.is_active,
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    return {
        "template_id": row.template_id,
        "trigger_type": row.trigger_type,
        "channel_type": row.channel_type,
        "title_template": row.title_template,
        "message_body_string": row.message_body_string,
        "is_active": row.is_active,
    }


@router.get("/")
def list_templates(db: Session = Depends(get_db)):
    rows = db.query(NotificationTemplate).all()
    return [
        {
            "template_id": row.template_id,
            "trigger_type": row.trigger_type,
            "channel_type": row.channel_type,
            "title_template": row.title_template,
            "message_body_string": row.message_body_string,
            "is_active": row.is_active,
        }
        for row in rows
    ]


@router.get("/{template_id}")
def get_template(template_id: int, db: Session = Depends(get_db)):
    row = db.query(NotificationTemplate).filter(NotificationTemplate.template_id == template_id).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Template not found")

    return {
        "template_id": row.template_id,
        "trigger_type": row.trigger_type,
        "channel_type": row.channel_type,
        "title_template": row.title_template,
        "message_body_string": row.message_body_string,
        "is_active": row.is_active,
    }