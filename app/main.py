import logging
import time
import uuid

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.bookings.router import router as bookings_router
from app.db import get_session
from app.errors import DomainError
from app.logs import setup_logging
from app.rooms.router import router as rooms_router
from app.schedule.router import router as schedule_router

setup_logging()
log = logging.getLogger("app")

app = FastAPI(title="Room booking")
app.include_router(rooms_router)
app.include_router(schedule_router)
app.include_router(bookings_router)


@app.middleware("http")
async def log_request(request: Request, call_next):
    request_id = uuid.uuid4().hex
    started = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["X-Request-ID"] = request_id
        return response
    finally:
        data = {
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status": status,
            "duration_ms": round((time.perf_counter() - started) * 1000, 1),
        }
        log.info("request", extra={"data": data})


@app.exception_handler(DomainError)
def handle_domain_error(request: Request, exc: DomainError):
    return JSONResponse(status_code=exc.status_code, content={"detail": str(exc)})


@app.get("/health")
def health(session: Session = Depends(get_session)):
    try:
        session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        log.exception("health_check_failed")
        return JSONResponse(status_code=503, content={"status": "database unavailable"})
    return {"status": "ok"}
