import re
from urllib.parse import unquote

from playwright.sync_api import Page, expect
from pytest_bdd import given, parsers, then, when

from tests.pdfs import make_pdf


def _sign_in(page: Page, students, name: str) -> None:
    students.me = name
    page.goto("/")
    # another student of the scenario may be signed in already
    menu = page.get_by_role("button", name="Menu")
    expect(page.get_by_label("Your name").or_(menu)).to_be_visible()
    if menu.is_visible():
        choose_from_menu(page, "Sign out")
    page.get_by_label("Your name").fill(students.id(name))
    page.get_by_role("button", name="Sign in").click()
    expect_signed_in(page, students.id(name))


def expect_signed_in(page: Page, student: str) -> None:
    """the app says who is signed in at the top of its menu, which is opened to see it and closed again"""
    menu = page.get_by_role("button", name="Menu")
    menu.click()
    expect(page.get_by_role("menu", name="Menu").get_by_text(f"Signed in as {student}")).to_be_visible()
    page.keyboard.press("Escape")
    expect(page.get_by_role("menu", name="Menu")).to_have_count(0)


def choose_from_menu(page: Page, item: str) -> None:
    """chooses an item of the app's menu, in the bar, or of one of its submenus, as "Settings › Account" """
    page.get_by_role("button", name="Menu").click()
    menu = page.get_by_role("menu", name="Menu")
    *submenus, item = [part.strip() for part in item.split("›")]
    for submenu in submenus:
        menu.get_by_role("menuitem", name=submenu, exact=True).click()
        menu = page.get_by_role("menu", name=submenu)
    menu.get_by_role("menuitem", name=item, exact=True).click()


def _topic(page: Page, subject: str, topic: str):
    """a topic as its subject's page lists it"""
    open_subject_page(page, subject)
    return page.get_by_role("region", name=f"{subject} › {topic}")


def _page_title(page: Page) -> str:
    """the heading of the page shown: a course's name, "subject › topic", a material's filename, …"""
    heading = page.get_by_role("main").get_by_role("heading", level=2).first
    expect(heading).to_be_visible()
    return heading.inner_text()


def open_subject_page(page: Page, subject: str) -> None:
    """the subject's page, from the course page, a subject's page or a topic's"""
    title = _page_title(page)
    if page.locator("#subject-title").count() and title == subject:
        return
    # a topic's page goes back to its subject's, and a subject's to the course
    if page.locator("#topic-title").count():
        page.get_by_role("link", name=re.compile("^← Back to ")).click()
        expect(page.locator("#subject-title")).to_be_visible()
        if _page_title(page) == subject:
            return
    if page.locator("#subject-title").count():
        page.get_by_role("link", name=re.compile("^← Back to ")).click()
    expect(page.locator("#course-title")).to_be_visible()
    page.get_by_role("list", name="Subjects").get_by_role("link", name=subject, exact=True).click()
    expect(page.locator("#subject-title")).to_have_text(subject)


def open_topic_page(page: Page, subject: str, topic: str) -> None:
    """the topic's page, from the course page, a subject's page or another topic's"""
    if _page_title(page) == f"{subject} › {topic}":
        return
    _topic(page, subject, topic).get_by_role("link", name=topic, exact=True).click()
    expect(page.get_by_role("heading", name=f"{subject} › {topic}", level=2)).to_be_visible()


def open_topic_of(page: Page, students, filename: str) -> None:
    """the page of the topic the material is in, unless a page with the material is shown already"""
    if " › " in _page_title(page):
        return
    material = students.find_material(filename)
    open_topic_page(page, *_names(students, material["course"], material["subject"], material["topic"]))


def _names(students, course: str, subject: str, topic: str) -> tuple[str, str]:
    """what a subject and topic are called, by their ids, as the app shows them"""
    response = students.client.get(f"/api/courses/{course}/topics", headers=students.headers())
    assert response.status_code == 200, response.text
    named = next(t for t in response.json() if (t["subject"], t["topic"]) == (subject, topic))
    return named["subject_name"], named["name"]


def slug(name: str) -> str:
    """a name as the app stores it, e.g. "Computer Science" as computer-science"""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def go_to_courses(page: Page) -> None:
    # reloaded, as courses may have been created since the page was loaded
    page.goto("/#/")
    page.reload()
    expect(page.get_by_role("heading", name="My courses", level=2)).to_be_visible()


def open_course_page(page: Page, course: str) -> None:
    go_to_courses(page)
    page.get_by_role("list", name="Courses").get_by_role("link", name=re.compile(f"^{course}\\b")).click()
    expect(page.get_by_role("heading", name=course, level=2)).to_be_visible()


def create_course_in_browser(page: Page, name: str) -> None:
    go_to_courses(page)
    page.get_by_role("button", name="Create new course").click()
    form = page.get_by_role("form", name="New course")
    form.get_by_label("Course name").fill(name)
    form.get_by_role("button", name="Create course").click()
    # shown by the title typed
    expect(page.get_by_role("heading", name=name, level=2)).to_be_visible()


def upload_on_add_page(page: Page, filename: str, subject: str | None, topic: str | None) -> None:
    """on the Add material page, which may have the topic filled in already"""
    expect(page.get_by_role("heading", name=re.compile("^Add material"), level=2)).to_be_visible()
    form = page.get_by_role("form", name=re.compile("^Upload to "))
    if subject is not None:
        form.get_by_label("Subject").fill(subject)
    if topic is not None:
        form.get_by_label("Topic").fill(topic)
    form.get_by_label("File").set_input_files(
        {"name": filename, "mimeType": "text/plain", "buffer": f"Notes on {topic or 'the topic'}.".encode()}
    )
    form.get_by_role("button", name="Upload").click()


@when("I open qubit-notes")
def open_app(page):
    page.goto("/")


@when(parsers.parse('I sign in as "{name}"'))
def sign_in(page, students, name):
    _sign_in(page, students, name)


@given(parsers.parse('I am signed in as "{name}"'))
def signed_in(page, students, name):
    _sign_in(page, students, name)


@then(parsers.parse('I see that I am signed in as "{name}"'))
def see_signed_in(page, students, name):
    expect_signed_in(page, students.id(name))


@then("I see that the platform is connected")
def see_connected(page):
    expect(page.get_by_role("status").filter(has_text="Platform connected")).to_be_visible()


@then("I see that I have no courses yet")
def see_no_courses(page):
    expect(page.get_by_text("You have no courses yet.")).to_be_visible()


@when(parsers.parse('I upload "{filename}" to the course "{course}", subject "{subject}", topic "{topic}"'))
def upload_in_browser(page, context, filename, course, subject, topic):
    context["course"] = course
    go_to_courses(page)
    if (
        page.get_by_role("list", name="Courses")
        .get_by_role("link", name=re.compile(f"^{re.escape(course)}\\b"))
        .count()
    ):
        open_course_page(page, course)
    else:
        create_course_in_browser(page, course)
    page.get_by_role("link", name="Add material", exact=True).click()
    upload_on_add_page(page, filename, subject, topic)
    # back in the course, where the material shows as ready once processed; that takes a while on gogi
    expect(page.get_by_role("listitem").filter(has_text=filename)).to_contain_text("ready", timeout=120_000)


@then(parsers.parse('I see the course "{course}" in my courses'))
def see_course(page, course):
    go_to_courses(page)
    cards = page.get_by_role("list", name="Courses")
    expect(cards.get_by_role("link", name=re.compile(f"^{course}\\b"))).to_be_visible()


@when(parsers.parse('I open the course "{course}"'))
def open_course(page, course):
    open_course_page(page, course)


@then(parsers.parse('I see "{filename}" under "{subject}" › "{topic}"'))
def see_under(page, context, filename, subject, topic):
    # the scenario may have looked at its courses since, which are on a page of their own
    if context.get("course") and page.get_by_role("heading", name="My courses", level=2).count():
        open_course_page(page, context["course"])
    # a topic's material is on its page
    open_topic_page(page, subject, topic)
    expect(page.get_by_role("list", name="Materials").get_by_text(filename, exact=True)).to_be_visible()


@then(parsers.parse('I see that "{filename}" is ready'))
def see_ready(page, filename):
    expect(page.get_by_role("listitem").filter(has_text=filename)).to_contain_text("ready", timeout=120_000)


@then(parsers.parse('I see the subjects "{subjects}"'))
def see_subjects(page, subjects):
    expect(page.get_by_role("main").get_by_role("heading", level=3)).to_have_text(
        [subject.strip() for subject in subjects.split(",")]
    )


@when(parsers.parse('I delete "{filename}"'))
def delete_in_browser(page, students, filename):
    open_topic_of(page, students, filename)
    page.get_by_role("button", name=f"Delete {filename}").click()


@then(parsers.parse('I no longer see "{filename}"'))
def no_longer_see(page, filename):
    expect(page.get_by_role("main").get_by_text(filename)).to_have_count(0)


@when(parsers.parse('I share it with "{name}" as {role}'))
def share_in_browser(page, students, name, role):
    # a course, or a collection of papers
    form = page.get_by_role("form", name=re.compile("^Share this (course|collection)$"))
    form.get_by_label("Classmate").fill(students.id(name))
    form.get_by_label("Role").select_option({"a reader": "reader", "an owner": "owner"}[role])
    form.get_by_role("button", name="Share").click()


@then(parsers.parse('I see "{name}" as {role} of the course'))
def see_member(page, students, name, role):
    member = page.get_by_role("list", name="Members").get_by_role("listitem").filter(has_text=students.id(name))
    expect(member).to_contain_text({"a reader": "reader", "an owner": "owner"}[role])


@when("I open its members")
def open_members(page):
    page.get_by_role("link", name="Members", exact=True).click()
    expect(page.get_by_role("heading", name=re.compile("^Members of "), level=2)).to_be_visible()


@then("I do not see the members on the course page")
def no_members_on_course_page(page):
    expect(page.get_by_role("list", name="Members")).to_have_count(0)
    expect(page.get_by_role("form", name="Share this course")).to_have_count(0)


@then(parsers.parse('I can go back to the course "{course}"'))
def back_to_course(page, course):
    page.get_by_role("link", name=f"← {course}").click()
    expect(page.get_by_role("heading", name=course, level=2)).to_be_visible()


@then("I am not offered to share the course")
def not_offered_to_share(page):
    expect(page.get_by_role("list", name="Members")).to_be_visible()
    expect(page.get_by_role("form", name="Share this course")).to_have_count(0)


@then(parsers.parse('I see that the course is shared with me by "{owner}" as {role}'))
def see_shared(page, students, owner, role):
    expect(page.get_by_text(f"Shared with you by {students.id(owner)} as {role}")).to_be_visible()


@then("I cannot upload, delete or share in this course")
def cannot_change(page):
    course = page.get_by_role("main")
    expect(course.get_by_role("button", name=re.compile("^Delete "))).to_have_count(0)
    expect(course.get_by_role("link", name=re.compile("^Add material"))).to_have_count(0)
    expect(course.get_by_role("form", name="Share this course")).to_have_count(0)


# reading


@when(parsers.parse('I open "{filename}" to read it'))
def open_to_read(page, students, filename):
    open_topic_of(page, students, filename)
    # the material in its topic's list, not a mention of another topic
    page.get_by_role("link", name=filename, exact=True).and_(page.locator("a.filename")).click()
    expect(page.get_by_role("heading", name=filename, level=2)).to_be_visible()


@then(parsers.parse('I see its sections "{titles}"'))
def see_its_sections(page, titles):
    outline = page.get_by_role("navigation", name="Sections")
    expect(outline.get_by_role("button")).to_have_text([title.strip() for title in titles.split(",")])


@when(parsers.parse('I choose the section "{title}"'))
def choose_section(page, title):
    page.get_by_role("navigation", name="Sections").get_by_role("button", name=title, exact=True).click()


def _section_heading(page: Page, title: str):
    return page.get_by_role("article", name="Section text").get_by_role("heading", name=title, exact=True)


@when(parsers.parse('I scroll to the section "{title}"'))
def scroll_to_section(page, title):
    heading = _section_heading(page, title)
    expect(heading).to_be_attached()
    # as the student would: the heading just under the reader's header, which is then at the top of the page
    heading.evaluate(
        """heading => {
          const header = document.querySelector('.reader-top').getBoundingClientRect().height
          window.scrollTo(0, window.scrollY + heading.getBoundingClientRect().top - header - 4)
        }"""
    )


@when("I scroll to the end of the material")
def scroll_to_end(page):
    expect(page.get_by_role("article", name="Section text")).not_to_be_empty()
    page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")


@then(parsers.parse('the section "{title}" is at the top of the text'))
def section_at_top(page, title):
    heading = _section_heading(page, title)
    expect(heading).to_be_in_viewport()
    header = page.locator(".reader-top").bounding_box()
    top = heading.bounding_box()["y"]
    assert header["y"] + header["height"] - 1 <= top <= header["y"] + header["height"] + 60, (header, top)


@then(parsers.parse('the section "{title}" is the one being read'))
def section_being_read(page, title):
    section = page.get_by_role("navigation", name="Sections").get_by_role("button", name=title, exact=True)
    expect(section).to_have_attribute("aria-current", "true")


@then("I see the material's name and its actions")
def see_name_and_actions(page):
    expect(page.get_by_role("button", name="← Back")).to_be_in_viewport()
    expect(page.locator("#reader-title")).to_be_in_viewport()
    actions = page.get_by_role("group", name="Material actions")
    expect(actions.get_by_role("button", name="Edit")).to_be_in_viewport()
    expect(actions.get_by_role("button", name="Download")).to_be_in_viewport()


@given(parsers.parse("my screen is {width:d} pixels wide"))
def screen_width(page, width):
    page.set_viewport_size({"width": width, "height": 900})


@then(parsers.parse("the text is at least {percent:d}% of the page wide"))
def text_width(page, percent):
    text = page.get_by_role("article", name="Section text")
    expect(text).to_be_visible()
    assert text.bounding_box()["width"] >= page.viewport_size["width"] * percent / 100, text.bounding_box()


def _section_text(page: Page):
    # the text being read, or the preview of the text being written
    return page.get_by_role("article", name=re.compile("^(Section text|Preview)$"))


@then(parsers.parse('I see a table with the columns "{columns}"'))
def see_table(page, columns):
    table = _section_text(page).get_by_role("table")
    expect(table.get_by_role("columnheader")).to_have_text([column.strip() for column in columns.split(",")])


@then("the table has the rows:")
def table_rows(page, datatable):
    rows = _section_text(page).get_by_role("table").get_by_role("row")
    expect(rows).to_have_count(len(datatable))
    for row, cells in zip(rows.all(), datatable):
        expect(row.get_by_role("columnheader").or_(row.get_by_role("cell"))).to_have_text(cells)


@then(parsers.parse('"{label}" links to "{href}"'))
def links_to(page, label, href):
    expect(_section_text(page).get_by_role("link", name=label)).to_have_attribute("href", href)


@then(parsers.parse('"{text}" is shown, but not as a link'))
def not_a_link(page, text):
    expect(_section_text(page).get_by_text(text, exact=True)).to_be_visible()
    expect(_section_text(page).get_by_role("link", name=text)).to_have_count(0)


@then(parsers.parse('"{text}" is in bold'))
def in_bold(page, text):
    expect(_section_text(page).locator("strong", has_text=text)).to_be_visible()


@then(parsers.parse('"{text}" is shown as code'))
def as_code(page, text):
    expect(_section_text(page).locator("pre code", has_text=text)).to_be_visible()


@then(parsers.parse('"{text}" is shown as code in the text'))
def as_code_in_text(page, text):
    # the code alone, without the backticks around it
    expect(_section_text(page).locator("p code").filter(has_text=re.compile(f"^{re.escape(text)}$"))).to_be_visible()


@then(parsers.re(r'"(?P<tex>.+)" is typeset as mathematics, (?P<where>in the text|on a line of its own)$'))
def typeset(page, tex, where):
    # KaTeX keeps the LaTeX it typeset in the MathML it writes for screen readers
    kind = "span.math.math-display" if where == "on a line of its own" else "span.math:not(.math-display)"
    source = page.locator('annotation[encoding="application/x-tex"]', has_text=re.compile(f"^{re.escape(tex)}$"))
    expect(page.get_by_role("main").locator(kind).filter(has=source)).to_have_count(1)


@then(parsers.re(r'I see "(?P<tex>.+)" as written, marked as mathematics that could not be typeset$'))
def not_typeset(page, tex):
    error = page.get_by_role("main").locator("code.math-error")
    expect(error).to_have_text(tex)
    expect(error).to_have_attribute("title", re.compile("^Could not typeset this: "))


@then(parsers.parse('I see the text "{text}"'))
def see_text(page, text):
    expect(_section_text(page)).to_contain_text(text)


# notes

SELECT_PASSAGE = """(passage) => {
    const article = document.querySelector('article[aria-label="Section text"]')
    const walker = document.createTreeWalker(article, NodeFilter.SHOW_TEXT)
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        const at = node.textContent.indexOf(passage)
        if (at < 0) continue
        const range = document.createRange()
        range.setStart(node, at)
        range.setEnd(node, at + passage.length)
        const selection = window.getSelection()
        selection.removeAllRanges()
        selection.addRange(range)
        article.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }))
        return true
    }
    return false
}"""


def _save_note(page: Page, text: str) -> None:
    form = page.get_by_role("form", name="New note")
    form.get_by_label("Note").fill(text)
    form.get_by_role("button", name="Save note").click()


@when(parsers.parse('I select "{passage}" and note "{text}"'))
def select_and_note(page, passage, text):
    expect(page.get_by_role("article", name="Section text")).to_contain_text(passage)
    assert page.evaluate(SELECT_PASSAGE, passage), f"{passage!r} is not in the text"
    page.get_by_role("toolbar", name="Selection").get_by_role("button", name="Note").click()
    _save_note(page, text)


@when(parsers.parse('I choose "{action}" for the selection'))
def choose_for_selection(page, action):
    page.get_by_role("toolbar", name="Selection").get_by_role("button", name=action, exact=True).click()


@then(parsers.parse('"{passage}" is copied'))
def is_copied(page, passage):
    expect(page.get_by_role("toolbar", name="Selection").get_by_role("button", name="Copied")).to_be_visible()
    assert page.evaluate("navigator.clipboard.readText()") == passage


@then(parsers.parse('the passage "{passage}" is still selected'))
def still_selected(page, passage):
    assert page.evaluate("window.getSelection().toString()") == passage


@then(parsers.parse('I see my highlight of "{passage}"'))
def see_my_highlight(page, passage):
    expect(
        page.get_by_role("complementary", name="My notes").get_by_role("listitem", name=f"Highlight: {passage}")
    ).to_be_visible()


SELECT_FROM_TO = """([first, last]) => {
    const article = document.querySelector('article[aria-label="Section text"]')
    const walker = document.createTreeWalker(article, NodeFilter.SHOW_TEXT)
    let start = null
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        if (!start) {
            const at = node.textContent.indexOf(first)
            if (at >= 0) start = [node, at]
        }
        if (start) {
            const at = node.textContent.indexOf(last)
            if (at >= 0 && (node !== start[0] || at > start[1])) {
                const range = document.createRange()
                range.setStart(start[0], start[1])
                range.setEnd(node, at + last.length)
                const selection = window.getSelection()
                selection.removeAllRanges()
                selection.addRange(range)
                article.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }))
                return true
            }
        }
    }
    return false
}"""


@when(parsers.parse('I select from "{first}" to "{last}"'))
def select_from_to(page, first, last):
    expect(page.get_by_role("article", name="Section text")).to_contain_text(last)
    assert page.evaluate(SELECT_FROM_TO, [first, last]), f"{first!r} to {last!r} is not in the text"


@when(parsers.parse('I select the passage "{passage}"'))
def select_passage(page, passage):
    expect(page.get_by_role("article", name="Section text")).to_contain_text(passage)
    assert page.evaluate(SELECT_PASSAGE, passage), f"{passage!r} is not in the text"


PASSAGE_BOX = """(passage) => {
    const article = document.querySelector('article[aria-label="Section text"]')
    const walker = document.createTreeWalker(article, NodeFilter.SHOW_TEXT)
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        const at = node.textContent.indexOf(passage)
        if (at < 0) continue
        const range = document.createRange()
        range.setStart(node, at)
        range.setEnd(node, at + passage.length)
        const box = range.getBoundingClientRect()
        return { top: box.top, bottom: box.bottom, left: box.left }
    }
    return null
}"""


@then(parsers.parse('the new note opens over the text, just above or below "{passage}"'))
def note_opens_by_passage(page, passage):
    form = page.get_by_role("form", name="New note")
    expect(form).to_be_visible()
    note = form.bounding_box()
    text = page.get_by_role("article", name="Section text").bounding_box()
    words = page.evaluate(PASSAGE_BOX, passage)
    # over the text, from where the passage starts, not in a margin beside it
    assert text["x"] - 1 <= note["x"] <= words["left"] + 1, (note, text, words)
    # next to the passage, without covering it
    bottom = note["y"] + note["height"]
    above = words["top"] - 24 <= bottom <= words["top"]
    below = words["bottom"] <= note["y"] <= words["bottom"] + 24
    assert above or below, (note, words)


@when(parsers.parse('I note "{text}" at the current moment of the video'))
def note_at_current_moment(page, text):
    page.get_by_role("button", name=re.compile(r"^Add note at")).click()
    _save_note(page, text)


@then(parsers.parse('I see my note "{text}" at {moment}'))
def see_my_note_at(page, text, moment):
    note = page.get_by_role("complementary", name="My notes").get_by_role("listitem", name=f"Note: {text}")
    expect(note.get_by_role("button", name=moment)).to_be_visible()


@then(parsers.parse('I see my note "{text}"'))
def see_my_note(page, text):
    expect(
        page.get_by_role("complementary", name="My notes").get_by_role("listitem", name=f"Note: {text}")
    ).to_be_visible()


# the passages painted as highlighted, their space as it is read
HIGHLIGHTED = """() => [...(CSS.highlights.get('passages') ?? [])]
    .map((range) => range.toString().replace(/\\s+/g, ' '))"""


@then(parsers.parse('the passage "{passage}" is highlighted'))
def passage_highlighted(page, passage):
    page.wait_for_function(f"({HIGHLIGHTED})().includes({passage!r})")
    # painted pale tangerine: the rule's colour, as the page resolves it
    background = page.evaluate(
        """() => {
            const declared = [...document.styleSheets].flatMap((sheet) => [...sheet.cssRules])
                .find((rule) => rule.selectorText === '::highlight(passages)')?.style.backgroundColor
            const probe = document.createElement('span')
            probe.style.backgroundColor = declared
            document.body.append(probe)
            const resolved = getComputedStyle(probe).backgroundColor
            probe.remove()
            return resolved
        }"""
    )
    assert background == "rgb(254, 215, 170)", background


# the assistant


def _assistant(page: Page):
    return page.get_by_role("complementary", name="Assistant")


def _ai_choice(page: Page):
    return _assistant(page).get_by_role("radiogroup", name="AI")


@when("I open the assistant")
def open_assistant(page):
    page.get_by_role("button", name="AI", exact=True).click()
    expect(_assistant(page)).to_be_visible()


@then(parsers.parse('I can choose the AI from "{choices}"'))
def can_choose_ai(page, choices):
    expect(_ai_choice(page).get_by_role("radio")).to_have_count(len(choices.split(",")))
    for choice in choices.split(","):
        expect(_ai_choice(page).get_by_role("radio", name=choice.strip(), exact=True)).to_be_visible()


@when(parsers.parse('I choose the AI "{choice}"'))
def choose_ai(page, choice):
    _ai_choice(page).get_by_text(choice, exact=True).click(force=True)  # as a student can, though it does nothing


@then(parsers.parse('the AI chosen is "{choice}"'))
def ai_chosen(page, choice):
    expect(_ai_choice(page).get_by_role("radio", name=choice, exact=True)).to_be_checked()


@when(parsers.parse('I point at the AI "{choice}"'))
def point_at_ai(page, choice):
    _ai_choice(page).get_by_text(choice, exact=True).hover()


@then("I am told above it that it is not available, as its API key is missing")
def told_ai_not_available(page):
    tooltip = _ai_choice(page).get_by_role("tooltip").locator("visible=true")
    expect(tooltip).to_have_text("Not available: the API key is missing")
    tip, radio = tooltip.bounding_box(), _ai_choice(page).get_by_role("radio").first.bounding_box()
    assert tip["y"] + tip["height"] <= radio["y"], (tip, radio)


@when(parsers.parse('I ask "{question}"'))
def ask(page, question):
    assistant = _assistant(page)
    # the turns replied to: the one being replied to is busy until its reply is done
    turns = assistant.get_by_role("list", name="Conversation").locator('li.turn:not([aria-busy="true"])')
    before = turns.count()
    assistant.get_by_role("textbox", name="Ask the assistant").fill(question)
    assistant.get_by_role("button", name="Ask", exact=True).click()
    # the AI may take minutes on a local model
    expect(turns).to_have_count(before + 1, timeout=600_000)


def _cites(reply, title: str) -> None:
    reply.get_by_text(re.compile(r"^From \d+ sections?$")).click()
    expect(reply.get_by_role("listitem").filter(has_text=title)).to_be_visible()


@then(parsers.parse('I see an answer that cites "{title}"'))
def see_answer(page, title):
    answer = _assistant(page).get_by_role("region", name="Answer").last
    expect(answer.locator(".markdown")).not_to_be_empty()
    _cites(answer, title)


@then(parsers.parse('I see a summary drawn from "{title}"'))
def see_summary(page, title):
    summary = _assistant(page).get_by_role("region", name="Summary").last
    expect(summary.locator(".markdown")).not_to_be_empty()
    _cites(summary, title)


@when("I answer every question with its first choice")
def answer_first_choices(page):
    quiz = _assistant(page).get_by_role("region", name="Quiz").last
    for question in quiz.get_by_role("group").all():
        question.get_by_role("radio").first.check()
    quiz.get_by_role("button", name="Check my answers").click()


@then(parsers.parse("I see that I scored {score:d} out of {total:d}"))
def see_score(page, score, total):
    expect(page.get_by_role("status").filter(has_text="You scored")).to_have_text(f"You scored {score} out of {total}")


def _deck(page):
    # the assistant's, or the one beside the text
    return page.get_by_role("region", name="Flashcards").last


# flashcards of the sections ticked (features/ui_reviews.feature)


def _flashcards_panel(page: Page):
    return page.get_by_role("complementary", name="Make flashcards")


@when(parsers.parse('I choose "Flashcards" among the material\'s actions'))
def choose_flashcards_action(page):
    page.get_by_role("group", name="Material actions").get_by_role("button", name="Flashcards").click()


@then(parsers.parse('the sections ticked for flashcards are "{titles}"'))
def sections_ticked(page, titles):
    sections = _flashcards_panel(page).get_by_role("group", name="Sections")
    expect(sections.get_by_role("checkbox").first).to_be_visible()
    ticked = sections.get_by_role("checkbox", checked=True)
    expect(ticked).to_have_count(len(titles.split(", ")))
    for title in titles.split(", "):
        expect(sections.get_by_role("checkbox", name=title, exact=True)).to_be_checked()


@when(parsers.parse('I tick "{title}" for flashcards'))
def tick_for_flashcards(page, title):
    _flashcards_panel(page).get_by_role("checkbox", name=title, exact=True).check()


@when(parsers.parse("I make {count:d} flashcards of the sections ticked"))
def make_flashcards(page, count):
    panel = _flashcards_panel(page)
    panel.get_by_label("Cards", exact=True).fill(str(count))
    panel.get_by_role("button", name="Make flashcards").click()


@then(parsers.parse("I see a deck of {count:d} flashcards beside the text"))
def see_deck_beside(page, count):
    deck = _flashcards_panel(page).get_by_role("region", name="Flashcards")
    expect(deck.get_by_role("listitem", name=re.compile(r"^Card \d+$"))).to_have_count(count)


@then(parsers.parse("I see a deck of {count:d} flashcards"))
def see_deck(page, count):
    expect(_deck(page).get_by_role("listitem", name=re.compile(r"^Card \d+$"))).to_have_count(count)


@then("the assistant tells me to make them with the Flashcards button")
def told_flashcards_button(page):
    expect(_assistant(page).locator("li.turn").last).to_contain_text("use the Flashcards button above the text")
    expect(_assistant(page).get_by_role("region", name="Flashcards")).to_have_count(0)


@when("I turn over its first card")
def turn_over_first_card(page):
    _deck(page).get_by_role("listitem", name="Card 1").get_by_role("button", name="Show the answer").click()


@then("I see the answer of its first card")
def see_first_answer(page):
    card = _deck(page).get_by_role("listitem", name="Card 1")
    expect(card.get_by_label("Its answer")).not_to_be_empty()
    expect(card.get_by_role("button", name="Hide the answer")).to_be_visible()


def _reviews_status(page):
    return page.get_by_role("region", name="Reviews").get_by_role("status")


@then(parsers.re(r"I see that (?P<count>\d+) cards? (?:is|are) due$"))
def see_cards_due(page, count):
    expect(_reviews_status(page)).to_have_text(f"{count} card{'' if count == '1' else 's'} due")


def _cards_due(page):
    return page.get_by_role("navigation", name="Cards")


@when(parsers.parse('I choose to review "{what}"'))
def choose_what_to_review(page, what):
    _cards_due(page).get_by_role("link", name=re.compile(f"^{re.escape(what)}")).click()


@then("I see the cards:")
def see_the_cards(page, datatable):
    _, *wanted = datatable
    links = _cards_due(page).get_by_role("link")
    expect(links).to_have_count(len(wanted))
    for i, (what, cards) in enumerate(wanted):
        expect(links.nth(i)).to_contain_text(what)
        expect(links.nth(i)).to_contain_text(cards)


@then("I am shown nothing but the subjects")
def nothing_but_the_subjects(page):
    reviews = page.get_by_role("region", name="Reviews")
    expect(reviews.get_by_role("article", name="Card")).to_have_count(0)
    expect(reviews.get_by_role("status")).to_have_count(0)
    expect(_review_history(page)).to_have_count(0)
    expect(reviews.get_by_role("link")).to_have_count(_cards_due(page).get_by_role("link").count())


@when("I go back to the subjects")
def back_to_subjects(page):
    page.get_by_role("link", name="Subjects").click()


@then("I am shown no card until I choose what to review")
def no_card_shown(page):
    expect(page.get_by_role("article", name="Card")).to_have_count(0)


@then(parsers.parse('the card shown is from "{source}"'))
def card_from(page, source):
    expect(page.get_by_role("article", name="Card")).to_contain_text(source)


@then("I am told there is nothing left to review here")
def nothing_left_here(page):
    expect(_reviews_status(page)).to_contain_text("Nothing left to review here.")


@when("I go back to the sections")
def back_to_sections(page):
    page.get_by_role("link", name="Sections").click()


@when(parsers.parse('I show the answer and remembered it "{remembered}"'))
def show_and_remember(page, remembered):
    card = page.get_by_role("article", name="Card")
    card.get_by_role("button", name="Show the answer").click()
    expect(card.get_by_label("Its answer")).not_to_be_empty()
    card.get_by_role("group", name="How well did you remember it?").get_by_role("button", name=remembered).click()


@then("I am told there is nothing left to review here, and when the next card is due")
def nothing_to_review_until(page):
    expect(_reviews_status(page)).to_contain_text("Nothing left to review here. The next card is due")
    expect(page.get_by_role("article", name="Card")).to_have_count(0)


def _review_history(page):
    return page.get_by_role("region", name="History", exact=True)


@then("my history shows:")
def history_shows(page, datatable):
    rows = _review_history(page).get_by_role("row")
    header, *wanted = datatable
    expect(rows).to_have_count(len(wanted) + 1)
    columns = {name: i for i, name in enumerate(header)}
    for i, row in enumerate(wanted, start=1):
        expect(rows.nth(i).get_by_role("cell", name=row[columns["remembered"]], exact=True)).to_be_visible()
        expect(rows.nth(i).get_by_role("cell", name=row[columns["due again in"]], exact=True)).to_be_visible()


@then(parsers.re(r"my history shows (?P<count>\d+) cards? not reviewed yet$"))
def history_shows_not_reviewed(page, count):
    expect(_review_history(page).get_by_role("row").filter(has_text="Not reviewed yet")).to_have_count(int(count))


@then(parsers.parse('my history has "{subjects}"'))
def history_has_subjects(page, subjects):
    expect(_review_history(page).get_by_role("heading", level=4)).to_have_text(
        [subject.strip() for subject in subjects.split(",")]
    )


@then("I am told there is nothing to review now")
def nothing_to_review(page):
    expect(_reviews_status(page)).to_have_text("Nothing to review now.")


@then(parsers.parse('I see the buttons "{buttons}" together'))
def see_buttons_together(page, buttons):
    actions = page.get_by_role("group", name="Material actions")
    expect(actions.get_by_role("button")).to_have_text([button.strip() for button in buttons.split(",")])


@then(parsers.parse('I see no "{first}" or "{second}" button'))
def see_no_buttons(page, first, second):
    for name in (first, second):
        expect(page.get_by_role("button", name=name)).to_have_count(0)


# courses and topics


@then("I am offered to create a new course")
def offered_to_create(page):
    expect(page.get_by_role("button", name="Create new course")).to_be_visible()


# the name in quotes only: "I am in the course "…" at the topic …" is a step of its own
@then(parsers.re(r'I am (?:back )?in the course "(?P<course>[^"]+)"$'))
def in_course(page, course):
    expect(page.get_by_role("heading", name=course, level=2)).to_be_visible()


@when(parsers.parse('I move the topic "{topic}" {direction}'))
def move_topic(page, topic, direction):
    page.get_by_role("button", name=f"Move {topic} {direction}").click()


@then(parsers.parse('the topics of "{subject}" are shown in the order "{topics}"'))
def topics_shown_in_order(page, context, subject, topics):
    open_subject_page(page, subject)
    order = [topic.strip() for topic in topics.split(",")]
    expect(page.get_by_role("region", name=subject, exact=True).get_by_role("heading", level=4)).to_have_text(order)
    context["topic order"] = (subject, order)


@then("they are still in that order when I open the subject again")
def still_in_order(page, context):
    subject, order = context["topic order"]
    page.reload()
    expect(page.get_by_role("region", name=subject, exact=True).get_by_role("heading", level=4)).to_have_text(order)


@then("I am not offered to move topics")
def not_offered_to_move(page):
    expect(page.get_by_role("main").get_by_role("heading", level=4).first).to_be_visible()
    expect(page.get_by_role("button", name=re.compile(r"^Move .* (up|down)$"))).to_have_count(0)


@when("I delete the course, and confirm it")
def delete_course_confirmed(page):
    page.get_by_role("button", name="Delete course").click()
    page.get_by_role("alertdialog", name="Delete this course").get_by_role(
        "button", name=re.compile("^Yes, delete ")
    ).click()


@when("I delete the course, but cancel")
def delete_course_cancelled(page):
    page.get_by_role("button", name="Delete course").click()
    page.get_by_role("alertdialog", name="Delete this course").get_by_role("button", name="Cancel").click()
    expect(page.get_by_role("alertdialog")).to_have_count(0)


@then("I am in my courses")
def in_my_courses(page):
    expect(page.get_by_role("heading", name="My courses", level=2)).to_be_visible()


@then("I am not offered to delete the course")
def not_offered_to_delete(page):
    # an owner who didn't create the course still manages its material
    expect(page.get_by_role("link", name="Add material", exact=True)).to_be_visible()
    expect(page.get_by_role("button", name="Delete course")).to_have_count(0)


@then("I see that it has no material yet")
def no_material_yet(page):
    expect(page.get_by_text("This course has no material yet.")).to_be_visible()


@when("I go to my courses")
def go_to_my_courses(page):
    go_to_courses(page)


@then(parsers.parse('I see the courses "{courses}"'))
def see_courses_listed(page, courses):
    cards = page.get_by_role("list", name="Courses").get_by_role("link")
    expect(cards.locator("strong")).to_have_text([course.strip() for course in courses.split(",")])


@when(parsers.parse('I add "{filename}" to the subject "{subject}", topic "{topic}"'))
def add_to_subject_topic(page, filename, subject, topic):
    page.get_by_role("link", name="Add material", exact=True).click()
    upload_on_add_page(page, filename, subject, topic)


def _add_form(page: Page):
    return page.get_by_role("form", name=re.compile("^Upload to "))


@when(parsers.re(r'on the Add material page I fill in the subject "(?P<subject>[^"]+)"$'))
def fill_in_subject_on_add_page(page, subject):
    page.get_by_role("link", name="Add material", exact=True).click()
    expect(page.get_by_role("heading", name=re.compile("^Add material"), level=2)).to_be_visible()
    _add_form(page).get_by_label("Subject").fill(subject)


@when(parsers.re(r'I fill in the topic "(?P<topic>[^"]+)"$'))
def fill_in_topic_on_add_page(page, topic):
    _add_form(page).get_by_label("Topic").fill(topic)


@when(parsers.re(r'I choose the file "(?P<filename>[^"]+)"$'))
def choose_file_on_add_page(page, filename):
    _add_form(page).get_by_label("File").set_input_files(
        {"name": filename, "mimeType": "text/plain", "buffer": b"Notes."}
    )


@then(parsers.re(r'its button says "(?P<label>[^"]+)"$'))
def add_button_says(page, label):
    expect(_add_form(page).locator('button[type="submit"]')).to_have_text(label)


@when("I press it")
def press_add_button(page):
    _add_form(page).locator('button[type="submit"]').click()


@then(parsers.re(r'I am told the subject "(?P<subject>[^"]+)" is created, and can add a topic to it$'))
def told_subject_created(page, subject):
    form = _add_form(page)
    expect(form.get_by_role("status")).to_have_text(f"Created the subject {subject}. Fill in a topic to add one to it.")
    # the subject stays, for the topic
    expect(form.get_by_label("Subject")).to_have_value(subject)


@then("I am told to fill in the topic the file goes in")
def told_to_fill_in_topic(page):
    expect(_add_form(page).get_by_role("alert")).to_have_text("Fill in the topic the file goes in")


@then("I see that the topic has no material yet")
def topic_has_no_material(page):
    expect(page.get_by_role("main").get_by_text("No material yet", exact=True)).to_be_visible()


def _open_topic_named(page: Page, students, topic: str) -> None:
    """the page of the topic, from the course page or a subject's, whatever its subject"""
    if _page_title(page).endswith(f" › {topic}"):
        return
    # the course shown, by its id in the address, and the subject it has a topic of that name in
    course_id = unquote(re.search(r"#/courses/([^/?]+)", page.url).group(1))
    courses = students.client.get("/api/courses", headers=students.headers()).json()
    course = next(c["name"] for c in courses if c["id"] == course_id)
    topics = students.client.get(f"/api/courses/{course}/topics", headers=students.headers()).json()
    open_topic_page(page, next(t["subject_name"] for t in topics if t["name"] == topic), topic)


@when(parsers.parse('I add "{filename}" to this topic'))
def add_to_this_topic(page, filename):
    page.get_by_role("link", name=re.compile("^Add material to ")).click()
    # the topic is filled in already
    upload_on_add_page(page, filename, None, None)
    expect(page.get_by_role("list", name="Materials").get_by_text(filename, exact=True)).to_be_visible()


@then(parsers.parse('I still see the topic "{subject}" › "{topic}", with no material'))
def topic_without_material(page, subject, topic):
    expect(_topic(page, subject, topic).get_by_label(f"Status of {topic}")).to_have_text("no material")


@when(parsers.re(r'I create the topic "(?P<topic>[^"]+)" in the subject "(?P<subject>[^"]+)"$'))
def create_topic_in_browser(page, topic, subject):
    page.get_by_role("button", name="New topic").click()
    form = page.get_by_role("form", name="New topic")
    form.get_by_label("Subject").fill(subject)
    form.get_by_label("Topic").fill(topic)
    form.get_by_role("button", name="Create topic").click()


@when(parsers.parse('I add the topic "{topic}" to the subject "{subject}"'))
def add_topic_to_subject(page, topic, subject):
    open_subject_page(page, subject)
    page.get_by_role("button", name=f"Add a topic to {subject}").click()
    form = page.get_by_role("form", name=f"New topic in {subject}")
    # the subject is the one the topic is added to, not asked again
    expect(form.get_by_label("Subject")).to_have_count(0)
    form.get_by_label("Topic").fill(topic)
    form.get_by_role("button", name="Create topic").click()


@when(parsers.re(r'I create the subject "(?P<name>[^"]+)"$'))
def create_subject_in_browser(page, name):
    page.get_by_role("button", name="New subject").click()
    form = page.get_by_role("form", name="New subject")
    form.get_by_label("Subject").fill(name)
    form.get_by_role("button", name="Create subject").click()
    expect(form).to_have_count(0)


@when(parsers.re(r'I create the subject "(?P<name>[^"]+)" with the tool "(?P<tool>[^"]+)"$'))
def create_subject_with_tool(page, name, tool):
    page.get_by_role("button", name="New subject").click()
    form = page.get_by_role("form", name="New subject")
    form.get_by_label("Subject").fill(name)
    form.get_by_role("group", name="Tools").get_by_role("checkbox", name=tool).check()
    form.get_by_role("button", name="Create subject").click()
    expect(form).to_have_count(0)


@then(parsers.re(r'I see the subject "(?P<subject>[^"]+)" with no topics yet$'))
def see_subject_without_topics(page, subject):
    expect(page.locator("#subject-title")).to_have_text(subject)
    expect(page.get_by_role("main").get_by_text("No topics yet")).to_be_visible()
    expect(page.get_by_role("main").get_by_role("heading", level=4)).to_have_count(0)


@then(parsers.re(r'the subject offers (?P<actions>"[^"]+"(?:, "[^"]+")* and "[^"]+")$'))
def subject_offers(page, actions):
    expect(page.locator("#subject-title")).to_be_visible()
    expect(page.locator("header.page-header").get_by_role("button")).to_have_text(re.findall(r'"([^"]+)"', actions))


@when(parsers.re(r'I delete the subject "(?P<subject>[^"]+)"$'))
def delete_subject_in_browser(page, subject):
    page.get_by_role("button", name=f"Delete {subject}", exact=True).click()
    # back on the course page
    expect(page.locator("#course-title")).to_be_visible()


@then(parsers.re(r'the subject "(?P<subject>[^"]+)", which has topics, does not offer "(?P<action>[^"]+)"$'))
def subject_does_not_offer(page, subject, action):
    expect(page.locator("#subject-title")).to_have_text(subject)
    expect(page.get_by_role("main").get_by_role("heading", level=4).first).to_be_visible()
    expect(page.locator("header.page-header").get_by_role("button", name=action)).to_have_count(0)


def _rename(page, name: str, new_name: str, cancel: bool = False, label: str = "Name") -> None:
    page.get_by_role("button", name=f"Rename {name}", exact=True).click()
    form = page.get_by_role("form", name=f"Rename {name}")
    form.get_by_label(label).fill(new_name)
    form.get_by_role("button", name="Cancel" if cancel else "Rename").click()
    expect(form).to_have_count(0)


@when(parsers.re(r'I rename the (?:topic|subject) "(?P<name>[^"]+)" to "(?P<new_name>[^"]+)"$'))
def rename_in_browser(page, name, new_name):
    _rename(page, name, new_name)


@when(parsers.re(r'I start renaming the topic "(?P<name>[^"]+)" to "(?P<new_name>[^"]+)", but cancel$'))
def rename_cancelled(page, name, new_name):
    _rename(page, name, new_name, cancel=True)


def change_title_in_browser(page, title: str, new_title: str) -> None:
    _rename(page, title, new_title, label="Title")


@then("I am not offered to change the course's title")
def not_offered_to_change_title(page):
    title = page.get_by_role("main").get_by_role("heading", level=2).first
    expect(title).to_be_visible()
    expect(page.get_by_role("button", name=f"Rename {title.inner_text()}", exact=True)).to_have_count(0)


@then("I am not offered to rename the topic")
def not_offered_to_rename_topic(page):
    expect(page.get_by_role("main").get_by_role("heading", level=2).first).to_be_visible()
    expect(page.get_by_role("button", name=re.compile("^Rename "))).to_have_count(0)


@then("I am not offered to rename subjects or topics")
def not_offered_to_rename(page):
    expect(page.get_by_role("main").get_by_role("heading", level=4).first).to_be_visible()
    expect(page.get_by_role("button", name=re.compile("^Rename "))).to_have_count(0)


@then("I am not offered to create a topic")
def not_offered_to_create_topic(page):
    course = page.get_by_role("main")
    expect(course.get_by_role("heading", level=3).first).to_be_visible()
    expect(course.get_by_role("button", name="New topic")).to_have_count(0)
    expect(course.get_by_role("button", name=re.compile("^Add a topic to "))).to_have_count(0)


@when("I edit its text to:")
def edit_text_in_browser(page, docstring):
    page.get_by_role("button", name="Edit", exact=True).click()
    form = page.get_by_role("form", name="Edit material")
    form.get_by_label("Text").fill(docstring)
    form.get_by_role("button", name="Save").click()
    # once processed, the reader shows the material again
    expect(page.get_by_role("button", name="Edit", exact=True)).to_be_visible(timeout=120_000)


# writing material


@when(parsers.parse('I write material in the topic "{topic}"'))
def write_material_in_topic(page, students, topic):
    _open_topic_named(page, students, topic)
    page.get_by_role("link", name=f"Write material in {topic}").click()
    expect(page.get_by_role("form", name="Write material")).to_be_visible()


@when(parsers.parse('I name it "{name}"'))
def name_it(page, name):
    page.get_by_role("form", name="Write material").get_by_label("Name").fill(name)


@when("I type:")
def type_text(page, context, docstring):
    page.get_by_role("form", name="Write material").get_by_label("Text").fill(docstring)
    context["typed"] = docstring


@when("I save it")
def save_it(page):
    page.get_by_role("form", name="Write material").get_by_role("button", name="Save").click()


@when("I preview it")
def preview_it(page):
    page.get_by_role("tab", name="Preview").click()


@when("I go back to writing")
def back_to_writing(page):
    page.get_by_role("tab", name="Write").click()


@then("the text I typed is still there")
def typed_text_still_there(page, context):
    expect(page.get_by_role("form", name="Write material").get_by_label("Text")).to_have_value(context["typed"])


@when(parsers.parse('I put the cursor after "{words}"'))
def put_cursor_after(page, words):
    page.get_by_role("form", name="Write material").get_by_label("Text").evaluate(
        """(textarea, words) => {
          const at = textarea.value.indexOf(words) + words.length
          textarea.focus()
          textarea.setSelectionRange(at, at)
        }""",
        words,
    )


@when(parsers.re(r"I add a table of (?P<columns>\d+) columns? and (?P<rows>\d+) rows?"))
def add_table(page, columns, rows):
    page.get_by_role("button", name="Add table").click()
    group = page.get_by_role("group", name="Add a table")
    group.get_by_label("Columns").select_option(columns)
    group.get_by_label("Rows").select_option(rows)
    group.get_by_role("button", name="Insert").click()
    expect(group).to_have_count(0)


@when(parsers.parse('I type "{words}" over what is selected'))
def type_over_selection(page, words):
    page.keyboard.type(words)


@then("the text is:")
def text_is(page, docstring):
    text = page.get_by_role("form", name="Write material").get_by_label("Text")
    expect(text).to_have_value(docstring)


@then(parsers.re(r"the table has (?P<rows>\d+) rows? below its headings"))
def table_has_rows(page, rows):
    table = _section_text(page).get_by_role("table")
    expect(table.locator("tbody").get_by_role("row")).to_have_count(int(rows))


@when("I cancel, but choose to keep writing")
def cancel_but_keep_writing(page):
    form = page.get_by_role("form", name="Write material")
    form.get_by_role("button", name="Cancel").click()
    page.get_by_role("alertdialog", name="Leave without saving").get_by_role("button", name="Keep writing").click()
    expect(page.get_by_role("alertdialog")).to_have_count(0)


@then("I am not offered to write material")
def not_offered_to_write(page):
    expect(page.get_by_role("main").get_by_role("heading", name="Materials", level=3)).to_be_visible()
    expect(page.get_by_role("link", name=re.compile("^Write material"))).to_have_count(0)


# images


def _png_file(name: str) -> dict:
    from tests.images import make_png

    return {"name": name, "mimeType": "image/png", "buffer": make_png()}


@given(parsers.parse('I have the file "{filename}" with the content:'))
def have_file(context, filename, docstring):
    context.setdefault("files", {})[filename] = docstring


@when(parsers.parse('I add "{filename}" and the image "{image}" to the topic "{topic}"'))
def add_markdown_with_image(page, students, context, filename, image, topic):
    _open_topic_named(page, students, topic)
    page.get_by_role("link", name=f"Add material to {topic}").click()
    form = page.get_by_role("form", name=re.compile("^Upload to "))
    content = context["files"][filename].encode()
    form.get_by_label("File").set_input_files({"name": filename, "mimeType": "text/markdown", "buffer": content})
    form.get_by_label("Images").set_input_files(_png_file(image))
    form.get_by_role("button", name="Upload").click()
    expect(page.get_by_role("heading", name=re.compile("^Add material"), level=2)).to_have_count(0)


@when(parsers.parse('I make lessons from "{filename}"'))
def make_lessons_in_browser(page, context, filename):
    page.get_by_role("button", name=re.compile(" from a document$")).click()
    form = page.get_by_role("form", name=re.compile("^Make lessons in "))
    content = context["files"][filename]
    content = content.encode() if isinstance(content, str) else content
    form.get_by_label("PDF, EPUB or Markdown file").set_input_files(
        {"name": filename, "mimeType": "application/octet-stream", "buffer": content}
    )
    form.get_by_role("button", name="Make lessons").click()


@given(parsers.parse('I have the PDF "{filename}" with the pages:'))
def have_pdf(context, filename, datatable):
    header, *rows = datatable
    pages = [dict(zip(header, row, strict=True)) for row in rows]
    outline = [(p["outline"], int(p["level"]), int(p["page"])) for p in pages if p["outline"]]
    context.setdefault("files", {})[filename] = make_pdf([p["text"] for p in pages], outline=outline)


@when("I download its original")
def download_original_in_browser(page, context):
    with page.expect_download() as download:
        page.get_by_role("button", name="Download original").click()
    context["download"] = download.value


@then(parsers.parse('I get "{filename}", the file I made the lessons from'))
def got_original_in_browser(context, filename):
    download = context["download"]
    assert download.suggested_filename == filename
    with open(download.path(), "rb") as saved:
        assert saved.read() == context["files"][filename]


def _original(page, filename: str):
    return page.get_by_role("list", name="Originals").get_by_role("listitem", name=filename, exact=True)


@then(parsers.parse('I see the original "{filename}", made into {count:d} lessons, hidden'))
def see_original_hidden(page, filename, count):
    original = _original(page, filename)
    expect(original).to_contain_text(f"made into {count} lessons")
    expect(original.get_by_role("button", name=f"Show {filename}")).to_have_attribute("aria-expanded", "false")
    expect(page.locator(f'iframe[title="{filename}"]')).to_have_count(0)


@when(parsers.re(r'I (?P<action>show|hide) the original "(?P<filename>[^"]+)"$'))
def show_or_hide_original(page, action, filename):
    _original(page, filename).get_by_role("button", name=f"{action.capitalize()} {filename}").click()


@then(parsers.parse('I see "{filename}" on the page'))
def see_original_shown(page, filename):
    view = page.locator(f'iframe[title="{filename}"]')
    expect(view).to_be_visible()
    expect(view).to_have_attribute("src", re.compile(r"/file\?.*inline=true"))
    expect(_original(page, filename).get_by_role("button", name=f"Hide {filename}")).to_have_attribute(
        "aria-expanded", "true"
    )


@when(parsers.parse('I download the original "{filename}" from the subject\'s page'))
def download_original_from_subject(page, context, filename):
    with page.expect_download() as download:
        _original(page, filename).get_by_role("button", name=f"Download {filename}").click()
    context["download"] = download.value


@then(parsers.parse("I am told {count:d} lessons were made"))
def told_lessons_made(page, count):
    expect(page.get_by_role("status").filter(has_text="Made ")).to_have_text(f"Made {count} lessons.")


@then("I see that lessons are made only from a PDF, an EPUB or a Markdown file")
def see_which_documents(page):
    form = page.get_by_role("form", name=re.compile("^Make lessons in "))
    expect(form.get_by_role("alert")).to_contain_text("make lessons from a PDF, an EPUB or a Markdown file")


@then(parsers.parse('I see the image "{alt}"'))
def see_image(page, alt):
    image = page.get_by_role("main").get_by_role("img", name=alt, exact=True)
    expect(image).to_be_visible()
    # shown, not just in the page: the browser has its pixels
    page.wait_for_function("image => image.complete && image.naturalWidth > 0", arg=image.element_handle())


def _animation(page: Page):
    return page.get_by_role("main").get_by_role("group", name=re.compile("^Animation: "))


def _drawing(page: Page, script: str):
    """what the script says of the animation's SVG, in its frame; the frame is the page's own, though it runs nothing"""
    return (
        _animation(page)
        .locator("iframe")
        .evaluate(f"frame => (svg => {script})(frame.contentDocument.querySelector('svg'))")
    )


@then(parsers.parse('I see the animation "{alt}", playing'))
def see_animation_playing(page, alt):
    animation = page.get_by_role("main").get_by_role("group", name=f"Animation: {alt}", exact=True)
    expect(animation.locator("iframe")).to_have_attribute("title", alt)
    expect(animation.get_by_role("button", name="Pause")).to_be_visible()
    expect(animation.get_by_role("slider", name="Moment of the animation")).to_be_visible()
    assert not _drawing(page, "svg.animationsPaused()")


@then("nothing in it can run")
def animation_runs_nothing(page):
    # sandboxed without scripts, and loading nothing besides itself
    expect(_animation(page).locator("iframe")).to_have_attribute("sandbox", "allow-same-origin")
    policy = (
        _animation(page)
        .locator("iframe")
        .evaluate("frame => frame.contentDocument.querySelector('meta[http-equiv=Content-Security-Policy]').content")
    )
    assert "default-src 'none'" in policy, policy


@when("I pause the animation")
def pause_animation(page):
    _animation(page).get_by_role("button", name="Pause").click()


@when(parsers.parse("I move the animation to {seconds:g} seconds"))
def move_animation(page, seconds):
    # with the keyboard, as a student can: to its start, then a step of 0.1 s at a time
    slider = _animation(page).get_by_role("slider", name="Moment of the animation")
    slider.focus()
    slider.press("Home")
    for _ in range(round(seconds * 10)):
        slider.press("ArrowRight")


@then(parsers.parse("the animation is at {seconds:g} seconds, paused"))
def animation_at(page, seconds):
    animation = _animation(page)
    expect(animation.get_by_role("button", name="Play")).to_be_visible()
    expect(animation.get_by_role("slider", name="Moment of the animation")).to_have_value(f"{seconds:g}")
    assert _drawing(page, "svg.animationsPaused()")
    assert abs(_drawing(page, "svg.getCurrentTime()") - seconds) < 0.05


@when("I play the animation")
def play_animation(page):
    _animation(page).get_by_role("button", name="Play").click()


@then("the animation is playing")
def animation_playing(page):
    expect(_animation(page).get_by_role("button", name="Pause")).to_be_visible()
    assert not _drawing(page, "svg.animationsPaused()")
    started = _drawing(page, "svg.getCurrentTime()")
    page.wait_for_function(
        "([frame, started]) => frame.contentDocument.querySelector('svg').getCurrentTime() > started + 0.2",
        arg=[_animation(page).locator("iframe").element_handle(), started],
    )


@when(parsers.parse('I add the image "{name}" with the caption "{caption}"'))
def add_image_while_writing(page, name, caption):
    page.get_by_role("button", name="Add image").click()
    group = page.get_by_role("group", name="Add an image")
    group.get_by_label("Image").set_input_files(_png_file(name))
    group.get_by_label("Caption").fill(caption)
    group.get_by_role("button", name="Insert").click()


@then(parsers.parse('I see that the image "{path}" is missing'))
def see_missing_image(page, path):
    expect(page.get_by_role("group", name=f"Missing image {path}")).to_be_visible()


@when(parsers.parse('I add the missing image "{path}" from "{name}"'))
def add_missing_image(page, path, name):
    missing = page.get_by_role("group", name=f"Missing image {path}")
    expect(missing.get_by_role("button", name="Add the missing image")).to_be_visible()
    # the button opens the file picker; the file is given to its input
    missing.get_by_label(f"Image for {path}").set_input_files(_png_file(name))


@then("I am not offered to add it")
def not_offered_to_add_image(page):
    expect(page.get_by_role("button", name="Add the missing image")).to_have_count(0)


@when("I start editing it")
def start_editing(page):
    page.get_by_role("button", name="Edit", exact=True).click()
    expect(page.get_by_role("form", name="Edit material").get_by_label("Text")).to_be_visible()


@when("I save my changes")
def save_my_changes(page):
    page.get_by_role("form", name="Edit material").get_by_role("button", name="Save").click()
    # once processed and its images added, the reader shows the material again
    expect(page.get_by_role("button", name="Edit", exact=True)).to_be_visible(timeout=120_000)


@then("I am not offered to add an image")
def not_offered_an_image(page):
    expect(page.get_by_role("button", name="Add image")).to_have_count(0)


# references


@when(parsers.parse('I follow the reference "{label}"'))
def follow_reference(page, label):
    page.get_by_role("article", name="Section text").get_by_role("link", name=label, exact=True).click()


@then(parsers.re(r'I am reading "(?P<filename>[^"]+)" at the section "(?P<title>[^"]+)"'))
def reading_at_section(page, filename, title):
    expect(page.get_by_role("heading", name=filename, level=2)).to_be_visible()
    section = page.get_by_role("navigation", name="Sections").get_by_role("button", name=title, exact=True)
    expect(section).to_have_attribute("aria-current", "true")


@then(parsers.re(r'I am reading "(?P<filename>[^"]+)"$'))
def reading(page, filename):
    expect(page.get_by_role("heading", name=filename, level=2)).to_be_visible()


@then(parsers.parse('I see the reference "{label}" as broken'))
def see_broken_reference(page, label):
    text = page.get_by_role("article", name="Section text")
    expect(text.locator(".reference-broken", has_text=label)).to_be_visible()
    expect(text.get_by_role("link", name=label, exact=True)).to_have_count(0)


@when(
    parsers.re(
        r'I add a reference to the section "(?P<section>[^"]+)" of "(?P<material>[^"]+)" '
        r'in "(?P<subject>[^"]+)" › "(?P<topic>[^"]+)"'
    )
)
def add_reference(page, section, material, subject, topic):
    page.get_by_role("button", name="Add reference").click()
    group = page.get_by_role("group", name="Add a reference")
    group.get_by_label("Topic").select_option(label=f"{subject} › {topic}")
    group.get_by_label("Material").select_option(label=material)
    group.get_by_label("Section").select_option(label=section)
    group.get_by_role("button", name="Insert").click()


@then(parsers.parse('the text I typed ends with "{text}"'))
def typed_text_ends_with(page, text):
    typed = page.get_by_role("form", name="Write material").get_by_label("Text")
    expect(typed).to_have_value(re.compile(f"{re.escape(text)}$"))


@then(parsers.parse('I see the reference "{label}" as a link'))
def see_reference_link(page, label):
    expect(page.get_by_role("article", name="Preview").get_by_role("link", name=label, exact=True)).to_be_visible()


@then(parsers.parse('I am told the reference "{written}" is broken'))
def told_reference_broken(page, written):
    expect(page.get_by_role("status").filter(has_text=written)).to_contain_text("broken")


@then(parsers.parse('the topic "{topic}" is mentioned in "{material}"'))
def topic_mentioned_in(page, topic, material):
    mentions = page.get_by_label(f"Mentions of {topic}")
    expect(mentions.get_by_role("link", name=material, exact=True)).to_be_visible()


@when(parsers.parse('I open the mention "{material}"'))
def open_mention(page, material):
    page.locator(".mentions").get_by_role("link", name=material, exact=True).first.click()


@when("I open the help on references")
def open_reference_help(page):
    page.get_by_role("button", name="How references work").click()


@then("I see how to refer to a topic, a material and a section")
def see_reference_help(page):
    help = page.get_by_role("region", name="How references work")
    for written in (
        "[[numerical-methods/finite-elements]]",
        "[[numerical-methods/finite-elements/fem-notes.md]]",
        "[[numerical-methods/finite-elements/fem-notes.md#2 Assembly]]",
    ):
        expect(help.get_by_text(written, exact=True)).to_be_visible()


@then(parsers.parse('I see that a label follows a "{bar}"'))
def see_label_help(page, bar):
    help = page.get_by_role("region", name="How references work")
    expect(help.get_by_text("[[numerical-methods/finite-elements|the FEM topic]]", exact=True)).to_be_visible()
    expect(help).to_contain_text(f'A label follows a "{bar}"')


# topics


@when(parsers.parse('I open the topic "{topic}"'))
def open_topic(page, students, topic):
    _open_topic_named(page, students, topic)


@then(parsers.parse('I am on the topic "{subject}" › "{topic}"'))
def on_topic(page, subject, topic):
    expect(page.get_by_role("heading", name=f"{subject} › {topic}", level=2)).to_be_visible()


@then(parsers.parse('I see its materials "{filenames}"'))
def see_its_materials(page, filenames):
    materials = page.get_by_role("list", name="Materials").locator(".filename")
    expect(materials).to_have_text([filename.strip() for filename in filenames.split(",")])


@when("I go back")
def go_back(page):
    page.get_by_role("button", name="← Back").click()


@when("I go back to the course")
def go_back_to_course(page):
    page.get_by_role("link", name=re.compile("^← Back to ")).click()
    expect(page.locator("#course-title")).to_be_visible()


@when("I go back to the subject")
def go_back_to_subject(page):
    page.get_by_role("link", name=re.compile("^← Back to ")).click()
    expect(page.locator("#subject-title")).to_be_visible()


@when(parsers.re(r'I open the subject "(?P<subject>[^"]+)"$'))
def open_subject(page, subject):
    open_subject_page(page, subject)


@then(parsers.re(r'I am on the subject "(?P<subject>[^"]+)"$'))
def on_subject(page, subject):
    expect(page.locator("#subject-title")).to_have_text(subject)


@then(parsers.re(r'I do not see "(?P<first>[^"]+)" or "(?P<second>[^"]+)" on the course page$'))
def not_on_course_page(page, first, second):
    expect(page.locator("#course-title")).to_be_visible()
    expect(page.get_by_role("list", name="Subjects")).to_be_visible()
    for name in (first, second):
        expect(page.get_by_role("main").get_by_text(name)).to_have_count(0)


@then(parsers.re(r'I do not see "(?P<first>[^"]+)" or "(?P<second>[^"]+)" on the subject\'s page$'))
def not_on_subject_page(page, first, second):
    expect(page.get_by_role("main").get_by_role("heading", level=4).first).to_be_visible()
    for filename in (first, second):
        expect(page.get_by_role("main").get_by_text(filename)).to_have_count(0)


def _subject_actions(page) -> list[list[str]]:
    """the buttons each subject on the course page offers"""
    subjects = page.get_by_role("list", name="Subjects").locator("section.subject")
    expect(subjects.first).to_be_visible()
    return [[b.inner_text() for b in subjects.nth(i).get_by_role("button").all()] for i in range(subjects.count())]


@then(parsers.re(r'each subject offers only "(?P<action>[^"]+)"$'))
def each_subject_offers_only(page, action):
    assert all(actions == [action] for actions in _subject_actions(page)), _subject_actions(page)


@then("each subject offers nothing")
def each_subject_offers_nothing(page):
    assert all(actions == [] for actions in _subject_actions(page)), _subject_actions(page)


@when(parsers.re(r'I rename the subject "(?P<name>[^"]+)" to "(?P<new_name>[^"]+)" on the course page$'))
def rename_subject_on_course_page(page, name, new_name):
    expect(page.locator("#course-title")).to_be_visible()
    _rename(page, name, new_name)


@then(
    "I am not offered to rename the subject, or add topics to it, only to download it, push it to my repository"
    " or check my understanding"
)
def not_offered_to_change_subject(page):
    header = page.locator("header.page-header")
    expect(page.locator("#subject-title")).to_be_visible()
    expect(header.get_by_role("button")).to_have_text(["Download as zip", "Repository", "Check understanding"])


@then(parsers.parse('I see the topics "{topics}" under "{subject}"'))
def see_topics(page, topics, subject):
    open_subject_page(page, subject)
    listed = page.get_by_role("list", name=f"Topics of {subject}").get_by_role("heading", level=4)
    expect(listed).to_have_text([topic.strip() for topic in topics.split(",")])


@then(parsers.parse('each topic offers only "{up}", "{down}", "{rename}" and "{remove}"'))
def topic_actions(page, up, down, rename, remove):
    topics = page.get_by_role("main").locator("section.topic")
    expect(topics.first).to_be_visible()
    for i in range(topics.count()):
        topic = topics.nth(i)
        name = topic.get_by_role("heading", level=4).inner_text()
        # the topic's name is its one link, which opens its page
        expect(topic.get_by_role("link")).to_have_text([name])
        # each button is labelled with what it does to the topic, e.g. "Move Finite elements up"
        labels = [button.get_attribute("aria-label") or "" for button in topic.get_by_role("button").all()]
        assert [label.replace(f" {name}", "") for label in labels] == [up, down, rename, remove], labels


@then("the topics show the statuses:")
def topic_statuses(page, datatable):
    header, *rows = datatable
    assert header == ["topic", "status"]
    for topic, status in rows:
        expect(page.get_by_label(f"Status of {topic}", exact=True)).to_have_text(status)


def _delete_topic(page, context, topic: str):
    page.get_by_role("button", name=f"Delete {topic}", exact=True).click()
    dialog = page.get_by_role("alertdialog", name=f"Delete the topic {topic}")
    expect(dialog).to_be_visible()
    context["asked"] = dialog.inner_text()
    return dialog


@when(parsers.parse('I delete the topic "{topic}", and confirm it'))
def delete_topic_confirmed(page, context, topic):
    _delete_topic(page, context, topic).get_by_role("button", name=f"Yes, delete {topic}").click()
    expect(page.get_by_role("main").get_by_role("heading", name=topic, level=4)).to_have_count(0)


@when(parsers.parse('I delete the topic "{topic}", but cancel'))
def delete_topic_cancelled(page, context, topic):
    _delete_topic(page, context, topic).get_by_role("button", name="Cancel").click()


@then(parsers.parse("I am told before that its {count:d} materials are deleted with it"))
def told_materials_deleted(context, count):
    assert f"its {count} materials" in context["asked"], context["asked"]


@then("I am not offered to move or delete topics")
def not_offered_to_move_or_delete(page):
    expect(page.get_by_role("main").get_by_role("heading", level=4).first).to_be_visible()
    expect(page.get_by_role("main").get_by_role("button", name=re.compile(r"^(Move|Delete) "))).to_have_count(0)


@then("I am not offered to add, write, move or delete material")
def not_offered_to_change_topic(page):
    expect(page.get_by_role("list", name="Materials")).to_be_visible()
    main = page.get_by_role("main")
    expect(main.get_by_role("link", name=re.compile("^(Add|Write) material"))).to_have_count(0)
    expect(main.get_by_role("button", name=re.compile("^(Delete|Move) "))).to_have_count(0)


# the order of a topic's material, and reading on


@when(parsers.parse('I move the material "{filename}" {direction}'))
def move_material(page, context, filename, direction):
    page.get_by_role("button", name=f"Move {filename} {direction}").click()


@then("they are still in that order when I open the topic again")
def materials_still_in_order(page):
    materials = page.get_by_role("list", name="Materials").locator(".filename")
    expect(materials.first).to_be_visible()
    order = materials.all_inner_texts()
    page.reload()
    expect(page.get_by_role("list", name="Materials").locator(".filename")).to_have_text(order)


def _reading_order(page):
    return page.get_by_role("navigation", name="Reading order")


def _neighbour(page, which: str):
    # "← Previous: …" or "Next: … →"
    return _reading_order(page).get_by_role("link", name=re.compile(f"^(← )?{which.capitalize()}:"))


@when(parsers.re(r"I go to the (?P<which>next|previous) topic$"))
def go_to_neighbour(page, which):
    _neighbour(page, which).click()


@then(parsers.re(r'the (?P<which>next|previous) topic is shown as "(?P<name>[^"]+)"$'))
def neighbour_shown_as(page, which, name):
    expect(_neighbour(page, which)).to_have_text(f"Next: {name} →" if which == "next" else f"← Previous: {name}")


@then(parsers.re(r"I am not offered a (?P<which>next|previous) topic$"))
def no_neighbour_offered(page, which):
    expect(_reading_order(page)).to_be_visible()
    expect(_neighbour(page, which)).to_have_count(0)


# generating


@when("I choose to generate material")
def choose_to_generate(page):
    page.get_by_role("link", name=re.compile("^Generate material")).click()
    expect(page.get_by_role("form", name="Generate material")).to_be_visible()


def _materials_menu(page):
    """the menu of materials to generate from, opened"""
    button = page.get_by_role("button", name=re.compile("^Materials"))
    if button.get_attribute("aria-expanded") != "true":
        button.click()
    return page.get_by_role("list", name="Materials to generate from")


@then(parsers.parse('the materials menu offers "{filenames}"'))
def materials_menu_offers(page, filenames):
    expect(_materials_menu(page).locator(".filename")).to_have_text([f.strip() for f in filenames.split(",")])


@then(parsers.parse('the materials menu says "{summary}"'))
def materials_menu_says(page, summary):
    expect(page.get_by_role("button", name=re.compile("^Materials"))).to_have_text(f"{summary} ▾")


@when(parsers.re(r'I tick "(?P<first>[^"]+)"(?: and "(?P<second>[^"]+)")?$'))
def tick(page, first, second):
    for filename in (first, second):
        if filename:
            _materials_menu(page).get_by_role("checkbox", name=f"Tick {filename}").check()


@when(parsers.parse('I untick "{filename}"'))
def untick(page, filename):
    _materials_menu(page).get_by_role("checkbox", name=f"Tick {filename}").uncheck()


@then(parsers.parse('"{first}" and "{second}" are ticked'))
def ticked(page, first, second):
    for filename in (first, second):
        expect(_materials_menu(page).get_by_role("checkbox", name=f"Tick {filename}")).to_be_checked()


@when(parsers.re(r'I generate "(?P<kind>[^"]+)" from them(?:, with the instructions "(?P<instructions>[^"]*)")?$'))
def generate_in_browser(page, kind, instructions):
    page.keyboard.press("Escape")
    form = page.get_by_role("form", name="Generate material")
    form.get_by_label("Kind").select_option(label=kind)
    if instructions:
        form.get_by_role("textbox", name="Instructions").fill(instructions)
    form.get_by_role("button", name="Generate", exact=True).click()
    expect(page.get_by_role("form", name="Write material")).to_be_visible(timeout=120_000)


@then(parsers.parse('the editor has the name "{name}"'))
def editor_named(page, name):
    expect(page.get_by_role("form", name="Write material").get_by_label("Name")).to_have_value(name)


@when(parsers.parse('I choose to save it in "{subject}" › "{topic}"'))
def choose_topic_to_save_in(page, subject, topic):
    page.get_by_role("form", name="Write material").get_by_label("Save in").select_option(label=f"{subject} › {topic}")


@when("I cancel, and choose to discard it")
def cancel_and_discard(page):
    page.get_by_role("form", name="Write material").get_by_role("button", name="Cancel").click()
    page.get_by_role("alertdialog", name="Leave without saving").get_by_role("button", name="Discard").click()


@when("I cancel generating")
def cancel_generating(page):
    page.get_by_role("form", name="Generate material").get_by_role("button", name="Cancel").click()


@then("I cannot generate until I tick a material")
def generate_needs_a_tick(page):
    generate = page.get_by_role("form", name="Generate material").get_by_role("button", name="Generate", exact=True)
    expect(generate).to_be_disabled()
    _materials_menu(page).get_by_role("checkbox", name="Tick fem-notes.md").check()
    expect(generate).to_be_enabled()


@then(parsers.parse('I cannot tick "{filename}"'))
def cannot_tick(page, filename):
    expect(_materials_menu(page).get_by_role("checkbox", name=f"Tick {filename}")).to_be_disabled()


@then("I am not offered to generate material")
def not_offered_to_generate(page):
    expect(page.get_by_role("list", name="Materials")).to_be_visible()
    expect(page.get_by_role("link", name=re.compile("^Generate material"))).to_have_count(0)


# the navigation bar


def _platform_status(page):
    return page.get_by_role("banner").locator(".brand").get_by_role("status")


@then("I see the platform's status next to the app's name")
def see_status_by_name(page):
    brand = page.get_by_role("banner").locator(".brand")
    expect(brand.get_by_role("heading", name="Qubit Notes")).to_be_visible()
    expect(brand.get_by_role("status")).to_be_visible()


@then("I see the app's logo beside its name in the bar")
def see_logo(page):
    name = page.get_by_role("banner").get_by_role("heading", name="Qubit Notes")
    expect(name).to_be_visible()
    mark = name.locator("svg.logo-mark")
    expect(mark).to_be_visible()
    # hidden from screen readers, which read the name
    expect(mark).to_have_attribute("aria-hidden", "true")


@then("the browser's tab shows the app's icon")
def tab_icon(page):
    icon = page.locator('link[rel="icon"]')
    expect(icon).to_have_attribute("href", "/favicon.svg")
    served = page.request.get("/favicon.svg")
    assert served.ok and "<svg" in served.text(), served.status


def _has_icon_first(item) -> None:
    """an icon before the item's words, hidden from screen readers, so its name stays its words"""
    icon = item.locator("svg.icon-svg").first
    expect(icon).to_have_attribute("aria-hidden", "true")
    assert item.evaluate("e => e.firstElementChild && e.firstElementChild.matches('svg.icon-svg')"), item


@then(parsers.re(r'each of "(?P<items>[^"]+)" in the menu has an icon before its words$'))
def menu_items_have_icons(page, items):
    menu = page.get_by_role("menu", name="Menu")
    for name in items.split(", "):
        _has_icon_first(menu.get_by_role("menuitem", name=name, exact=True))


@then(parsers.re(r'each of "(?P<items>[^"]+)" has an icon before its words$'))
def buttons_have_icons(page, items):
    for name in items.split(", "):
        item = page.get_by_role("button", name=name, exact=True).or_(page.get_by_role("link", name=name, exact=True))
        _has_icon_first(item.first)


@then(parsers.parse('I see "Signed in as {name}" at the top of the menu'))
def see_signed_in_in_menu(page, students, name):
    menu = page.get_by_role("menu", name="Menu")
    expect(menu.locator("> li").first).to_have_text(f"Signed in as {students.id(name)}")
    # only in the menu, not on the bar beside it
    expect(page.get_by_role("navigation", name="Session").get_by_text("Signed in as")).to_have_count(1)


@when(parsers.re(r'I open "(?P<name>New subject|New topic|Add topic)"$'))
def open_form(page, name):
    # "Add topic" says which subject it adds to: "Add a topic to Fluid Dynamics"
    label = re.compile("^Add a topic to ") if name == "Add topic" else re.compile(f"^{name}$")
    page.get_by_role("button", name=label).click()


@when(parsers.re(r'I close "(?P<name>[^"]+)" with its ✕$'))
def close_form(page, name):
    page.get_by_role("form", name=name).get_by_role("button", name="Close the form").click()


@then(parsers.re(r'I don\'t see "(?P<name>New subject|New topic[^"]*)"$'))
def form_closed(page, name):
    expect(page.get_by_role("form", name=name)).to_have_count(0)


@then(parsers.re(r'"(?P<name>← [^"]+)" looks like a button$'))
def looks_like_a_button(page, name):
    back = page.get_by_role("link", name=name)
    expect(back).to_have_class(re.compile(r"\bbutton\b"))
    expect(back).to_have_css("border-style", "solid")


@when("I open the menu")
def open_menu(page):
    page.get_by_role("button", name="Menu").click()


@when(parsers.parse('I open "{item}" in the menu'))
def open_in_menu(page, item):
    page.get_by_role("menu", name="Menu").get_by_role("menuitem", name=item, exact=True).click()


@then(parsers.re(r'it offers "(?P<items>[^"]+)" under "(?P<submenu>[^"]+)"$'))
def submenu_offers(page, items, submenu):
    expect(page.get_by_role("menu", name=submenu).get_by_role("menuitem")).to_have_text(
        [item.strip() for item in items.split(",")]
    )


@then(parsers.re(r'it offers "(?P<items>[^"]+)"$'))
def menu_offers(page, items):
    expect(page.get_by_role("menu", name="Menu").get_by_role("menuitem")).to_have_text(
        [item.strip() for item in items.split(",")]
    )


@when(parsers.parse('I choose "{item}" from the menu'))
def choose_menu_item(page, item):
    choose_from_menu(page, item)


@then("I see my courses")
def see_my_courses(page):
    expect(page.get_by_role("heading", name="My courses", level=2)).to_be_visible()


@then("I am asked who I am")
def asked_who_i_am(page):
    expect(page.get_by_label("Your name")).to_be_visible()


@then(parsers.parse('the platform\'s status says "{text}"'))
def platform_status_says(page, text):
    expect(_platform_status(page)).to_have_text(text)


@when("I open the platform's status")
def open_platform_status(page):
    page.get_by_role("banner").locator(".brand").get_by_role("button").click()


def _where_keys_are(page: Page):
    """where the app says what keys it is missing: the settings, if they are shown, else the platform's status"""
    if page.locator("#settings-title").count():
        return page.get_by_role("region", name="AI model")
    return page.get_by_role("dialog", name="The platform")


@then("I am told the app is missing a key")
def told_missing_a_key(page):
    expect(page.get_by_role("dialog", name="The platform")).to_contain_text("The app is missing a key.")


@then(parsers.re(r'I am not shown "(?P<text>[^"]+)"$'))
def not_shown(page, text):
    dialog = page.get_by_role("dialog", name="The platform")
    expect(dialog).to_be_visible()
    expect(dialog).not_to_contain_text(text)


@then(parsers.parse('I am not shown the setting "{setting}"'))
def not_shown_setting(page, setting):
    expect(_where_keys_are(page)).to_be_visible()
    expect(_where_keys_are(page)).not_to_contain_text(setting)


@when("I head to Settings from the platform's status")
def head_to_settings(page):
    page.get_by_role("dialog", name="The platform").get_by_role("link", name="Settings").click()


@then("I am told to ask an admin to give it")
def told_to_ask_admin(page):
    expect(page.get_by_role("dialog", name="The platform")).to_contain_text("Ask an admin")


@then("I am not offered to give it a key")
def not_offered_key(page):
    dialog = page.get_by_role("dialog", name="The platform")
    expect(dialog).to_be_visible()
    expect(dialog.get_by_role("button", name="Save")).to_have_count(0)


# settings


def _ai_model_section(page: Page):
    expect(page.locator("#settings-title")).to_be_visible()
    return page.get_by_role("region", name="AI model")


@then(parsers.re(r'I see the AI uses "(?P<model>[^"]+)" of "(?P<provider>[^"]+)"$'))
def see_ai_model(page, model, provider):
    expect(_ai_model_section(page)).to_contain_text(f"The AI uses {model} of {provider}.")


@when(parsers.re(r'I choose the provider "(?P<provider>[^"]+)" in the settings$'))
def choose_provider_in_settings(page, provider):
    _ai_model_section(page).locator("select").select_option(label=provider)


@then(parsers.re(r'the model is filled in as "(?P<model>[^"]+)"$'))
def model_filled_in(page, model):
    expect(_ai_model_section(page).get_by_label("Model", exact=True)).to_have_value(model)


@when(parsers.re(r'I choose the model "(?P<model>[^"]+)" in the settings, and save it$'))
def choose_model_in_settings(page, model):
    form = _ai_model_section(page).get_by_role("form", name="Choose the AI model")
    form.get_by_label("Model", exact=True).fill(model)
    form.get_by_role("button", name="Save").click()


@then(parsers.re(r'I am told the AI uses "(?P<model>[^"]+)" of "(?P<provider>[^"]+)" from now on$'))
def told_ai_model_chosen(page, model, provider):
    expect(_ai_model_section(page).get_by_role("status")).to_have_text(
        f"The AI uses {model} of {provider} from now on."
    )


def _keys(page: Page):
    expect(page.locator("#settings-title")).to_be_visible()
    return page.get_by_role("region", name="Keys")


def _key(page: Page, name: str):
    """the provider's row among the keys"""
    return _keys(page).get_by_role("listitem", name=f"{name} key")


@then(parsers.re(r"I am told the app has no (?P<name>.+) key yet$"))
def told_no_key_yet(page, name):
    expect(_ai_model_section(page)).to_contain_text(f"The app has no {name} key yet")


@then(parsers.re(r'I see the "(?P<name>[^"]+)" key is "(?P<state>[^"]+)"$'))
def see_key_state(page, name, state):
    expect(_key(page, name).locator(".badge")).to_have_text(state)


@when(parsers.re(r'I give the "(?P<name>[^"]+)" key "(?P<key>[^"]+)" in the settings$'))
def give_key_in_settings(page, name, key):
    form = _key(page, name).get_by_role("form", name=f"{name} key")
    form.get_by_label(f"{name} key").fill(key)
    form.get_by_role("button", name="Save").click()
    expect(_keys(page).get_by_role("status")).to_have_text(f"The {name} key is saved.")


@when(parsers.re(r'I replace the "(?P<name>[^"]+)" key with "(?P<key>[^"]+)" in the settings$'))
def replace_key_in_settings(page, name, key):
    _key(page, name).get_by_role("button", name="Replace").click()
    give_key_in_settings(page, name, key)


@when(parsers.re(r'I remove the "(?P<name>[^"]+)" key in the settings$'))
def remove_key_in_settings(page, name):
    _key(page, name).get_by_role("button", name="Remove").click()
    page.get_by_role("alertdialog", name=f"Remove the {name} key").get_by_role("button", name="Yes, remove it").click()


@then(parsers.re(r'I am told "(?P<text>[^"]+)"$'))
def told_in_settings(page, text):
    expect(_keys(page).get_by_role("status")).to_have_text(text)


@when("I come back to the settings")
def come_back_to_settings(page):
    page.reload()
    expect(_keys(page)).to_be_visible()


@then(parsers.re(r'I am not shown "(?P<text>[^"]+)" in the settings$'))
def not_shown_in_settings(page, text):
    expect(_keys(page)).to_be_visible()
    expect(page.locator("main")).not_to_contain_text(text)
    for field in page.locator("input").all():
        assert text not in (field.input_value() or ""), text


@then(parsers.re(r'the key of "(?P<provider>[^"]+)" is gone$'))
def key_gone(app, provider):
    assert provider not in app.state.platform.keys, app.state.platform.keys


@then(parsers.re(r'I am not offered to change the "(?P<name>[^"]+)" key$'))
def not_offered_to_change_key(page, name):
    row = _key(page, name)
    expect(row).to_be_visible()
    expect(row.locator("input")).to_have_count(0)
    expect(row.get_by_role("button")).to_have_count(0)


@then("I am offered no key")
def offered_no_key(page):
    expect(page.locator("#settings-title")).to_be_visible()
    expect(page.locator("input[type=password]")).to_have_count(0)
    expect(page.get_by_role("region", name="Keys")).to_have_count(0)


@then("I am not offered to change it")
def not_offered_to_change_model(page):
    section = _ai_model_section(page)
    expect(section).to_contain_text("Only the app's admins can change it.")
    expect(section.get_by_role("form")).to_have_count(0)


# my account


def _account(page: Page):
    expect(page.locator("#settings-title")).to_be_visible()
    return page.get_by_role("region", name="Account")


def _give_passwords(page: Page, current: str, new: str, again: str):
    form = _account(page).get_by_role("form", name="Change my password")
    form.get_by_label("Current password").fill(current)
    form.get_by_label("New password", exact=True).fill(new)
    form.get_by_label("New password again").fill(again)
    form.get_by_role("button", name="Change password").click()


@when(parsers.re(r'I change my password from "(?P<current>[^"]+)" to "(?P<new>[^"]+)" in my account$'))
def change_password_in_account(page, current, new):
    _give_passwords(page, current, new, new)


@when(parsers.re(r'I give my new password as "(?P<new>[^"]+)", then "(?P<again>[^"]+)"$'))
def give_new_passwords(page, cognito, students, new, again):
    _give_passwords(page, cognito.users[students.id(students.me)].password, new, again)


@then("I am told my password is changed")
def told_password_changed(page):
    expect(_account(page).get_by_role("status")).to_have_text("Your password is changed.")


@then("I am told the new passwords are not the same")
def told_passwords_differ(page):
    expect(_account(page).get_by_role("alert")).to_have_text("The new passwords are not the same.")


@then(parsers.re(r'I see my email is "(?P<email>[^"]+)"$'))
def see_email(page, email):
    expect(_account(page)).to_contain_text(f"Your email is {email}.")


@when(parsers.re(r'I change my email to "(?P<email>[^"]+)" in my account$'))
def change_email_in_account(page, email):
    form = _account(page).get_by_role("form", name="Change my email")
    form.get_by_label("New email").fill(email)
    form.get_by_role("button", name="Change email").click()
    expect(_account(page).get_by_role("form", name="Confirm my email")).to_contain_text(
        f"Enter the code sent to {email}."
    )


@when("I enter the code Cognito sent")
def enter_code(page, cognito, students):
    form = _account(page).get_by_role("form", name="Confirm my email")
    form.get_by_label("Code").fill(cognito.users[students.id(students.me)].code)
    form.get_by_role("button", name="Confirm").click()
    expect(_account(page).get_by_role("status")).to_have_text("Your email is changed.")


@then("I am told I sign in by name, with no email or password to change")
def told_sign_in_by_name(page):
    expect(_account(page)).to_contain_text("You sign in by name here, so there is no email or password to change.")


@then("I am not offered to change my email or password")
def not_offered_account_changes(page):
    expect(_account(page).get_by_role("form")).to_have_count(0)


@then("I am told of no error")
def told_of_no_error(page):
    expect(page.get_by_role("alert")).to_have_count(0)


# finishing material (features/finishing_material.feature)


def _finish_button(page):
    return page.get_by_role("button", name=re.compile("^(Mark as finished|✓ Finished)$"))


@then("I am offered to mark it as finished, below the material")
def offered_to_finish(page):
    button = _finish_button(page)
    expect(button).to_have_text("Mark as finished")
    expect(button).to_have_attribute("aria-pressed", "false")
    # under the material's text, not with "← Previous" and "Next →" under its title
    expect(_reading_order(page).get_by_role("button", name="Mark as finished")).to_have_count(0)
    text = page.get_by_role("article", name="Section text")
    last = text.locator("section").last
    assert button.bounding_box()["y"] >= last.bounding_box()["y"] + last.bounding_box()["height"]


@when(parsers.re(r"I mark it as (?P<how>finished|not finished)$"))
def mark_it(page, how):
    button = _finish_button(page)
    expect(button).to_have_attribute("aria-pressed", "false" if how == "finished" else "true")
    button.click()
    expect(button).to_have_attribute("aria-pressed", "true" if how == "finished" else "false")


@then("I see it is finished")
def see_it_finished(page):
    expect(_finish_button(page)).to_have_text("✓ Finished")


@then(parsers.re(r'I see my progress in the subject is (?P<percent>\d+)%, "(?P<text>[^"]+)"$'))
def see_subject_progress(page, percent, text):
    bar = page.get_by_role("progressbar", name=re.compile("^Your progress in "))
    expect(bar).to_have_attribute("aria-valuenow", percent)
    expect(page.locator(".subject-progress")).to_contain_text(f"{percent}% · {text}")


@then(parsers.re(r'I see the topic "(?P<topic>[^"]+)" is finished$'))
def see_topic_finished(page, topic):
    row = (
        page.get_by_role("list", name=re.compile("^Topics of "))
        .get_by_role("listitem")
        .filter(has=page.get_by_role("link", name=topic, exact=True))
    )
    expect(row.locator(".topic-finished")).to_have_text("✓ Finished")


# the app's colours, and on a phone (features/ui_navigation.feature, features/ui_phone.feature)

TEAL = "rgb(19, 78, 94)"


@given("my computer is in dark mode")
def computer_in_dark_mode(page):
    page.emulate_media(color_scheme="dark")


@then("the page is white, with its headings in the app's teal")
def page_white_headings_teal(page):
    heading = page.get_by_role("main").get_by_role("heading").first
    expect(heading).to_be_visible()
    assert page.evaluate("getComputedStyle(document.body).backgroundColor") in ("rgb(255, 255, 255)",)
    expect(heading).to_have_css("color", TEAL)


@given("I am on a phone")
def on_a_phone(page):
    page.set_viewport_size({"width": 390, "height": 844})


def _within_screen(locator) -> bool:
    return locator.evaluate("e => { const r = e.getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth }")


@then("the page is no wider than the screen")
def no_wider_than_screen(page):
    expect(page.get_by_role("main")).to_be_visible()
    page.wait_for_load_state("networkidle")
    width = page.evaluate("document.documentElement.scrollWidth")
    screen = page.evaluate("document.documentElement.clientWidth")
    assert width <= screen, f"{width} wide on a screen of {screen}"
    # the body clips what is wider, so nothing may reach past the screen either
    past = page.evaluate(
        """() => [...document.querySelectorAll('main *')].filter(e => {
             const r = e.getBoundingClientRect();
             if (!r.width || r.right <= innerWidth + 1) return false;
             for (let p = e.parentElement; p && p !== document.body; p = p.parentElement)
               if (['auto', 'scroll', 'hidden', 'clip'].includes(getComputedStyle(p).overflowX)) return false;
             return true }).map(e => e.tagName + '.' + e.className)"""
    )
    assert not past, past


@then(parsers.re(r'each of "(?P<items>[^"]+)" is within the screen$'))
def each_within_screen(page, items):
    for item in items.split(", "):
        button = (
            page.get_by_role("main")
            .get_by_role("button", name=item, exact=True)
            .or_(page.get_by_role("main").get_by_role("link", name=item, exact=True))
            .first
        )
        expect(button).to_be_visible()
        assert _within_screen(button), item


@then("the app's name and the menu are on one line of the bar")
def name_and_menu_on_one_line(page):
    bar = page.get_by_role("banner")
    name = bar.get_by_role("heading", name="Qubit Notes").bounding_box()
    menu = bar.get_by_role("button", name="Menu").bounding_box()
    assert name and menu
    # the menu's middle is level with the name, and both fit the screen
    middle = menu["y"] + menu["height"] / 2
    assert name["y"] <= middle <= name["y"] + name["height"], (name, menu)
    assert menu["x"] + menu["width"] <= 390


@then("I see the assistant before the material's text")
def assistant_before_text(page):
    assistant = page.get_by_role("main").get_by_role("heading", name="Assistant").first
    text = page.get_by_role("main").get_by_role("heading", name="1 Introduction").last
    expect(assistant).to_be_visible()
    expect(text).to_be_visible()
    assert assistant.bounding_box()["y"] < text.bounding_box()["y"]


# the line between the text and the panel beside it (ui_study.feature)


def _line(page: Page):
    return page.get_by_role("separator", name="Resize the panel beside the text")


def _panel_width(page: Page) -> float:
    # beside the text being read, or beside the material being edited or written (ui_writing_assistant.feature)
    return page.locator(".reader-body > .beside, .edit-beside > aside").first.bounding_box()["width"]


@when(
    parsers.re(r"I drag the line between the text and the assistant (?P<pixels>\d+) pixels to the (?P<way>left|right)$")
)
def drag_line(page, context, pixels, way):
    context.setdefault("panel_width", _panel_width(page))
    box = _line(page).bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + min(box["height"] / 2, 100)
    step = -int(pixels) if way == "left" else int(pixels)
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x + step / 2, y, steps=5)
    page.mouse.move(x + step, y, steps=5)
    page.mouse.up()


@when("I move the line between the text and the assistant to the left with the arrow keys")
def move_line(page, context):
    context.setdefault("panel_width", _panel_width(page))
    _line(page).focus()
    for _ in range(3):
        page.keyboard.press("ArrowLeft")


@then(parsers.re(r"the assistant is (?P<pixels>\d+) pixels wider( than it was at first)?$"))
def panel_wider(page, context, pixels):
    wanted = context["panel_width"] + int(pixels)
    for _ in range(20):
        if abs(_panel_width(page) - wanted) <= 2:
            break
        page.wait_for_timeout(100)
    assert abs(_panel_width(page) - wanted) <= 2, (_panel_width(page), wanted)


@then("the assistant is wider than it was at first")
def panel_wider_at_all(page, context):
    assert _panel_width(page) > context["panel_width"] + 10, (_panel_width(page), context["panel_width"])


@then(parsers.parse('what I asked, "{question}", is in view in the assistant'))
def asked_in_view(page, question):
    asked = _assistant(page).locator("li.turn .asked").filter(has_text=question).last
    expect(asked).to_be_in_viewport()
