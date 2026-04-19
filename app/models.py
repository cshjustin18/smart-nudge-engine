import uuid

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Boolean,
    ForeignKey,
    Time,
)
from sqlalchemy.sql import func

from .db import Base


class Agent(Base):
    __tablename__ = "agents"

    agent_id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    agent_name = Column(String(100), nullable=False)
    email = Column(String(255), nullable=True)
    line_user_id = Column(String(100), nullable=True)
    push_device_token = Column(Text, nullable=True)
    timezone = Column(String(50), nullable=False, default="Asia/Taipei")
    peak_learning_time = Column(Time, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class AgentPreference(Base):
    __tablename__ = "agent_preferences"

    agent_id = Column(Integer, ForeignKey("agents.agent_id"), primary_key=True)
    preferred_channel = Column(String(20), nullable=False)  # PUSH / LINE / EMAIL
    dnd_start_time = Column(Time, nullable=True)
    dnd_end_time = Column(Time, nullable=True)
    is_opted_out = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class NotificationTemplate(Base):
    __tablename__ = "notification_templates"

    template_id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    trigger_type = Column(String(50), nullable=False)  # bio_rhythm_peak / streak_warning / spaced_repetition_due
    channel_type = Column(String(20), nullable=False)  # PUSH / LINE / EMAIL
    title_template = Column(String(255), nullable=True)
    message_body_string = Column(Text, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class LearningTask(Base):
    __tablename__ = "learning_tasks"

    task_id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    agent_id = Column(Integer, ForeignKey("agents.agent_id"), nullable=False)
    task_type = Column(String(30), nullable=False)  # mandatory_module / recall_quiz
    module_title = Column(String(255), nullable=False)
    due_at = Column(DateTime, nullable=False)
    status = Column(String(20), nullable=False, default="pending")  # pending / completed / cancelled
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    notification_sent = Column(Boolean, nullable=False, default=False)

class DispatchQueueLog(Base):
    __tablename__ = "dispatch_queue_logs"

    dispatch_id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    agent_id = Column(Integer, ForeignKey("agents.agent_id"), nullable=False)
    task_id = Column(Integer, ForeignKey("learning_tasks.task_id"), nullable=True)
    template_id = Column(Integer, ForeignKey("notification_templates.template_id"), nullable=False)
    channel_type = Column(String(20), nullable=False)
    scheduled_dispatch_time = Column(DateTime, nullable=False)
    status = Column(String(20), nullable=False, default="queued")  # queued / sent / failed / opened
    tracking_token = Column(String(36), nullable=False, unique=True, default=lambda: str(uuid.uuid4()))
    idempotency_key = Column(String(200), nullable=False, unique=True)
    payload_json = Column(Text, nullable=True)  # JSON string
    provider_message_id = Column(String(255), nullable=True)
    retry_count = Column(Integer, nullable=False, default=0)
    last_error = Column(Text, nullable=True)
    sent_timestamp = Column(DateTime, nullable=True)
    opened_timestamp = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())