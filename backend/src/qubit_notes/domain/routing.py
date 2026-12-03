"""Routing what a student types to an assistant to the task it is (features/assistant_routing.feature).

An assistant's tasks are its own, set here in code, not left to the AI: the router, a call to the fast model of the
AI's provider, only names which of them a request is, or "other" when it is none of them, so no wording of a request
makes an assistant do what isn't one of its tasks. It can also name a request the app does elsewhere, e.g. with a
button, which the assistant doesn't do either, so the student can be told where. A task named that is none of these
is taken as "other".

The router also makes a follow-up stand alone, e.g. "And why?" whole from the conversation, so the material is
searched for what the student means. A reply the router gives that can't be used is taken as the assistant's
default task, of the request as it is.
"""

import json
from collections.abc import Callable
from typing import Literal

from loguru import logger
from pydantic import BaseModel, ValidationError

from qubit_notes import prompts
from qubit_notes.domain.usage import AIUsage
from qubit_notes.platform.port import Message, chosen_ai
from qubit_notes.settings import ROUTING_MODELS

# what the router names a request that is none of the assistant's tasks
OTHER = "other"


class Route(BaseModel):
    """what the router makes of a request"""

    task: str
    # what a summary, a quiz or flashcards are of, given what the student is reading
    of: Literal["section", "document", "topic"] = "section"
    # whether they ask for a new one rather than the one they had
    new: bool = False
    # how many questions or cards they ask for, 0 if they don't say
    count: int = 0
    # the request as it would stand alone, to search the material for
    query: str = ""
    # a reply to small talk, the only task the router answers itself
    reply: str = ""
    # the prompt it was routed with, e.g. assistant-router@1
    prompt: str | None = None


def _schema(tasks: dict[str, str], elsewhere: dict[str, str] | None = None) -> dict:
    schema = Route.model_json_schema()
    del schema["properties"]["prompt"]
    schema["properties"]["task"]["enum"] = [*tasks, *(elsewhere or {}), OTHER]
    return schema


def _listed(tasks: dict[str, str]) -> str:
    return "\n".join(f"- {name}: {what}" for name, what in tasks.items())


class Router:
    """Routes requests with the fast model of the AI's provider: the one the student chose, else the app's
    (``current``, its provider and model)."""

    def __init__(self, ai: AIUsage, current: Callable[[], tuple[str, str]]):
        self._ai = ai
        self._current = current

    def route(
        self,
        student: str,
        purpose: str,
        tasks: dict[str, str],
        default: str,
        reading: str,
        history: list[Message],
        request: str,
        elsewhere: dict[str, str] | None = None,
    ) -> Route:
        """the task of ``tasks``, by name with what it does, the request is, or of ``elsewhere``, what the app does
        but not this assistant, or OTHER; ``default`` if the router's reply can't be used"""
        system = prompts.load("assistant-router")
        prompt = f"The student is {reading}.\n\nThe tasks:\n{_listed(tasks)}\n\n"
        if elsewhere:
            prompt += f"Done elsewhere in the app, not by this assistant:\n{_listed(elsewhere)}\n\n"
        prompt += f"The student says:\n{request}"
        token = chosen_ai.set(self._fast())
        try:
            reply = self._ai.complete(
                student,
                purpose,
                system,
                prompt,
                json_schema=_schema(tasks, elsewhere),
                history=history,
                usable=lambda text: Route.model_validate(json.loads(text)),
            )
            route = Route.model_validate(json.loads(reply))
        except (ValueError, ValidationError) as e:
            logger.warning(f"the router's reply is not valid, so the request is taken as {default!r}: {e}")
            route = Route(task=default)
        finally:
            chosen_ai.reset(token)
        if route.task not in tasks and route.task not in (elsewhere or {}):
            route.task = OTHER
        route.query = route.query.strip() or request
        route.prompt = system.ref
        return route

    def _fast(self) -> tuple[str, str]:
        provider, model = chosen_ai.get() or self._current()
        return provider, ROUTING_MODELS.get(provider, model)
