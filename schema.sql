PRAGMA foreign_keys = ON;

-- =========================================================
-- 1. Agents
-- =========================================================
CREATE TABLE IF NOT EXISTS agents (
    agent_id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_name TEXT NOT NULL,
    email TEXT,
    line_user_id TEXT,
    push_device_token TEXT,
    timezone TEXT NOT NULL DEFAULT 'Asia/Taipei',
    peak_learning_time TIME NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- =========================================================
-- 2. Agent Preferences
-- =========================================================
CREATE TABLE IF NOT EXISTS agent_preferences (
    agent_id INTEGER PRIMARY KEY,
    preferred_channel TEXT NOT NULL CHECK (preferred_channel IN ('EMAIL', 'LINE', 'PUSH')),
    dnd_start_time TIME,
    dnd_end_time TIME,
    is_opted_out BOOLEAN NOT NULL DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (agent_id) REFERENCES agents(agent_id) ON DELETE CASCADE
);

-- =========================================================
-- 3. Notification Templates
-- =========================================================
CREATE TABLE IF NOT EXISTS notification_templates (
    template_id INTEGER PRIMARY KEY AUTOINCREMENT,
    trigger_type TEXT NOT NULL CHECK (trigger_type IN ('bio_rhythm_peak', 'streak_warning', 'spaced_repetition_due')),
    channel_type TEXT NOT NULL CHECK (channel_type IN ('EMAIL', 'LINE', 'PUSH')),
    title_template TEXT,
    message_body_string TEXT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- =========================================================
-- 4. Learning Tasks
-- =========================================================
CREATE TABLE IF NOT EXISTS learning_tasks (
    task_id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_id INTEGER NOT NULL,
    task_type TEXT NOT NULL CHECK (task_type IN ('mandatory_module', 'recall_quiz')),
    module_title TEXT NOT NULL,
    due_at DATETIME NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('pending', 'completed', 'cancelled')) DEFAULT 'pending',
    notification_sent BOOLEAN NOT NULL DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (agent_id) REFERENCES agents(agent_id) ON DELETE CASCADE
);

-- =========================================================
-- 5. Dispatch Queue and Logs
-- =========================================================
CREATE TABLE IF NOT EXISTS dispatch_queue_logs (
    dispatch_id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_id INTEGER NOT NULL,
    task_id INTEGER,
    template_id INTEGER NOT NULL,
    channel_type TEXT NOT NULL CHECK (channel_type IN ('EMAIL', 'LINE', 'PUSH')),
    scheduled_dispatch_time DATETIME NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('queued', 'sent', 'failed', 'opened')) DEFAULT 'queued',
    tracking_token TEXT NOT NULL UNIQUE,
    idempotency_key TEXT NOT NULL UNIQUE,
    payload_json TEXT,
    provider_message_id TEXT,
    retry_count INTEGER NOT NULL DEFAULT 0,
    last_error TEXT,
    sent_timestamp DATETIME,
    opened_timestamp DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (agent_id) REFERENCES agents(agent_id) ON DELETE CASCADE,
    FOREIGN KEY (task_id) REFERENCES learning_tasks(task_id) ON DELETE SET NULL,
    FOREIGN KEY (template_id) REFERENCES notification_templates(template_id) ON DELETE CASCADE
);

-- =========================================================
-- Indexes
-- =========================================================
CREATE INDEX IF NOT EXISTS idx_learning_tasks_due_status
ON learning_tasks (due_at, status, notification_sent);

CREATE INDEX IF NOT EXISTS idx_dispatch_status_schedule
ON dispatch_queue_logs (status, scheduled_dispatch_time);

CREATE INDEX IF NOT EXISTS idx_dispatch_tracking_token
ON dispatch_queue_logs (tracking_token);

CREATE INDEX IF NOT EXISTS idx_dispatch_agent
ON dispatch_queue_logs (agent_id);

CREATE INDEX IF NOT EXISTS idx_templates_trigger_channel_active
ON notification_templates (trigger_type, channel_type, is_active);