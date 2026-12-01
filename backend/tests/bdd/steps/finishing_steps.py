"""Finishing material, and a subject's progress (features/finishing_material.feature)."""

from pytest_bdd import given, parsers, then, when


def _finished_path(material: dict) -> str:
    return f"/api/courses/{material['course_id']}/materials/{material['document_id']}/finished"


def _mark(client, students, context, filename: str, done: bool, name: str | None = None) -> None:
    # the material as its owner sees it; marked as the student
    material = students.find_material(filename)
    call = client.put if done else client.delete
    context["response"] = call(_finished_path(material), headers=students.headers(name))


@when(parsers.re(r'I mark "(?P<filename>[^"]+)" as (?P<how>finished|not finished)$'))
def mark(client, students, context, filename, how):
    _mark(client, students, context, filename, how == "finished")
    assert context["response"].status_code == 200, context["response"].text


@given(parsers.re(r'I have marked "(?P<filename>[^"]+)" as finished$'))
def have_marked(client, students, context, filename):
    mark(client, students, context, filename, "finished")


@when(parsers.re(r'the student "(?P<name>[^"]+)" marks "(?P<filename>[^"]+)" as finished$'))
def student_marks(client, students, context, name, filename):
    _mark(client, students, context, filename, True, name=name)


@then(parsers.re(r'"(?P<filename>[^"]+)" is (?P<how>finished|not finished)$'))
def is_finished(client, students, filename, how):
    material = students.find_material(filename)
    response = client.get(
        f"/api/courses/{material['course_id']}/materials/{material['document_id']}/progress",
        headers=students.headers(),
    )
    assert response.status_code == 200, response.text
    assert response.json()["finished"] is (how == "finished"), response.json()


@when(parsers.re(r'I open every section of "(?P<filename>[^"]+)"$'))
def open_every_section(client, students, filename):
    material = students.find_material(filename)
    for section in students.open(material).json()["sections"]:
        path = f"/api/courses/{material['course_id']}/materials/{material['document_id']}"
        response = client.post(f"{path}/sections/{section['position']}/opened", headers=students.headers())
        assert response.status_code == 200, response.text


def _progress(client, students, location: str, name: str | None = None) -> dict:
    course, subject = location.split("/")
    course_id = next(c["id"] for c in students.courses(name=name) if c["name"] == course)
    response = client.get(f"/api/courses/{course_id}/subjects/{subject}/progress", headers=students.headers(name))
    assert response.status_code == 200, response.text
    return response.json()


@then(
    parsers.re(
        r'(?:my progress|the progress of "(?P<name>[^"]+)") in "(?P<location>[^"]+)" is (?P<done>\d+) of '
        r"(?P<total>\d+) materials, (?P<percent>\d+)%$"
    )
)
def progress_is(client, students, name, location, done, total, percent):
    progress = _progress(client, students, location, name)
    assert (progress["finished"], progress["materials"], progress["percent"]) == (
        int(done),
        int(total),
        int(percent),
    ), progress
