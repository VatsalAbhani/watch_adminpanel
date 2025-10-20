from sqlalchemy.orm import Session
from app.models.watch_model import Watch
from app.schemas.watch_schema import WatchCreate, WatchUpdate

def get_watches(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Watch).offset(skip).limit(limit).all()

def get_watch_by_id(db: Session, watch_id: int):
    return db.query(Watch).filter(Watch.id == watch_id).first()

def create_watch(db: Session, watch: WatchCreate):
    db_watch = Watch(**watch.dict())
    db.add(db_watch)
    db.commit()
    db.refresh(db_watch)
    return db_watch

def update_watch(db: Session, watch_id: int, watch: WatchUpdate):
    db_watch = db.query(Watch).filter(Watch.id == watch_id).first()
    if db_watch:
        update_data = watch.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_watch, field, value)
        db.commit()
        db.refresh(db_watch)
    return db_watch

def delete_watch(db: Session, watch_id: int):
    db_watch = db.query(Watch).filter(Watch.id == watch_id).first()
    if db_watch:
        db.delete(db_watch)
        db.commit()
    return db_watch