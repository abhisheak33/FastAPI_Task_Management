"""Reusable data-access functions, kept separate from the HTTP layer."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas


# --------------------------------------------------------------------------- users
def get_user_by_username(db: Session, username: str) -> models.User | None:
    return db.scalar(select(models.User).where(models.User.username == username))


def get_user_by_email(db: Session, email: str) -> models.User | None:
    return db.scalar(select(models.User).where(models.User.email == email))


def create_user(db: Session, payload: schemas.UserCreate, hashed_password: str) -> models.User:
    user = models.User(
        username=payload.username, email=payload.email, hashed_password=hashed_password
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


# --------------------------------------------------------------------------- tasks
def list_tasks(
    db: Session, owner_id: int, status: str | None = None, limit: int = 100, offset: int = 0
) -> list[models.Task]:
    stmt = select(models.Task).where(models.Task.owner_id == owner_id)
    if status:
        stmt = stmt.where(models.Task.status == status)
    stmt = stmt.order_by(models.Task.id).limit(limit).offset(offset)
    return list(db.scalars(stmt))


def get_task(db: Session, task_id: int, owner_id: int) -> models.Task | None:
    return db.scalar(
        select(models.Task).where(
            models.Task.id == task_id, models.Task.owner_id == owner_id
        )
    )


def create_task(db: Session, payload: schemas.TaskCreate, owner_id: int) -> models.Task:
    task = models.Task(**payload.model_dump(), owner_id=owner_id)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def update_task(
    db: Session, task: models.Task, payload: schemas.TaskUpdate
) -> models.Task:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    if payload.completed is True:
        task.status = "done"
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: models.Task) -> None:
    db.delete(task)
    db.commit()
