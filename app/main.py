from fastapi import FastAPI

from app.db.base import Base
from app.db.session import engine, SessionLocal
from app.routers.auth import router as auth_router
from app.routers.conflictdata import router as conflict_router
from app.routers.tasks import router as tasks_router
from app.services.seed import seed_admin, seed_conflict_data


app = FastAPI(title='Conflict Monitoring API', version='1.0.0')

app.include_router(auth_router)
app.include_router(conflict_router)
app.include_router(tasks_router)


@app.on_event('startup')
def on_startup():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_admin(db)
        seed_conflict_data(db)
    finally:
        db.close()
