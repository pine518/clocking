from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.api.api_v1 import router as api_router
from app.core.config import SECRET_KEY
from app.db.database import SessionLocal, init_db
from app.services.auth_service import ensure_default_admin
from app.views import attendance, auth, dashboard, employee


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    with SessionLocal() as db:
        ensure_default_admin(db)
    yield


app = FastAPI(title="员工考勤管理系统 MVP", version="0.1.0", lifespan=lifespan)
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(employee.router)
app.include_router(attendance.router)
app.include_router(api_router)
