"""Steps of subject_logos.feature: the logos of subjects."""

from pytest_bdd import given, parsers, then, when

from tests.images import UNSAFE_SVGS, make_png

MB = 1024 * 1024
GOPHER_SVG = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><circle cx="5" cy="5" r="4"/></svg>'
# a file of each kind, by its name
LOGOS = {
    "gopher.png": make_png(),
    "gopher.jpg": b"\xff\xd8\xff\xe0" + b"\x00" * 16,
    "gopher.gif": b"GIF89a" + b"\x00" * 16,
    "gopher.webp": b"RIFF\x10\x00\x00\x00WEBPVP8 " + b"\x00" * 8,
    "gopher.svg": GOPHER_SVG,
    "notes.txt": b"Not an image.",
}


def _give(students, course: str, subject: str, filename: str, content: bytes, student: str | None = None):
    return students.client.put(
        f"/api/courses/{course}/subjects/{subject}/logo",
        headers=students.headers(student),
        files={"file": (filename, content)},
    )


def _subject(students, course: str, subject: str) -> dict:
    response = students.client.get(f"/api/courses/{course}/subjects", headers=students.headers())
    assert response.status_code == 200, response.text
    return next(s for s in response.json() if s["subject"] == subject)


def _logo(students, course: str, subject: str, student: str | None = None):
    return students.client.get(f"/api/courses/{course}/subjects/{subject}/logo", headers=students.headers(student))


@when(parsers.re(r'I give the subject "(?P<subject>[^"]+)" of "(?P<course>[^"]+)" the logo "(?P<logo>[^"]+)"$'))
def give_logo(students, context, subject, course, logo):
    context["version before"] = context.get("version")
    context["response"] = _give(students, course, subject, logo, LOGOS[logo])
    if context["response"].status_code == 200:
        context["version"] = context["response"].json()["logo"]


@given(parsers.re(r'I have given the subject "(?P<subject>[^"]+)" of "(?P<course>[^"]+)" the logo "(?P<logo>[^"]+)"$'))
def have_given_logo(students, context, subject, course, logo):
    response = _give(students, course, subject, logo, LOGOS[logo])
    assert response.status_code == 200, response.text
    context["version"] = response.json()["logo"]


@when(
    parsers.re(
        r'the student "(?P<student>[^"]+)" gives the subject "(?P<subject>[^"]+)" of "(?P<course>[^"]+)" '
        r'the logo "(?P<logo>[^"]+)"$'
    )
)
def student_gives_logo(students, context, student, subject, course, logo):
    context["response"] = _give(students, course, subject, logo, LOGOS[logo], student)


@when(parsers.re(r'I give the subject "(?P<subject>[^"]+)" of "(?P<course>[^"]+)" an SVG logo with a script$'))
def give_unsafe_logo(students, context, subject, course):
    context["response"] = _give(students, course, subject, "logo.svg", UNSAFE_SVGS["a script"])


@when(parsers.re(r'I give the subject "(?P<subject>[^"]+)" of "(?P<course>[^"]+)" a logo of (?P<size>\d+) MB$'))
def give_large_logo(students, context, subject, course, size):
    context["response"] = _give(students, course, subject, "big.png", make_png() + b"\x00" * (int(size) * MB))


@when(parsers.re(r'I take away the logo of the subject "(?P<subject>[^"]+)" of "(?P<course>[^"]+)"$'))
def take_logo_away(students, context, subject, course):
    response = students.client.delete(f"/api/courses/{course}/subjects/{subject}/logo", headers=students.headers())
    assert response.status_code == 200, response.text
    assert response.json()["logo"] is None


@then(parsers.re(r'the subject "(?P<subject>[^"]+)" of "(?P<course>[^"]+)" has no logo$'))
def has_no_logo(students, subject, course):
    assert _subject(students, course, subject)["logo"] is None
    assert _logo(students, course, subject).status_code == 404


@then(parsers.re(r'the subject "(?P<subject>[^"]+)" of "(?P<course>[^"]+)" has the logo "(?P<logo>[^"]+)"$'))
def has_logo(students, context, subject, course, logo):
    assert context.get("response") is None or context["response"].status_code == 200, context["response"].text
    assert _subject(students, course, subject)["logo"]
    _sees(students, course, subject, logo)


@then(
    parsers.re(
        r'the student "(?P<student>[^"]+)" sees the logo "(?P<logo>[^"]+)" of the subject "(?P<subject>[^"]+)" '
        r'of "(?P<course>[^"]+)"$'
    )
)
def student_sees_logo(students, student, logo, subject, course):
    _sees(students, course, subject, logo, student)


def _sees(students, course: str, subject: str, logo: str, student: str | None = None):
    response = _logo(students, course, subject, student)
    assert response.status_code == 200, response.text
    assert response.content == LOGOS[logo]
    # served as the image it was checked to be, and nothing else
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["content-security-policy"] == "default-src 'none'"


@then("the version of its logo has changed")
def version_changed(context):
    assert context["version"] and context["version"] != context["version before"]


@then(parsers.parse('I am told "{filename}" is not an image'))
def told_not_image(context, filename):
    response = context["response"]
    assert response.status_code == 422, response.text
    assert f"{filename!r} is not an image" in response.json()["detail"]


@then("I am told the SVG can't be shown safely")
def told_unsafe_svg(context):
    response = context["response"]
    assert response.status_code == 422, response.text
    assert "can be shown safely" in response.json()["detail"]


@then("I am told a logo is up to 1 MB")
def told_too_large(context):
    response = context["response"]
    assert response.status_code == 413, response.text
    assert "a logo is up to 1 MB" in response.json()["detail"]


@then(parsers.re(r'I am told there is no subject "(?P<subject>[^"]+)" in "(?P<course>[^"]+)"$'))
def told_no_subject(context, subject, course):
    response = context["response"]
    assert response.status_code == 404, response.text
    assert f"no subject {subject!r} in {course!r}" in response.json()["detail"]
