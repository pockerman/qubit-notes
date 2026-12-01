"""The sections of a material each student has opened (features/reading_progress.feature), and the materials they
have finished, which make up their progress in a subject (features/finishing_material.feature).

Every time a section is shown is kept, so that when and how often can be told later as well as whether. Opening a
section isn't reading it, so it's called what it is. A section is shown with its subsections, so they count as opened.
A material is finished only when the student says so.
"""

import uuid
from collections.abc import Callable
from datetime import datetime

from pydantic import BaseModel
from sqlalchemy import delete, insert, select
from sqlalchemy.engine import Engine

from qubit_notes import storage
from qubit_notes.domain.courses import Courses
from qubit_notes.domain.materials import Materials
from qubit_notes.domain.reading import Reading
from qubit_notes.domain.written import now
from qubit_notes.platform.port import IngestStatus

finished = storage.finished_materials


class Progress(BaseModel):
    """how many sections a material has, and the positions of those opened, in order"""

    sections: int
    opened: list[int]
    # whether the student has said they have studied it
    finished: bool = False


class SubjectProgress(BaseModel):
    """how many of a subject's materials the student has finished, of all of them, and as a percentage rounded down"""

    materials: int
    finished: int
    percent: int
    # the finished ones
    finished_documents: list[str]


class ReadingProgress:
    def __init__(
        self,
        engine: Engine,
        reading: Reading,
        courses: Courses,
        materials: Materials,
        clock: Callable[[], datetime] = now,
    ):
        self._engine = engine
        self._reading = reading
        self._courses = courses
        self._materials = materials
        self.now = clock

    def opened(self, student: str, course_id: str, document_id: str, position: int) -> Progress:
        """the student was shown the section at the position, and its subsections with it"""
        shown = self._reading.read(student, course_id, document_id, position)
        at = self.now()
        rows = [
            {
                "id": uuid.uuid4().hex,
                "student": student,
                "course_id": course_id,
                "document_id": document_id,
                "section": part.section.position,
                "opened_at": at,
            }
            for part in shown
        ]
        with self._engine.begin() as connection:
            connection.execute(insert(storage.section_opens), rows)
        return self.progress(student, course_id, document_id)

    def progress(self, student: str, course_id: str, document_id: str) -> Progress:
        """what the student has opened of the material; sections it no longer has aren't counted"""
        sections = {section.position for section in self._reading.open(student, course_id, document_id).sections}
        table = storage.section_opens
        with self._engine.connect() as connection:
            rows = connection.execute(
                select(table.c.section).where(table.c.student == student, table.c.document_id == document_id).distinct()
            ).all()
        return Progress(
            sections=len(sections),
            opened=sorted(sections & {row.section for row in rows}),
            finished=self._is_finished(student, document_id),
        )

    def finish(self, student: str, course_id: str, document_id: str, done: bool = True) -> Progress:
        """the student has studied the material, or, with ``done`` false, takes back that they have"""
        # a material of a course the student is a member of
        self._reading.open(student, course_id, document_id)
        with self._engine.begin() as connection:
            connection.execute(
                delete(finished).where(finished.c.student == student, finished.c.document_id == document_id)
            )
            if done:
                connection.execute(
                    insert(finished).values(
                        student=student, course_id=course_id, document_id=document_id, finished_at=self.now()
                    )
                )
        return self.progress(student, course_id, document_id)

    def subject(self, student: str, course_id: str, subject: str) -> SubjectProgress:
        """how much of the subject's material the student has finished; material that failed to process isn't counted"""
        course = self._courses.get_by_id(student, course_id)
        documents = {
            m.document_id for m in self._materials.list_of(course, subject=subject) if m.status != IngestStatus.FAILED
        }
        with self._engine.connect() as connection:
            done = set(
                connection.execute(
                    select(finished.c.document_id).where(
                        finished.c.student == student, finished.c.course_id == course_id
                    )
                ).scalars()
            )
        finished_documents = sorted(documents & done)
        percent = len(finished_documents) * 100 // len(documents) if documents else 0
        return SubjectProgress(
            materials=len(documents),
            finished=len(finished_documents),
            percent=percent,
            finished_documents=finished_documents,
        )

    def _is_finished(self, student: str, document_id: str) -> bool:
        with self._engine.connect() as connection:
            return (
                connection.execute(
                    select(finished.c.document_id).where(
                        finished.c.student == student, finished.c.document_id == document_id
                    )
                ).first()
                is not None
            )

    def forget_material(self, document_id: str) -> None:
        with self._engine.begin() as connection:
            connection.execute(delete(storage.section_opens).where(storage.section_opens.c.document_id == document_id))
            connection.execute(delete(finished).where(finished.c.document_id == document_id))

    def forget_course(self, course_id: str) -> None:
        with self._engine.begin() as connection:
            connection.execute(delete(storage.section_opens).where(storage.section_opens.c.course_id == course_id))
            connection.execute(delete(finished).where(finished.c.course_id == course_id))
