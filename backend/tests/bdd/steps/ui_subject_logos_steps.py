"""Steps of ui_subject_logos.feature: the logos of subjects in the browser."""

import re

from playwright.sync_api import expect
from pytest_bdd import parsers, then, when

from tests.bdd.steps.subject_logos_steps import LOGOS

TYPES = {"png": "image/png", "svg": "image/svg+xml", "txt": "text/plain"}


@when(parsers.parse('I add the logo "{filename}" to the subject'))
def add_logo(page, filename):
    title = page.locator("#subject-title").inner_text()
    page.get_by_label(f"The logo of {title}").set_input_files(
        {"name": filename, "mimeType": TYPES[filename.rsplit(".", 1)[1]], "buffer": LOGOS[filename]}
    )


@when("I remove the subject's logo")
def remove_logo(page):
    title = page.locator("#subject-title").inner_text()
    page.get_by_role("button", name=f"Remove the logo of {title}").click()


@when("I go back to the course")
def back_to_course(page):
    page.get_by_role("link", name=re.compile("^← Back to ")).click()
    expect(page.get_by_role("list", name="Subjects")).to_be_visible()


@then(parsers.parse('I see the logo of "{name}" on its page'))
def logo_on_page(page, name):
    logo = page.locator("header.page-header").get_by_role("img", name=f"The logo of {name}")
    expect(logo).to_be_visible()
    # the image loaded, not a broken one
    expect(logo).to_have_js_property("complete", True)
    assert logo.evaluate("img => img.naturalWidth") > 0


@then(parsers.parse('I don\'t see the logo of "{name}" on its page'))
def no_logo_on_page(page, name):
    expect(page.locator("#subject-title")).to_be_visible()
    expect(page.get_by_role("img", name=f"The logo of {name}")).to_have_count(0)


@then(parsers.parse('I see the logo of "{name}" in the course'))
def logo_in_course(page, name):
    subjects = page.get_by_role("list", name="Subjects")
    expect(subjects.get_by_role("region", name=name).get_by_role("img", name=f"The logo of {name}")).to_be_visible()


@then(parsers.parse('I am told in the page that "{filename}" is not an image'))
def told_not_image(page, filename):
    expect(page.get_by_role("alert")).to_contain_text(f"'{filename}' is not an image")


@then("I can't add or remove a logo")
def no_logo_buttons(page):
    expect(page.get_by_role("button", name=re.compile("logo", re.IGNORECASE))).to_have_count(0)
