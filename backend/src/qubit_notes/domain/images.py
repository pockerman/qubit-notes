"""The images of Markdown material. An image is kept by the platform beside its material, as a file that is stored
but not processed, like a video; its metadata says which material it belongs to and the path the material refers to
it by."""

import re
from dataclasses import dataclass
from pathlib import PurePosixPath
from xml.etree import ElementTree

from pydantic import BaseModel

from qubit_notes.domain.courses import Courses
from qubit_notes.domain.errors import InvalidRequest, NotFound, TooLarge
from qubit_notes.platform.port import DocumentInfo, StudyPlatform

MB = 1024 * 1024
MAX_IMAGE_MB = 10
IMAGE_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".webp": "image/webp",
    ".svg": "image/svg+xml",
}

SVG_NAMESPACE = "{http://www.w3.org/2000/svg}"
# the elements, of an SVG or of the HTML in its <foreignObject>s, that run code, show other documents, play other
# files or send what is typed; the HTML labels of diagrams, as diagrams.net draws them, are divs, spans, fonts...
ACTIVE_ELEMENTS = {
    "script",
    "handler",
    "listener",
    "iframe",
    "frame",
    "frameset",
    "object",
    "embed",
    "applet",
    "portal",
    "link",
    "meta",
    "base",
    "form",
    "input",
    "button",
    "textarea",
    "select",
    "audio",
    "video",
    "source",
    "track",
}
# the attributes that load a file: they may only refer to the SVG itself or to an image inside it
LOADING_ATTRIBUTES = {"href", "src", "srcset", "data", "poster", "background", "action", "formaction"}
# links a reader may follow, which load nothing by themselves
LINKS = ("http://", "https://", "mailto:", "#")

# metadata of an image's document
KIND = "kind"
IMAGE = "image"
MATERIAL = "material"
PATH = "path"

# ![alt](path) or ![alt](path "title"), the path optionally in <…>
REFERENCE = re.compile(r"!\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")


class MaterialImages(BaseModel):
    """The images a material refers to: those it has, and those still to be added."""

    images: list[str]
    missing: list[str]


@dataclass(frozen=True)
class Image:
    filename: str
    content_type: str
    content: bytes


def is_image(document: DocumentInfo) -> bool:
    return document.metadata.get(KIND) == IMAGE


def references(text: str) -> list[str]:
    """the paths of the images the Markdown refers to, in order and once each; images on the web are not kept"""
    paths: list[str] = []
    for match in REFERENCE.finditer(text):
        path = _normal(match.group(1))
        if not re.match(r"^[a-z][a-z0-9+.-]*:", path, re.IGNORECASE) and path not in paths:
            paths.append(path)
    return paths


def _normal(path: str) -> str:
    return str(PurePosixPath(path.strip().removeprefix("./")))


def image_type(filename: str, content: bytes) -> str:
    """the image's content type, checked against what the bytes are"""
    content_type = IMAGE_TYPES.get(PurePosixPath(filename).suffix.lower())
    if content_type is None:
        raise InvalidRequest(f"{filename!r} is not an image: add PNG, JPEG, GIF, WebP or SVG images")
    if content_type == "image/svg+xml":
        problem = svg_problem(content)
        if problem is not None:
            raise InvalidRequest(f"{filename!r} is not an SVG image that can be shown safely: {problem}")
        return content_type
    signatures = {
        "image/png": content.startswith(b"\x89PNG\r\n\x1a\n"),
        "image/jpeg": content.startswith(b"\xff\xd8\xff"),
        "image/gif": content[:6] in (b"GIF87a", b"GIF89a"),
        "image/webp": content[:4] == b"RIFF" and content[8:12] == b"WEBP",
    }
    if not signatures[content_type]:
        raise InvalidRequest(f"{filename!r} is not a {content_type.removeprefix('image/').upper()} image")
    return content_type


def svg_problem(content: bytes) -> str | None:
    """why the SVG can't be shown safely, or None if it can. An SVG is XML that can run scripts: in an <img> they
    don't run, but opened on its own, e.g. from the app's page in a tab of its own, it is a document of the app's
    origin. So an SVG is a drawing only: no scripts, event handlers, javascript: links or embedded documents, no
    references to other files, and no entities, which could expand without end. HTML in a <foreignObject>, as the
    labels of diagrams are, is checked the same way."""
    lowered = content.lower()
    # a public DOCTYPE, as matplotlib and Inkscape write, is harmless: the parser reads no external DTD
    if b"<!entity" in lowered or re.search(rb"<!doctype[^>\[]*\[", lowered):
        return "its DOCTYPE declares entities"
    try:
        root = ElementTree.fromstring(content)
    except ElementTree.ParseError:
        return "it is not well-formed XML"
    if root.tag != f"{SVG_NAMESPACE}svg":
        return "it is not an <svg> element in the SVG namespace"
    for element in root.iter():
        if not isinstance(element.tag, str):
            continue  # a comment or a processing instruction
        name = element.tag.rsplit("}", 1)[-1]
        if name.lower() in ACTIVE_ELEMENTS:
            return f"it has a <{name}> element"
        if name.lower() == "style" and _active_text(element.text or ""):
            return "its style imports other files or runs code"
        for attribute, value in element.attrib.items():
            local = attribute.rsplit("}", 1)[-1].lower()
            if local.startswith("on"):
                return f"it has an event handler, {local}"
            if _active_text(value):
                return f"its {local} imports other files or runs code"
            if local in LOADING_ATTRIBUTES and not _inside(value):
                # a link of <a> is followed only if the reader clicks it, and loads nothing by itself
                if not (name.lower() == "a" and local == "href" and _compact(value).startswith(LINKS)):
                    return f"it refers to another file, {value.strip()}"
    return None


def _inside(value: str) -> bool:
    """whether a reference is to the SVG itself, #id, or to an image inside it, data:image/..."""
    return value.strip().startswith("#") or _compact(value).startswith("data:image/")


def _compact(text: str) -> str:
    """the text in lower case without the whitespace and control characters a browser ignores in a URL"""
    return re.sub(r"[\s\x00-\x1f]", "", text).lower()


def _active_text(text: str) -> bool:
    """whether a value or a style runs code or loads another file"""
    compact = _compact(text)
    return "javascript:" in compact or "@import" in compact or "url(http" in compact or "url(//" in compact


class Images:
    def __init__(self, platform: StudyPlatform, courses: Courses):
        self._platform = platform
        self._courses = courses

    def of(self, student: str, course_id: str, document_id: str) -> MaterialImages:
        course = self._courses.get_by_id(student, course_id)
        text = self._markdown(course.id, document_id)
        kept = {d.metadata[PATH] for d in self._documents(course.id, document_id)}
        referred = references(text)
        return MaterialImages(images=[p for p in referred if p in kept], missing=[p for p in referred if p not in kept])

    def add(
        self, student: str, course_id: str, document_id: str, filename: str, content: bytes, path: str | None = None
    ) -> MaterialImages:
        """keeps the image under the path the material refers to it by: ``path``, or the one ending in its file
        name. An image already kept under that path is replaced."""
        course = self._courses.get_by_id(student, course_id)
        self._courses.require_owner(student, course)
        material = self._material(course.id, document_id)
        content_type = image_type(filename, content)
        if len(content) > MAX_IMAGE_MB * MB:
            raise TooLarge(f"{filename!r} is {len(content) / MB:.1f} MB; images are up to {MAX_IMAGE_MB} MB")

        referred = references(self._markdown(course.id, document_id))
        if path is not None:
            target = _normal(path)
            if target not in referred:
                raise InvalidRequest(f"{material.filename!r} does not refer to {PurePosixPath(target).name!r}")
        else:
            named = [p for p in referred if PurePosixPath(p).name == PurePosixPath(filename).name]
            if not named:
                raise InvalidRequest(f"{material.filename!r} does not refer to {PurePosixPath(filename).name!r}")
            if len(named) > 1:
                raise InvalidRequest(
                    f"{material.filename!r} has several images called {filename!r}: {', '.join(named)}"
                )
            target = named[0]

        for kept in self._documents(course.id, document_id, target):
            self._platform.delete_document(course.id, kept.document_id)
        metadata = {KIND: IMAGE, MATERIAL: document_id, PATH: target, "uploaded_by": student}
        self._platform.ingest_document(
            course.id, PurePosixPath(target).name, content, content_type, metadata=metadata, store_only=True
        )
        return self.of(student, course_id, document_id)

    def get(self, student: str, course_id: str, document_id: str, path: str) -> Image:
        course = self._courses.get_by_id(student, course_id)
        kept = self._documents(course.id, document_id, _normal(path))
        downloaded = self._platform.download_document(course.id, kept[0].document_id) if kept else None
        if downloaded is None:
            raise NotFound(f"no image {path!r}")
        return Image(filename=downloaded.filename, content_type=downloaded.content_type, content=downloaded.content)

    def keep(self, course_id: str, document_id: str, path: str, content: bytes) -> None:
        """keeps an image of a material the app made, e.g. a picture of a converted PDF, under the path its Markdown
        refers to it by; an image already kept there is replaced"""
        target = _normal(path)
        content_type = image_type(target, content)
        for kept in self._documents(course_id, document_id, target):
            self._platform.delete_document(course_id, kept.document_id)
        metadata = {KIND: IMAGE, MATERIAL: document_id, PATH: target}
        self._platform.ingest_document(
            course_id, PurePosixPath(target).name, content, content_type, metadata=metadata, store_only=True
        )

    def contents(self, course_id: str, document_id: str) -> dict[str, bytes]:
        """the images a material has, by the path it refers to them by"""
        found = {}
        for image in self._documents(course_id, document_id):
            downloaded = self._platform.download_document(course_id, image.document_id)
            if downloaded is not None:
                found[image.metadata[PATH]] = downloaded.content
        return found

    def forget(self, course_id: str, document_id: str) -> None:
        """deletes the images of a deleted material"""
        for image in self._documents(course_id, document_id):
            self._platform.delete_document(course_id, image.document_id)

    def _documents(self, index: str, document_id: str, path: str | None = None) -> list[DocumentInfo]:
        metadata = {KIND: IMAGE, MATERIAL: document_id, **({PATH: path} if path else {})}
        return self._platform.list_documents(index, metadata)

    def _material(self, index: str, document_id: str) -> DocumentInfo:
        material = self._platform.get_document(index, document_id)
        if material is None or is_image(material):
            raise NotFound(f"no material {document_id!r}")
        if material.content_type != "text/markdown":
            raise InvalidRequest("only Markdown material has images of its own")
        return material

    def _markdown(self, index: str, document_id: str) -> str:
        self._material(index, document_id)
        downloaded = self._platform.download_document(index, document_id)
        if downloaded is None:
            raise NotFound(f"no material {document_id!r}")
        return downloaded.content.decode("utf-8", errors="replace")
