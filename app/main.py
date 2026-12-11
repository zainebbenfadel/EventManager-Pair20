import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

from .database import Base, engine
from .routers import events, participants, registrations

logger = logging.getLogger("uvicorn.error")

app = FastAPI(
    title="Event Manager API",
    description="A teaching project for Git, Docker and CI/CD",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

# --- Prometheus metrics ---
instrumentator = Instrumentator(
    should_group_status_codes=False,
    should_ignore_untemplated=True,
    should_respect_env_var=True,
)
instrumentator.instrument(app).expose(app, endpoint="/metrics")

# --- Fault injection for the Lab 9 incident drill ---
# Must be declared BEFORE include_router so it wins over /events/{id}
@app.get("/events/simulate-error")
def simulate_error():
    logger.error("ERROR simulated failure for Lab 9 incident drill")
    raise HTTPException(status_code=500, detail="Simulated failure")

app.include_router(events.router)
app.include_router(participants.router)
app.include_router(registrations.router)


@app.get("/")
def root():
    return {"message": "Welcome to Event Manager API"}