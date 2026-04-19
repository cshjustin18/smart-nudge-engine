import json
import uuid
from datetime import datetime

from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session

from .db import SessionLocal
from .models import (
    Agent,
    AgentPreference,
    LearningTask,
    NotificationTemplate,
    DispatchQueueLog,
)
from .services.eligibility import is_within_peak_window, is_in_dnd
from .services.template_renderer import render_template
from .services.dispatcher import send_push, send_line, send_email


def enqueue_eligible_notifications1():
    db: Session = SessionLocal()
    try:
        now = datetime.now()

        tasks = (
            db.query(LearningTask)
            .filter(
                LearningTask.status == "pending",
                LearningTask.due_at <= now,
            )
            .all()
        )

        for task in tasks:
            agent = db.query(Agent).filter(Agent.agent_id == task.agent_id).first()
            pref = db.query(AgentPreference).filter(AgentPreference.agent_id == task.agent_id).first()

            if not agent or not pref:
                continue

            if pref.is_opted_out:
                continue

            if is_in_dnd(now.time(), pref.dnd_start_time, pref.dnd_end_time):
                continue

            if not is_within_peak_window(now, agent.peak_learning_time, minutes=15):
                continue

            trigger_type = "spaced_repetition_due" if task.task_type == "recall_quiz" else "bio_rhythm_peak"

            template = (
                db.query(NotificationTemplate)
                .filter(
                    NotificationTemplate.trigger_type == trigger_type,
                    NotificationTemplate.channel_type == pref.preferred_channel,
                    NotificationTemplate.is_active.is_(True),
                )
                .first()
            )

            if not template:
                continue

            idempotency_key = f"{task.agent_id}:{task.task_id}:{now.strftime('%Y%m%d%H%M')}"

            existing = (
                db.query(DispatchQueueLog)
                .filter(DispatchQueueLog.idempotency_key == idempotency_key)
                .first()
            )
            if existing:
                continue

            payload = {
                "agent_name": agent.agent_name,
                "module_title": task.module_title,
            }

            dispatch = DispatchQueueLog(
                agent_id=task.agent_id,
                task_id=task.task_id,
                template_id=template.template_id,
                channel_type=pref.preferred_channel,
                scheduled_dispatch_time=now,
                status="queued",
                tracking_token=str(uuid.uuid4()),
                idempotency_key=idempotency_key,
                payload_json=json.dumps(payload, ensure_ascii=False),
            )
            db.add(dispatch)

        db.commit()

    except Exception as e:
        db.rollback()
        print(f"[enqueue_eligible_notifications] error: {e}")

    finally:
        db.close()
def enqueue_eligible_notifications():
    print("[enqueue] job triggered")
    db: Session = SessionLocal()
    try:
        now = datetime.now()
        #print(f"[enqueue] now = {now}")

        tasks = (
            db.query(LearningTask)
            .filter(
                LearningTask.status == "pending",
                LearningTask.due_at <= now,
                LearningTask.notification_sent.is_(False),
            )
            .all()
        )
        #print(f"[enqueue] eligible tasks by due/status = {len(tasks)}")

        for task in tasks:
            #print(f"[enqueue] checking task_id={task.task_id}, agent_id={task.agent_id}")

            agent = db.query(Agent).filter(Agent.agent_id == task.agent_id).first()
            pref = db.query(AgentPreference).filter(AgentPreference.agent_id == task.agent_id).first()

            #print(f"[enqueue] agent exists = {agent is not None}")
            #print(f"[enqueue] pref exists = {pref is not None}")

            if not agent or not pref:
                #print("[enqueue] skipped: missing agent or pref")
                continue

            if pref.is_opted_out:
                #print("[enqueue] skipped: opted out")
                continue

            in_dnd = is_in_dnd(now.time(), pref.dnd_start_time, pref.dnd_end_time)
            #print(f"[enqueue] in_dnd = {in_dnd}")
            if in_dnd:
                #print("[enqueue] skipped: in dnd")
                continue

            in_peak = is_within_peak_window(now, agent.peak_learning_time, minutes=15)
            #print(f"[enqueue] peak_learning_time = {agent.peak_learning_time}")
            #print(f"[enqueue] in_peak = {in_peak}")
            if not in_peak:
                #print("[enqueue] skipped: not in peak window")
                continue

            trigger_type = "spaced_repetition_due" if task.task_type == "recall_quiz" else "bio_rhythm_peak"
            #print(f"[enqueue] trigger_type = {trigger_type}")
            #print(f"[enqueue] preferred_channel = {pref.preferred_channel}")

            template = (
                db.query(NotificationTemplate)
                .filter(
                    NotificationTemplate.trigger_type == trigger_type,
                    NotificationTemplate.channel_type == pref.preferred_channel,
                    NotificationTemplate.is_active.is_(True),
                )
                .first()
            )

            #print(f"[enqueue] template found = {template is not None}")
            if not template:
                #print("[enqueue] skipped: no template matched")
                continue

            idempotency_key = f"{task.agent_id}:{task.task_id}:{now.strftime('%Y%m%d%H%M')}"
            existing = (
                db.query(DispatchQueueLog)
                .filter(DispatchQueueLog.idempotency_key == idempotency_key)
                .first()
            )
            #print(f"[enqueue] duplicate exists = {existing is not None}")
            if existing:
                #print("[enqueue] skipped: duplicate")
                continue

            payload = {
                "agent_name": agent.agent_name,
                "module_title": task.module_title,
            }

            dispatch = DispatchQueueLog(
                agent_id=task.agent_id,
                task_id=task.task_id,
                template_id=template.template_id,
                channel_type=pref.preferred_channel,
                scheduled_dispatch_time=now,
                status="queued",
                tracking_token=str(uuid.uuid4()),
                idempotency_key=idempotency_key,
                payload_json=json.dumps(payload, ensure_ascii=False),
            )
            db.add(dispatch)
            task.notification_sent = True
            print("[enqueue] queued successfully")

        db.commit()
        #print("[enqueue] commit done")

    except Exception as e:
        db.rollback()
        print(f"[enqueue] error: {e}")

    finally:
        db.close()

def dispatch_queued_notifications():
    print("[dispatch] job triggered")
    db: Session = SessionLocal()
    try:
        queued_items = (
            db.query(DispatchQueueLog)
            .filter(DispatchQueueLog.status == "queued")
            .all()
        )

        for item in queued_items:
            agent = db.query(Agent).filter(Agent.agent_id == item.agent_id).first()
            template = db.query(NotificationTemplate).filter(
                NotificationTemplate.template_id == item.template_id
            ).first()

            if not agent or not template:
                item.status = "failed"
                item.last_error = "Missing agent or template"
                continue

            variables = json.loads(item.payload_json) if item.payload_json else {}
            title = render_template(template.title_template or "Learning Reminder", variables)
            body = render_template(template.message_body_string, variables)
            print("template_id =", template.template_id)
            print("raw title repr =", repr(template.title_template))
            print("raw body repr =", repr(template.message_body_string))
            print("rendered title repr =", repr(title))
            print("rendered body repr =", repr(body))
            try:
                provider_message_id = None

                if item.channel_type == "PUSH":
                    provider_message_id = send_push(agent.push_device_token, title, body)
                elif item.channel_type == "LINE":
                    provider_message_id = send_line(agent.line_user_id, body)
                elif item.channel_type == "EMAIL":
                    provider_message_id = send_email(agent.email, title, body)
                else:
                    raise ValueError(f"Unsupported channel: {item.channel_type}")

                item.status = "sent"
                item.provider_message_id = provider_message_id
                item.sent_timestamp = datetime.now()
                item.last_error = None

            except Exception as e:
                item.status = "failed"
                item.retry_count += 1
                item.last_error = str(e)

        db.commit()

    except Exception as e:
        db.rollback()
        print(f"[dispatch_queued_notifications] error: {e}")

    finally:
        db.close()


def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(enqueue_eligible_notifications, "interval", minutes=5, id="enqueue_job")
    scheduler.add_job(dispatch_queued_notifications, "interval", minutes=1, id="dispatch_job")
    scheduler.start()
    return scheduler


