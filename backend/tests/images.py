"""Builds small images of each type, for tests."""

import struct
import zlib


def make_png(red: int = 200, green: int = 80, blue: int = 40, size: int = 4) -> bytes:
    """a square PNG of one colour; different colours make different images"""

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    row = b"\x00" + bytes([red, green, blue]) * size
    header = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(row * size)) + chunk(b"IEND", b"")
    )


# a 1x1 GIF
GIF = bytes.fromhex("47494638396101000100800000000000ffffff21f90401000000002c00000000010001000002024401003b")


# an SVG that is only a drawing
SVG = (
    b'<svg xmlns="http://www.w3.org/2000/svg" width="8" height="8" viewBox="0 0 8 8">'
    b'<rect width="8" height="8" fill="#c85028"/></svg>'
)

# SVGs that are drawings, as tools write them, by what they have
# an SVG animated with SVG's own animation: a dot crossing it in 10 seconds, again and again
ANIMATED_SVG = (
    b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 50"><circle cx="10" cy="25" r="8" fill="#257de0">'
    b'<animate attributeName="cx" values="10;90" dur="10s" repeatCount="indefinite"/></circle></svg>'
)

SAFE_SVGS = {
    # a label of diagrams.net: HTML in a <foreignObject>, with a picture to show where that isn't supported
    "HTML labels": (
        b'<svg xmlns="http://www.w3.org/2000/svg"><switch><foreignObject width="100%" height="100%">'
        b'<div xmlns="http://www.w3.org/1999/xhtml" style="display: flex"><div><b>Cache</b><br/>'
        b'<font color="#c85028">miss</font></div></div></foreignObject>'
        b'<image href="data:image/png;base64,iVBORw0KGgo="/></switch></svg>'
    ),
    "a link to a web page": (
        b'<svg xmlns="http://www.w3.org/2000/svg"><a href="https://example.com"><rect width="8" height="8"/></a></svg>'
    ),
    "a public DOCTYPE": (
        b'<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">'
        b'<svg xmlns="http://www.w3.org/2000/svg"><rect width="8" height="8"/></svg>'
    ),
}

# SVGs that are not only drawings, by what they have
UNSAFE_SVGS = {
    "a script": b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>',
    "an event handler": b'<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)"/>',
    "a javascript link": (
        b'<svg xmlns="http://www.w3.org/2000/svg"><a href="javascript:alert(1)"><rect width="8" height="8"/></a></svg>'
    ),
    "an iframe in a label": (
        b'<svg xmlns="http://www.w3.org/2000/svg"><foreignObject>'
        b'<iframe xmlns="http://www.w3.org/1999/xhtml" src="https://example.com"/></foreignObject></svg>'
    ),
    "a picture from the web in a label": (
        b'<svg xmlns="http://www.w3.org/2000/svg"><foreignObject>'
        b'<img xmlns="http://www.w3.org/1999/xhtml" src="https://example.com/x.png"/></foreignObject></svg>'
    ),
    "a link to another file": b'<svg xmlns="http://www.w3.org/2000/svg"><image href="https://example.com/x.png"/></svg>',
    "entities": b'<!DOCTYPE svg [<!ENTITY a "aaaa">]><svg xmlns="http://www.w3.org/2000/svg">&a;</svg>',
    "no XML": b"<svg not xml",
}


def make_image(extension: str) -> bytes:
    """an image of the type the extension names; for a type that isn't accepted, a file of that type"""
    return {
        "png": make_png(),
        # the bytes a JPEG starts with are enough for the type check
        "jpg": b"\xff\xd8\xff\xe0" + b"\x00" * 64,
        "jpeg": b"\xff\xd8\xff\xe0" + b"\x00" * 64,
        "gif": GIF,
        "webp": b"RIFF" + struct.pack("<I", 26) + b"WEBPVP8 " + b"\x00" * 18,
        "svg": SVG,
        "bmp": b"BM" + b"\x00" * 64,
    }[extension]
