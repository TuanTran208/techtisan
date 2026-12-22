"""Pydantic request/response models — the stable API contract for the DCC clients.

Field names here are a public contract consumed by the Web/Maya/Unreal clients.
Keep them backward-compatible: add fields, don't rename or remove. The response
models intentionally leave room for a future ``action``/``tool_call`` result type
(phase 2) without breaking ``/ask``.
"""
from typing import List, Optional

from pydantic import BaseModel, Field


class Citation(BaseModel):
    """A single source reference backing an answer."""

    source_file: str = Field(..., description="File name of the cited document.")
    snippet: str = Field(
        "", description="Real retrieved text from the source used as evidence."
    )


class AnswerResponse(BaseModel):
    """Common answer shape shared by /ask, /summarize and /checklist."""

    answer: str
    citations: List[Citation] = Field(default_factory=list)
    # Phase-2 room: an optional action/tool-call result can be added here later.


class ChatTurn(BaseModel):
    """A single prior conversation turn, supplied by the client for context."""

    role: str = Field(..., description="'user' or 'assistant'.")
    content: str = Field(..., description="The text of that turn.")


class AskRequest(BaseModel):
    query: str = Field(..., description="The artist's question.")
    history: List[ChatTurn] = Field(
        default_factory=list,
        description=(
            "Prior conversation turns for context (optional). Omit for one-shot "
            "behavior — Maya/Unreal callers leave this empty."
        ),
    )


class SummarizeRequest(BaseModel):
    doc: str = Field(
        "all",
        description="Document file name to summarize, or 'all' for every guide.",
    )


class ChecklistRequest(BaseModel):
    task: str = Field(
        ...,
        description="What the artist is about to do, e.g. 'publish a scene'.",
    )


class HealthResponse(BaseModel):
    status: str = "ok"