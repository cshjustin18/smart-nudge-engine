from datetime import datetime, time
from typing import Optional
from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import (
    Agent,
    AgentPreference,
    NotificationTemplate,
    LearningTask,
    DispatchQueueLog,
)
def clean_text(value: str) -> str:
    if not value:
        return ""
    return (
        value.replace("\xa0", " ")
             .replace("\u200b", "")
             .replace("\ufeff", "")
             .strip()
    )
router = APIRouter(tags=["web_pages"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@router.get("/ui/preferences")
def preferences_page(request: Request, db: Session = Depends(get_db)):
    agents = db.query(Agent).all()
    prefs = db.query(AgentPreference).all()
    return templates.TemplateResponse(
        "preferences.html",
        {
            "request": request,
            "agents": agents,
            "prefs": prefs,
        },
    )


@router.post("/ui/preferences")
def update_preferences_form(
    agent_id: int = Form(...),
    preferred_channel: str = Form(...),
    dnd_start_time: str = Form(""),
    dnd_end_time: str = Form(""),
    is_opted_out: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    pref = db.query(AgentPreference).filter(AgentPreference.agent_id == agent_id).first()

    if pref is None:
        pref = AgentPreference(agent_id=agent_id)
        db.add(pref)

    pref.preferred_channel = preferred_channel
    pref.dnd_start_time = time.fromisoformat(dnd_start_time) if dnd_start_time else None
    pref.dnd_end_time = time.fromisoformat(dnd_end_time) if dnd_end_time else None
    pref.is_opted_out = is_opted_out == "on"

    db.commit()
    return RedirectResponse(url="/ui/preferences", status_code=303)


@router.get("/ui/preferences/edit/{agent_id}")
def edit_preference_page(agent_id: int, request: Request, db: Session = Depends(get_db)):
    pref = db.query(AgentPreference).filter(AgentPreference.agent_id == agent_id).first()
    agent = db.query(Agent).filter(Agent.agent_id == agent_id).first()

    if agent is None:
        return RedirectResponse(url="/ui/preferences", status_code=303)

    return templates.TemplateResponse(
        "preference_edit.html",
        {
            "request": request,
            "agent": agent,
            "pref": pref,
        },
    )


@router.post("/ui/preferences/edit/{agent_id}")
def update_preference_form(
    agent_id: int,
    preferred_channel: str = Form(...),
    dnd_start_time: str = Form(""),
    dnd_end_time: str = Form(""),
    is_opted_out: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    pref = db.query(AgentPreference).filter(AgentPreference.agent_id == agent_id).first()

    if pref is None:
        pref = AgentPreference(agent_id=agent_id)
        db.add(pref)

    pref.preferred_channel = clean_text(preferred_channel)
    pref.dnd_start_time = time.fromisoformat(dnd_start_time) if dnd_start_time else None
    pref.dnd_end_time = time.fromisoformat(dnd_end_time) if dnd_end_time else None
    pref.is_opted_out = is_opted_out == "on"

    db.commit()
    return RedirectResponse(url="/ui/preferences", status_code=303)

@router.get("/ui/templates")
def templates_page(request: Request, db: Session = Depends(get_db)):
    rows = db.query(NotificationTemplate).all()
    return templates.TemplateResponse(
        "templates.html",
        {
            "request": request,
            "templates_list": rows,
        },
    )


@router.post("/ui/templates")
def create_template_form(
    trigger_type: str = Form(...),
    channel_type: str = Form(...),
    title_template: str = Form(""),
    message_body_string: str = Form(...),
    is_active: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    row = NotificationTemplate(
        trigger_type=clean_text(trigger_type),
        channel_type=clean_text(channel_type),
        title_template=clean_text(title_template) or None,
        message_body_string=clean_text(message_body_string),
        is_active=is_active == "on",
)
    db.add(row)
    db.commit()
    return RedirectResponse(url="/ui/templates", status_code=303)


@router.get("/ui/templates/edit/{template_id}")
def edit_template_page(template_id: int, request: Request, db: Session = Depends(get_db)):
    template = (
        db.query(NotificationTemplate)
        .filter(NotificationTemplate.template_id == template_id)
        .first()
    )

    if template is None:
        return RedirectResponse(url="/ui/templates", status_code=303)

    return templates.TemplateResponse(
        "template_edit.html",
        {
            "request": request,
            "template": template,
        },
    )


@router.post("/ui/templates/edit/{template_id}")
def update_template_form(
    template_id: int,
    trigger_type: str = Form(...),
    channel_type: str = Form(...),
    title_template: str = Form(""),
    message_body_string: str = Form(...),
    is_active: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    template = (
        db.query(NotificationTemplate)
        .filter(NotificationTemplate.template_id == template_id)
        .first()
    )

    if template is None:
        return RedirectResponse(url="/ui/templates", status_code=303)

    template.trigger_type = clean_text(trigger_type)
    template.channel_type = clean_text(channel_type)
    template.title_template = clean_text(title_template) or None
    template.message_body_string = clean_text(message_body_string)
    template.is_active = is_active == "on"

    db.commit()
    return RedirectResponse(url="/ui/templates", status_code=303)

@router.get("/ui/tasks")
def tasks_page(request: Request, db: Session = Depends(get_db)):
    agents = db.query(Agent).all()
    tasks = db.query(LearningTask).all()
    return templates.TemplateResponse(
        "tasks.html",
        {
            "request": request,
            "agents": agents,
            "tasks": tasks,
        },
    )

@router.post("/ui/tasks/delete")
def delete_task_form(
    task_id: int = Form(...),
    db: Session = Depends(get_db),
):
    task = db.query(LearningTask).filter(LearningTask.task_id == task_id).first()
    if task:
        db.delete(task)
        db.commit()

    return RedirectResponse(url="/ui/tasks", status_code=303)

@router.post("/ui/tasks")
def create_task_form(
    agent_id: int = Form(...),
    task_type: str = Form(...),
    module_title: str = Form(...),
    due_at: str = Form(...),
    status: str = Form(...),
    db: Session = Depends(get_db),
):
    task = LearningTask(
        agent_id=agent_id,
        task_type=task_type,
        module_title=module_title,
        due_at=datetime.fromisoformat(due_at),
        status=status,
    )
    db.add(task)
    db.commit()
    return RedirectResponse(url="/ui/tasks", status_code=303)

@router.get("/ui/tasks/edit/{task_id}")
def edit_task_page(task_id: int, request: Request, db: Session = Depends(get_db)):
    task = db.query(LearningTask).filter(LearningTask.task_id == task_id).first()
    agents = db.query(Agent).all()

    if task is None:
        return RedirectResponse(url="/ui/tasks", status_code=303)

    return templates.TemplateResponse(
        "task_edit.html",
        {
            "request": request,
            "task": task,
            "agents": agents,
        },
    )


@router.post("/ui/tasks/edit/{task_id}")
def update_task_form(
    task_id: int,
    agent_id: int = Form(...),
    task_type: str = Form(...),
    module_title: str = Form(...),
    due_at: str = Form(...),
    status: str = Form(...),
    notification_sent: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    task = db.query(LearningTask).filter(LearningTask.task_id == task_id).first()
    if task is None:
        return RedirectResponse(url="/ui/tasks", status_code=303)

    task.agent_id = agent_id
    task.task_type = task_type
    task.module_title = module_title
    task.due_at = datetime.fromisoformat(due_at)
    task.status = status
    task.notification_sent = notification_sent == "on"

    db.commit()
    return RedirectResponse(url="/ui/tasks", status_code=303)

@router.get("/ui/logs")
def logs_page(request: Request, db: Session = Depends(get_db)):
    logs = db.query(DispatchQueueLog).order_by(DispatchQueueLog.dispatch_id.desc()).all()
    return templates.TemplateResponse(
        "logs.html",
        {
            "request": request,
            "logs": logs,
        },
    )

@router.post("/ui/logs/clear")
def clear_logs_form(db: Session = Depends(get_db)):
    db.query(DispatchQueueLog).delete()
    db.commit()
    return RedirectResponse(url="/ui/logs", status_code=303)

@router.post("/ui/logs/open")
def simulate_open_form(
    tracking_token: str = Form(...),
    db: Session = Depends(get_db),
):
    log = db.query(DispatchQueueLog).filter(
        DispatchQueueLog.tracking_token == tracking_token
    ).first()

    if log:
        log.status = "opened"
        log.opened_timestamp = datetime.now()
        db.commit()

    return RedirectResponse(url="/ui/logs", status_code=303)

@router.get("/ui/agents")
def agents_page(request: Request, db: Session = Depends(get_db)):
    agents = db.query(Agent).order_by(Agent.agent_id.desc()).all()
    return templates.TemplateResponse(
        "agents.html",
        {
            "request": request,
            "agents": agents,
        },
    )



@router.post("/ui/agents")
def create_agent_form(
    agent_name: str = Form(...),
    email: str = Form(""),
    line_user_id: str = Form(""),
    push_device_token: str = Form(""),
    timezone: str = Form("Asia/Taipei"),
    peak_learning_time: str = Form(...),
    db: Session = Depends(get_db),
):
    agent = Agent(
        agent_name=agent_name,
        email=email or None,
        line_user_id=line_user_id or None,
        push_device_token=push_device_token or None,
        timezone=timezone,
        peak_learning_time=time.fromisoformat(peak_learning_time),
    )
    db.add(agent)
    db.commit()

    return RedirectResponse(url="/ui/agents", status_code=303)

@router.get("/ui/agents/edit/{agent_id}")
def edit_agent_page(agent_id: int, request: Request, db: Session = Depends(get_db)):
    agent = db.query(Agent).filter(Agent.agent_id == agent_id).first()
    if agent is None:
        return RedirectResponse(url="/ui/agents", status_code=303)

    return templates.TemplateResponse(
        "agent_edit.html",
        {
            "request": request,
            "agent": agent,
        },
    )


@router.post("/ui/agents/edit/{agent_id}")
def update_agent_form(
    agent_id: int,
    agent_name: str = Form(...),
    email: str = Form(""),
    line_user_id: str = Form(""),
    push_device_token: str = Form(""),
    timezone: str = Form("Asia/Taipei"),
    peak_learning_time: str = Form(...),
    db: Session = Depends(get_db),
):
    agent = db.query(Agent).filter(Agent.agent_id == agent_id).first()
    if agent is None:
        return RedirectResponse(url="/ui/agents", status_code=303)

    agent.agent_name = agent_name
    agent.email = email or None
    agent.line_user_id = line_user_id or None
    agent.push_device_token = push_device_token or None
    agent.timezone = timezone
    agent.peak_learning_time = time.fromisoformat(peak_learning_time)

    db.commit()
    return RedirectResponse(url="/ui/agents", status_code=303)