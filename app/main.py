from fastapi import FastAPI

from .db import Base, engine
from .scheduler import start_scheduler
from .routers import preferences, templates, tracking, agents, learning_tasks, dispatch_logs

from fastapi.staticfiles import StaticFiles
from .web import pages
app = FastAPI(title="Smart Nudge Notification Engine - SQLite")

Base.metadata.create_all(bind=engine)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(pages.router)
app.include_router(agents.router)
app.include_router(preferences.router)
app.include_router(templates.router)
app.include_router(learning_tasks.router)
app.include_router(tracking.router)
app.include_router(dispatch_logs.router)

scheduler = None


@app.on_event("startup")
def on_startup():
    global scheduler
    scheduler = start_scheduler()


@app.get("/health")
def health():
    return {"status": "ok"}