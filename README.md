# Smart Nudge Notification Engine

This project is a web-based prototype of a **Smart Nudge Notification Engine** built with **FastAPI**, **Jinja2**, and **SQLite**.

Its purpose is to send personalized learning reminders to agents based on:
- pending learning tasks
- peak learning hour
- do-not-disturb (DND) rules
- preferred notification channel

## Main Features

- **Agent Management**
- **Preference Center**
- **Template Builder**
- **Learning Task Management**
- **Dispatch Logs**
- **Engagement Tracking**

## Tech Stack

- Python
- FastAPI
- Jinja2
- SQLite
- SQLAlchemy
- APScheduler

## Project Structure

- `app/` → main application code
- `schema.sql` → database schema
- `README.md` → project overview

## Main UI Pages

- `/ui/agents`
- `/ui/preferences`
- `/ui/templates`
- `/ui/tasks`
- `/ui/logs`

## Core Logic

The scheduler checks whether:
1. the learning task is still pending
2. the task is due
3. the task has not been notified yet
4. the current time is within 15 minutes before peak learning time
5. the agent is not inside a DND window
6. a matching active template exists

If all conditions are met, the system queues and dispatches a notification.

## Tracking

Each dispatch record includes a tracking token.  
When the notification is opened, the system updates the record from `sent` to `opened`.

## Database

The main tables are:

- `agents`
- `agent_preferences`
- `notification_templates`
- `learning_tasks`
- `dispatch_queue_logs`

See `schema.sql` for details.

## How to Run

```bash
uvicorn app.main:app --reload