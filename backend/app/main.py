import logging
import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import OperationalError, ProgrammingError
from sqlalchemy.orm import Session

from . import config
from .db import Base, engine, get_db
from .models import Task

logging.basicConfig(level=config.LOG_LEVEL, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("app")


def init_db(attempts: int = 15, delay: float = 2.0) -> None:
    """Створює схему БД, повторюючи спроби, поки база не стане доступною."""
    # База може стартувати пізніше за бекенд (Kubernetes не гарантує порядок),
    # тому пробуємо кілька разів, перш ніж здатися
    for attempt in range(1, attempts + 1):
        try:
            Base.metadata.create_all(bind=engine)
            return
        except (OperationalError, ProgrammingError) as e:
            log.warning("База недоступна (спроба %d/%d): %s", attempt, attempts, e.__class__.__name__)
            time.sleep(delay)
    raise RuntimeError("Не вдалося підключитися до бази даних")


@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("Старт: версія=%s, середовище=%s, под=%s", config.APP_VERSION, config.APP_ENV, config.HOSTNAME)
    init_db()
    yield


app = FastAPI(title="Task List API", lifespan=lifespan)


@app.exception_handler(OperationalError)
async def db_unavailable(request: Request, exc: OperationalError):
    """Відмова БД повертається як 503 у форматі Error з контракту (CAPA-2, INC-001)."""
    log.error("БД недоступна: %s %s", request.method, request.url.path)
    return JSONResponse(status_code=503, content={"detail": "Database unavailable"})


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class TaskUpdate(BaseModel):
    done: bool


class TaskOut(BaseModel):
    id: int
    title: str
    done: bool

    model_config = {"from_attributes": True}


@app.get("/api/health")
def health(db: Session = Depends(get_db)):
    """Перевірка доступності API разом із БД: 503, якщо БД недоступна (CAPA-1, INC-001)."""
    db.execute(text("SELECT 1"))
    return {"status": "ok"}


@app.get("/api/info")
def info():
    """Версія, середовище, рівень логування та ім'я хоста."""
    return {
        "version": config.APP_VERSION,
        "env": config.APP_ENV,
        "log_level": config.LOG_LEVEL,
        "pod": config.HOSTNAME,
    }


@app.get("/api/tasks", response_model=list[TaskOut])
def list_tasks(db: Session = Depends(get_db)):
    """Повертає всі задачі, впорядковані за id."""
    return db.query(Task).order_by(Task.id).all()


@app.post("/api/tasks", response_model=TaskOut, status_code=201)
def create_task(data: TaskCreate, db: Session = Depends(get_db)):
    """Створює задачу зі статусом done=False."""
    task = Task(title=data.title, done=False)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@app.patch("/api/tasks/{task_id}", response_model=TaskOut)
def update_task(task_id: int, data: TaskUpdate, db: Session = Depends(get_db)):
    """Змінює статус задачі; 404, якщо задачі немає."""
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    task.done = data.done
    db.commit()
    db.refresh(task)
    return task


@app.delete("/api/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    """Видаляє задачу; 404, якщо задачі немає."""
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()


@app.get("/api/tasks/stats")
def tasks_stats(db: Session = Depends(get_db)):
    """Кількість усіх, виконаних і відкритих задач."""
    total = db.query(Task).count()
    done = db.query(Task).filter(Task.done.is_(True)).count()
    return {"total": total, "done": done, "open": total - done}
