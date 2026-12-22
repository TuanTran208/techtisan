"""Central FastAPI service for techtisan.

Holds the LlamaIndex-backed :class:`DocEngine` (built once at startup) and exposes
Q&A, summarization and checklist endpoints over HTTP. The Web/Maya/Unreal clients
are thin HTTP callers — all heavy work lives here.

Run with::

    uv run uvicorn src.api.server:app --host 0.0.0.0 --port 8000
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from ..core import get_engine
from .schemas import (
    AnswerResponse,
    AskRequest,
    ChecklistRequest,
    HealthResponse,
    SummarizeRequest,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Build/load the index once, at startup, so requests don't rebuild it.
    get_engine()
    yield


app = FastAPI(title="techtisan", version="0.1.0", lifespan=lifespan)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.post("/ask", response_model=AnswerResponse)
def ask(request: AskRequest) -> AnswerResponse:
    result = get_engine().ask(request.query, history=request.history)
    return AnswerResponse(**result)


@app.post("/summarize", response_model=AnswerResponse)
def summarize(request: SummarizeRequest) -> AnswerResponse:
    result = get_engine().summarize(request.doc)
    return AnswerResponse(**result)


@app.post("/checklist", response_model=AnswerResponse)
def checklist(request: ChecklistRequest) -> AnswerResponse:
    result = get_engine().checklist(request.task)
    return AnswerResponse(**result)
