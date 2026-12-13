"""The assistant: a student's requests, in their own words, while reading a material or studying a topic, and their
conversation with it there."""

import asyncio
import json
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import StreamingResponse
from loguru import logger
from pydantic import BaseModel

from qubit_notes.api.deps import Student, assistant
from qubit_notes.domain.assistant import Assistant, Conversation, Rating, Turn
from qubit_notes.domain.errors import StudyAssistantError
from qubit_notes.domain.sources import Scope
from qubit_notes.platform.port import PlatformError

router = APIRouter(prefix="/assistant", tags=["assistant"])
AssistantDep = Annotated[Assistant, Depends(assistant)]


class Request(Scope):
    """what the student asks, and where they are: a section of a material (or the material), or a topic"""

    question: str


@router.post("/requests", response_model=Turn)
async def ask(request: Request, student: Student, service: AssistantDep) -> Turn:
    where = Scope(**request.model_dump(exclude={"question"}))
    return await run_in_threadpool(service.ask, student, where, request.question)


@router.post("/requests/stream")
async def ask_streamed(request: Request, student: Student, service: AssistantDep) -> StreamingResponse:
    """the reply as server-sent events, as it is made (features/ask.feature): what the assistant is doing, an
    answer's text as it is written, then the turn, as POST /requests returns it; or what went wrong. A request
    refused before the assistant starts on it is refused as POST /requests refuses it, with its status."""
    where = Scope(**request.model_dump(exclude={"question"}))
    loop = asyncio.get_running_loop()
    events: asyncio.Queue[dict] = asyncio.Queue()

    def progress(event: dict) -> None:
        loop.call_soon_threadsafe(events.put_nowait, event)

    # in a thread of its own, the context with it, e.g. the model the student chose
    replying = asyncio.ensure_future(run_in_threadpool(service.ask, student, where, request.question, progress))
    first = await _next(events, replying)
    if first is None:
        # refused, or done, before it said anything: as POST /requests
        first = {"type": "turn", "turn": replying.result().model_dump(mode="json")}

    async def stream() -> AsyncIterator[str]:
        event: dict | None = first
        while event is not None:
            yield f"data: {json.dumps(event)}\n\n"
            if event["type"] in ("turn", "error"):
                return
            event = await _next(events, replying)
            if event is None:
                event = _ended(replying)

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        # each event as it comes: not kept by a proxy to send with the next
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


async def _next(events: asyncio.Queue[dict], replying: asyncio.Future) -> dict | None:
    """the next event, or None once the reply is done and every event before it has been taken"""
    while events.empty():
        if replying.done():
            # it may have put its last events just before it finished
            await asyncio.sleep(0)
            if events.empty():
                return None
            break
        waiting = asyncio.ensure_future(events.get())
        await asyncio.wait({waiting, replying}, return_when=asyncio.FIRST_COMPLETED)
        if waiting.done():
            return waiting.result()
        waiting.cancel()
    return events.get_nowait()


def _ended(replying: asyncio.Future) -> dict:
    """the last event: the turn, or what went wrong, said as it would be with POST /requests"""
    error = replying.exception()
    if error is None:
        return {"type": "turn", "turn": replying.result().model_dump(mode="json")}
    if isinstance(error, StudyAssistantError):
        return {"type": "error", "detail": str(error)}
    if isinstance(error, PlatformError):
        logger.error(f"the platform failed: {error}")
        return {"type": "error", "detail": f"The platform failed: {error}"}
    logger.opt(exception=error).error("the assistant failed")
    return {"type": "error", "detail": "Something went wrong; try again."}


@router.get("/conversation", response_model=Conversation)
async def conversation(where: Annotated[Scope, Query()], student: Student, service: AssistantDep) -> Conversation:
    """the student's conversation on the material or the topic"""
    return await run_in_threadpool(service.conversation, student, where)


@router.delete("/conversation", response_model=Conversation)
async def start_again(where: Annotated[Scope, Query()], student: Student, service: AssistantDep) -> Conversation:
    """forgets the conversation, so the next request starts a new one"""
    return await run_in_threadpool(service.start_again, student, where)


class Rated(BaseModel):
    # None takes the rating back
    rating: Rating | None


@router.put("/turns/{turn_id}/rating", response_model=Turn)
async def rate(turn_id: str, rated: Rated, student: Student, service: AssistantDep) -> Turn:
    """the student's thumbs up or down of a reply of the assistant to them"""
    return await run_in_threadpool(service.rate, student, turn_id, rated.rating)
