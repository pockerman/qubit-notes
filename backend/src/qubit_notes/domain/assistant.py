"""The assistant a student asks, in their own words, while reading a material or studying a topic.

The assistant does none of its tasks itself: each request is routed to the task it is (domain/routing.py) and
handed to the agent for it (features/assistant_routing.feature). A question goes to the question agent, which is
given the conversation so far, the passages of the course's material that a search finds for the question as it
stands alone, and the question. A request for a summary, a quiz or flashcards gets the same saved one the student
would get by asking for it directly, without the material being searched; small talk gets the router's reply; and
anything else is declined.
"""

import json
import re
import uuid
from collections.abc import Callable
from datetime import datetime
from typing import Literal

from loguru import logger
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy import delete, insert, select
from sqlalchemy.engine import Engine

from qubit_notes import prompts, storage
from qubit_notes.domain.courses import Courses
from qubit_notes.domain.errors import InvalidRequest, NotFound
from qubit_notes.domain.flashcards import Deck, Flashcards
from qubit_notes.domain.papers import PAPER, PaperRecords
from qubit_notes.domain.quizzes import AIFailed, Quiz, Quizzes
from qubit_notes.domain.reading import Reading
from qubit_notes.domain.routing import Route, Router
from qubit_notes.domain.sources import Scope, Source
from qubit_notes.domain.summaries import Summaries, Summary
from qubit_notes.domain.tracing import RATING, RATING_SCORES, Passage, Trace
from qubit_notes.domain.usage import AIUsage
from qubit_notes.domain.written import now
from qubit_notes.platform.port import Chunk, Message, OnText, StudyPlatform

# the passages of the material the AI is given to answer from
PASSAGES = 6
# the most of a passage the AI is given
PASSAGE_CHARACTERS = 2_000
# the size of a quiz asked for without saying how many questions
QUIZ_QUESTIONS = 5
# and of a deck of flashcards
DECK_CARDS = 10


# the assistant's tasks, each with what it is for, as the router is told them
TASKS = {
    "question": (
        "a question about their material, or a request to explain, compare or give an example of something in it, "
        'e.g. "What is a shape function?", "How is a mesh generated?" or "Explain assembly"'
    ),
    "summary": 'a summary, asked for in so many words, e.g. "Summarise this section"',
    "quiz": 'to be quizzed or tested, e.g. "Quiz me on the whole document"',
    "flashcards": 'flashcards, or cards to learn from, e.g. "Make flashcards of this section"',
    "chat": (
        "small talk: a greeting, thanks, or a question about the assistant itself or about what was said in this "
        'conversation, e.g. "Hello", "Thanks!", "What is your name?" or "What did I ask before?"; never a question '
        "about anything else, such as the date, the news or general knowledge"
    ),
}
# reading a material, its flashcards are made with "Flashcards" among its actions, for the sections ticked there, not
# by the assistant (features/assistant_routing.feature)
READING_ELSEWHERE = {"flashcards": TASKS["flashcards"]}
# what the assistant says of a request done elsewhere
ELSEWHERE = {
    "flashcards": (
        "I can't make flashcards here: use the Flashcards button above the text, and tick the sections you want "
        "cards of."
    )
}


# the references of passages, e.g. (P1) or [P1, P3], which the answer mustn't show: its sources are shown below it
PASSAGE_REFERENCES = re.compile(r"\s*[(\[]P\d+(?:\s*[,;]\s*P\d+)*[)\]]")

# the start of a reference of passages not yet written whole, e.g. "(P1, P", or space that may come before one: held
# back from the answer as it is written until it is seen to be one, or not
UNFINISHED_REFERENCE = re.compile(r"\s*(?:[(\[](?:P\d*(?:\s*[,;]\s*(?:P\d*)?)*)?)?$")
# where the answer starts in the question agent's JSON
ANSWER_STARTS = re.compile(r'"answer"\s*:\s*"')

# what the student is told as the assistant replies (features/ask.feature): what it is doing,
# {"type": "status", "status": "thinking" | "searching" | "writing" | "summary" | "quiz" | "flashcards"}; an answer's
# text as it is written, a piece at a time, {"type": "text", "text": ...}; and {"type": "restart"} when the answer
# is written again, its text so far no longer the answer
Progress = Callable[[dict], None]

# what the assistant writes, by the task that writes it
WRITES = {"summary": "summaries", "quiz": "quizzes", "flashcards": "flashcards"}


def _declined(tasks: dict[str, str]) -> str:
    """what the assistant says of a request that is none of its tasks"""
    writes = [what for task, what in WRITES.items() if task in tasks]
    return f"I can't help with that here. I answer questions about your material, and write {_and(writes)} of it."


def _and(words: list[str]) -> str:
    return words[0] if len(words) == 1 else f"{', '.join(words[:-1])} and {words[-1]}"


def _answer_so_far(written: str) -> str | None:
    """the answer, as far as the question agent's JSON has been written; None before it starts"""
    start = ANSWER_STARTS.search(written)
    if start is None:
        return None
    i = end = start.end()
    # to the quote that ends it, or to what has been written, short of an escape not written whole
    while end < len(written) and written[end] != '"':
        if written[end] != "\\":
            end += 1
            continue
        whole = 6 if written[end + 1 : end + 2] == "u" else 2
        if end + whole > len(written):
            break
        end += whole
    try:
        answer = json.loads(f'"{written[i:end]}"')
    except ValueError:
        return None
    # the first half of a character written as two escapes, the second to come
    return answer[:-1] if answer and "\ud800" <= answer[-1] <= "\udbff" else answer


class _Streamed:
    """The question agent's answer, given on as it is written, without the references of passages, which the answer
    is shown without: each piece is what the answer has gained since the last."""

    def __init__(self, on_text: OnText):
        self._on_text = on_text
        self._written = ""
        self._shown = ""

    def __call__(self, piece: str) -> None:
        self._written += piece
        answer = _answer_so_far(self._written)
        if answer is None:
            return
        shown = UNFINISHED_REFERENCE.sub("", PASSAGE_REFERENCES.sub("", answer)).lstrip()
        if len(shown) > len(self._shown) and shown.startswith(self._shown):
            self._on_text(shown[len(self._shown) :])
            self._shown = shown


def _ignored(_: dict) -> None:
    pass


class Answered(BaseModel):
    """the question agent's answer"""

    answer: str
    covered: bool = True
    cited: list[str] = Field(default_factory=list)


# a student's thumbs up or down of a reply (features/rating_answers.feature)
Rating = Literal["up", "down"]


class Turn(BaseModel):
    """what the student asked and what the assistant replied"""

    id: str
    question: str
    kind: Literal["answer", "summary", "quiz", "flashcards", "chat", "declined"]
    # an answer's text; for a summary, a quiz or flashcards, what the assistant says of it; a reply to small talk;
    # or what the assistant says of a request it doesn't do
    answer: str
    # whether the material covers the question
    covered: bool = True
    # the sections an answer draws on
    sources: list[Source] = Field(default_factory=list)
    # None once deleted with their material
    summary: Summary | None = None
    quiz: Quiz | None = None
    deck: Deck | None = None
    created_at: datetime
    # the student's rating of the reply, if they rated it
    rating: Rating | None = None
    # the prompt it was answered with, or for anything but an answer routed with, and its version, e.g.
    # question-agent@1
    prompt: str | None = None


class Conversation(BaseModel):
    id: str | None
    turns: list[Turn]


def _about(where: Scope) -> Scope:
    """what a conversation is about: the material being read, or the topic"""
    if where.document_id:
        return Scope(course_id=where.course_id, document_id=where.document_id)
    return Scope(course_id=where.course_id, subject=where.subject, topic=where.topic)


def _source(chunk: Chunk) -> Source:
    metadata = chunk.metadata
    filename = metadata.get("filename", "")
    return Source(
        document_id=chunk.document_id,
        filename=filename,
        section=int(metadata.get("section") or 1),
        title=metadata.get("section_title") or filename,
    )


class Assistant:
    def __init__(
        self,
        engine: Engine,
        platform: StudyPlatform,
        courses: Courses,
        reading: Reading,
        summaries: Summaries,
        quizzes: Quizzes,
        flashcards: Flashcards,
        ai: AIUsage,
        router: Router,
        papers: PaperRecords | None = None,
    ):
        self._engine = engine
        self._ai = ai
        self._router = router
        # which courses are collections of papers: a paper being read is answered about from that paper alone
        self._papers = papers
        self._platform = platform
        self._courses = courses
        self._reading = reading
        self._summaries = summaries
        self._quizzes = quizzes
        self._flashcards = flashcards

    def ask(self, student: str, where: Scope, question: str, progress: Progress | None = None) -> Turn:
        """answers the student's request, made while reading ``where``: a section of a material, or a topic;
        ``progress`` is told what the assistant is doing, and given an answer as it is written"""
        progress = progress or _ignored
        question = question.strip()
        if not question:
            raise InvalidRequest("ask the assistant something")
        course = self._courses.get_by_id(student, where.course_id)
        reading = self._describe(student, where)
        conversation_id = self._conversation_id(student, where, create=True)
        progress({"type": "status", "status": "thinking"})
        # the request, and a summary, a quiz or flashcards written for it: one trace, of the conversation
        with self._ai.traced(student, "assistant", session_id=conversation_id) as trace:
            turn, trace_id = self._reply(student, where, course.id, conversation_id, reading, question, trace, progress)

        self._platform.add_to_conversation(
            conversation_id,
            [Message(role="user", content=question), Message(role="assistant", content=turn.answer)],
        )
        with self._engine.begin() as connection:
            connection.execute(
                insert(storage.conversation_turns).values(
                    id=turn.id,
                    conversation_id=conversation_id,
                    question=turn.question,
                    kind=turn.kind,
                    answer=turn.answer,
                    covered=turn.covered,
                    sources=[source.model_dump() for source in turn.sources],
                    summary_id=turn.summary.id if turn.summary else None,
                    quiz_id=turn.quiz.id if turn.quiz else None,
                    deck_id=turn.deck.id if turn.deck else None,
                    created_at=turn.created_at,
                    trace_id=trace_id,
                    prompt=turn.prompt,
                )
            )
        return turn

    def _reply(
        self,
        student: str,
        where: Scope,
        course_id: str,
        conversation_id: str,
        reading: str,
        question: str,
        trace: Trace,
        progress: Progress,
    ) -> tuple[Turn, str]:
        history = self._platform.conversation_context(conversation_id)
        tasks, elsewhere = self._tasks(student, where)
        route = self._router.route(student, "assistant", tasks, "question", reading, history, question, elsewhere)
        if route.task in WRITES and route.task not in elsewhere:
            progress({"type": "status", "status": route.task})

        turn = {"id": uuid.uuid4().hex, "question": question, "created_at": now(), "prompt": route.prompt}
        if route.task in elsewhere:
            turn |= {"kind": "declined", "answer": ELSEWHERE[route.task]}
        elif route.task == "question":
            turn |= self._answer(student, where, course_id, reading, history, question, route, trace, progress)
        elif route.task == "summary":
            summary = self._summaries.get(student, self._scope(student, where, route.of), route.new)
            turn |= {"kind": "summary", "answer": summary.content, "sources": summary.sources, "summary": summary}
        elif route.task == "quiz":
            count = route.count or QUIZ_QUESTIONS
            quiz = self._quizzes.get(student, self._scope(student, where, route.of), count, route.new)
            what = f"a quiz of {len(quiz.questions)} questions"
            turn |= {"kind": "quiz", "answer": f"Here is {what}.", "sources": quiz.sources, "quiz": quiz}
        elif route.task == "flashcards":
            count = route.count or DECK_CARDS
            deck = self._flashcards.get(student, self._scope(student, where, route.of), count, route.new)
            what = f"{len(deck.cards)} flashcards; they are due for review now"
            turn |= {"kind": "flashcards", "answer": f"Here are {what}.", "sources": deck.sources, "deck": deck}
        elif route.task == "chat":
            turn |= {"kind": "chat", "answer": route.reply.strip() or "Hello! Ask me anything about your material."}
        else:
            turn |= {"kind": "declined", "answer": _declined(tasks)}
        return Turn(**turn), trace.id

    def _tasks(self, student: str, where: Scope) -> tuple[dict[str, str], dict[str, str]]:
        """the assistant's tasks where the student is, and what is done elsewhere there: reading a material, its
        flashcards are made with its own button"""
        if where.document_id and self._reading.open(student, where.course_id, where.document_id).kind == "text":
            return {t: what for t, what in TASKS.items() if t not in READING_ELSEWHERE}, READING_ELSEWHERE
        return TASKS, {}

    def _answer(
        self,
        student: str,
        where: Scope,
        course_id: str,
        reading: str,
        history: list[Message],
        question: str,
        route: Route,
        trace: Trace,
        progress: Progress,
    ) -> dict:
        """the question agent's answer, from the passages a search finds for the question as it stands alone"""
        progress({"type": "status", "status": "searching"})
        passages = self._passages(course_id, route.query, self._paper(where))
        trace.search(
            route.query,
            [
                Passage(
                    reference=reference,
                    text=text,
                    **source.model_dump(include={"document_id", "filename", "section", "title"}),
                )
                for reference, (source, text) in passages.items()
            ],
            course_id,
        )
        system = prompts.load("question-agent")
        progress({"type": "status", "status": "writing"})
        answered = self._answered(student, system, history, reading, passages, question, route.query, progress)
        cited = [passages[ref][0] for ref in dict.fromkeys(answered.cited) if ref in passages]
        covered = answered.covered and bool(cited)
        answer = PASSAGE_REFERENCES.sub("", answered.answer).strip() or "Your material does not cover this."
        return {
            "kind": "answer",
            "answer": answer,
            "covered": covered,
            "sources": cited if covered else [],
            "prompt": system.ref,
        }

    def conversation(self, student: str, where: Scope) -> Conversation:
        """the student's conversation on the material or the topic, oldest turn first"""
        self._courses.get_by_id(student, where.course_id)
        conversation_id = self._conversation_id(student, where, create=False)
        if conversation_id is None:
            return Conversation(id=None, turns=[])
        turns = storage.conversation_turns
        with self._engine.connect() as connection:
            rows = connection.execute(
                select(turns).where(turns.c.conversation_id == conversation_id).order_by(turns.c.created_at)
            ).all()
        ratings = self._ratings([row.id for row in rows])
        return Conversation(id=conversation_id, turns=[self._turn(student, row, ratings.get(row.id)) for row in rows])

    def rate(self, student: str, turn_id: str, rating: Rating | None) -> Turn:
        """the student's rating of a reply to them, or none if ``rating`` is None, which takes it back"""
        turns, conversations = storage.conversation_turns, storage.conversations
        with self._engine.connect() as connection:
            row = connection.execute(
                select(turns, conversations.c.course_id, conversations.c.document_id)
                .join(conversations, conversations.c.id == turns.c.conversation_id)
                .where(turns.c.id == turn_id, conversations.c.student == student)
            ).first()
        if row is None:
            raise NotFound("no such reply of the assistant to you")
        table = storage.answer_ratings
        with self._engine.begin() as connection:
            connection.execute(delete(table).where(table.c.turn_id == turn_id))
            if rating is not None:
                connection.execute(
                    insert(table).values(
                        turn_id=turn_id,
                        student=student,
                        course_id=row.course_id,
                        document_id=row.document_id,
                        kind=row.kind,
                        question=row.question,
                        answer=row.answer,
                        rating=rating,
                        rated_at=now(),
                        trace_id=row.trace_id,
                    )
                )
        self._ai.traces.score(row.trace_id, RATING, RATING_SCORES.get(rating) if rating else None)
        return self._turn(student, row, rating)

    def start_again(self, student: str, where: Scope) -> Conversation:
        """forgets the student's conversation on the material or the topic, so the next request starts a new one"""
        self._courses.get_by_id(student, where.course_id)
        conversation_id = self._conversation_id(student, where, create=False)
        if conversation_id is not None:
            self._forget([conversation_id])
        return Conversation(id=None, turns=[])

    def forget_material(self, document_id: str) -> None:
        """forgets every student's conversation on the deleted material"""
        table = storage.conversations
        with self._engine.connect() as connection:
            ids = [row.id for row in connection.execute(select(table.c.id).where(table.c.document_id == document_id))]
        self._forget(ids)
        self._forget_ratings(storage.answer_ratings.c.document_id == document_id)

    def forget_course(self, course_id: str) -> None:
        """forgets every student's conversations in the deleted course"""
        table = storage.conversations
        with self._engine.connect() as connection:
            ids = [row.id for row in connection.execute(select(table.c.id).where(table.c.course_id == course_id))]
        self._forget(ids)
        self._forget_ratings(storage.answer_ratings.c.course_id == course_id)

    def forget_student(self, student: str) -> None:
        table = storage.conversations
        with self._engine.connect() as connection:
            ids = [row.id for row in connection.execute(select(table.c.id).where(table.c.student == student))]
        self._forget(ids)
        self._forget_ratings(storage.answer_ratings.c.student == student)

    # answering

    def _answered(
        self,
        student: str,
        system: str,
        history: list[Message],
        reading: str,
        passages: dict[str, tuple[Source, str]],
        question: str,
        query: str,
        progress: Progress = _ignored,
    ) -> Answered:
        material = "\n\n".join(
            f"[{reference}] {source.filename} › {source.title}\n{text}"
            for reference, (source, text) in passages.items()
        )
        prompt = (
            f"The student is {reading}.\n\n"
            f"Passages of their material:\n\n{material or '(none found)'}\n\n"
            f"Their request, standing alone: {query}\n\n"
            f"The student says:\n{question}"
        )
        for attempt in range(2):
            if attempt:
                progress({"type": "restart"})
            reply = self._ai.complete(
                student,
                "assistant",
                system,
                prompt,
                json_schema=Answered.model_json_schema(),
                history=history,
                usable=lambda text: Answered.model_validate(json.loads(text)),
                on_text=_Streamed(lambda text: progress({"type": "text", "text": text})),
            )
            try:
                return Answered.model_validate(json.loads(reply))
            except (ValueError, ValidationError) as e:
                logger.warning(f"the AI's reply is not valid: {e}")
        raise AIFailed("the assistant could not answer that; try asking another way")

    def _passages(self, course_id: str, question: str, paper: str | None = None) -> dict[str, tuple[Source, str]]:
        """the passages of the course's material, or of the paper if one is given, that a search finds for the
        question, with their sections, by reference, e.g. P1"""
        only = {PAPER: paper} if paper else None
        chunks = self._platform.search(course_id, question, top_k=PASSAGES, metadata_filter=only)
        return {
            f"P{i}": (_source(chunk), chunk.content[:PASSAGE_CHARACTERS]) for i, chunk in enumerate(chunks, start=1)
        }

    def _in_collection(self, course_id: str) -> bool:
        return self._papers is not None and self._papers.is_collection(course_id)

    def _paper(self, where: Scope) -> str | None:
        """the paper being read, by the id it's marked with, if the student is reading one"""
        if not where.document_id or not self._in_collection(where.course_id):
            return None
        document = self._platform.get_document(where.course_id, where.document_id)
        return document.metadata.get(PAPER) if document else None

    def _describe(self, student: str, where: Scope) -> str:
        if self._in_collection(where.course_id):
            return self._describe_paper(student, where)
        if not where.document_id:
            return f"studying the topic {where.subject} › {where.topic}"
        opened = self._reading.open(student, where.course_id, where.document_id)
        title = next((s.title for s in opened.sections if s.position == where.section), "")
        section = f'the section "{title}" of ' if title else ""
        return f'reading {section}"{opened.filename}", of the topic {opened.subject} › {opened.topic}'

    def _describe_paper(self, student: str, where: Scope) -> str:
        collection = self._courses.get_by_id(student, where.course_id).name
        if not where.document_id:
            return f"studying all the papers of the collection {collection}"
        opened = self._reading.open(student, where.course_id, where.document_id)
        title = next((s.title for s in opened.sections if s.position == where.section), "")
        section = f'the section "{title}" of ' if title else ""
        kept = self._papers.details([where.document_id]).get(where.document_id)
        paper = f'"{kept.title}" ({opened.filename})' if kept else f'"{opened.filename}"'
        return f"reading {section}the paper {paper}, of the collection {collection}"

    def _scope(self, student: str, where: Scope, of: str) -> Scope:
        """what a summary, a quiz or flashcards asked for are of, given where the student is"""
        if not where.document_id or of == "topic":
            if where.document_id:
                opened = self._reading.open(student, where.course_id, where.document_id)
                return Scope(course_id=where.course_id, subject=opened.subject, topic=opened.topic)
            return Scope(course_id=where.course_id, subject=where.subject, topic=where.topic)
        if of == "section" and where.section is not None:
            return Scope(course_id=where.course_id, document_id=where.document_id, section=where.section)
        return Scope(course_id=where.course_id, document_id=where.document_id)

    # conversations

    def _conversation_id(self, student: str, where: Scope, create: bool) -> str | None:
        about = _about(where)
        table = storage.conversations
        conditions = [table.c.student == student, table.c.course_id == about.course_id]
        for column in ("document_id", "subject", "topic"):
            value = getattr(about, column)
            conditions.append(table.c[column].is_(None) if value is None else table.c[column] == value)
        with self._engine.connect() as connection:
            row = connection.execute(select(table.c.id).where(*conditions)).first()
        if row or not create:
            return row.id if row else None

        conversation_id = f"study-{uuid.uuid4().hex}"
        self._platform.start_conversation(student, conversation_id)
        with self._engine.begin() as connection:
            connection.execute(
                insert(table).values(
                    id=conversation_id,
                    student=student,
                    course_id=about.course_id,
                    document_id=about.document_id,
                    subject=about.subject,
                    topic=about.topic,
                    created_at=now(),
                )
            )
        return conversation_id

    def _forget(self, ids: list[str]) -> None:
        for conversation_id in ids:
            self._platform.end_conversation(conversation_id)
        with self._engine.begin() as connection:
            connection.execute(
                delete(storage.conversation_turns).where(storage.conversation_turns.c.conversation_id.in_(ids))
            )
            connection.execute(delete(storage.conversations).where(storage.conversations.c.id.in_(ids)))

    def _forget_ratings(self, condition) -> None:
        with self._engine.begin() as connection:
            connection.execute(delete(storage.answer_ratings).where(condition))

    def _ratings(self, turn_ids: list[str]) -> dict[str, Rating]:
        table = storage.answer_ratings
        if not turn_ids:
            return {}
        with self._engine.connect() as connection:
            rows = connection.execute(select(table.c.turn_id, table.c.rating).where(table.c.turn_id.in_(turn_ids)))
            return {row.turn_id: row.rating for row in rows}

    def _turn(self, student: str, row, rating: Rating | None = None) -> Turn:
        return Turn(
            id=row.id,
            question=row.question,
            kind=row.kind,
            answer=row.answer,
            covered=row.covered,
            sources=[Source(**source) for source in row.sources],
            summary=self._summaries.by_id(student, row.summary_id) if row.summary_id else None,
            quiz=self._quizzes.by_id(student, row.quiz_id) if row.quiz_id else None,
            deck=self._flashcards.by_id(student, row.deck_id) if row.deck_id else None,
            created_at=row.created_at,
            rating=rating,
            prompt=row.prompt,
        )
