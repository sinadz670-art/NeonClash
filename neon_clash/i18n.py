"""Logical Unicode at the UI boundary. The SDL2 provider takes visual-order lines."""

import json
import re
import sys
from functools import lru_cache
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
# Pure Python archives ship with the game, including sources and licenses.
for wheel in sorted((ASSETS / "vendor").glob("*.whl")):
    sys.path.insert(0, str(wheel))

from arabic_reshaper import ArabicReshaper  # noqa: E402
from bidi.algorithm import get_display  # noqa: E402

CATALOGS = {
    code: json.loads((ASSETS / "locales" / (code + ".json")).read_text(encoding="utf8"))
    for code in ("en", "fa")
}
_language = "en"
_mirror = False
_shaper = ArabicReshaper(configuration={"support_ligatures": False})
_persian = re.compile("[آ-یۀ]")
_digits = str.maketrans("0123456789%", "۰۱۲۳۴۵۶۷۸۹٪")
# Preserve LTR runs through reordering, including IPv4, versions, clock and decimal values.
_token = re.compile(
    r"[0-9]+(?:\.[0-9]+){2,}|[A-Za-z][A-Za-z0-9_-]*(?: [A-Za-z][A-Za-z0-9_-]*)*|[+−-]?\d+(?:[.:٫]\d+)*[%٪]?"
)


def activate(language, menu=False):
    global _language, _mirror
    _language = language if language in CATALOGS else "en"
    _mirror = menu and rtl()


def rtl():
    return _language == "fa"


def mirrored():
    return _mirror


def lookup(language, key, **params):
    template = CATALOGS.get(language, {}).get(key) or CATALOGS["en"].get(key)
    return template.format(**params) if template else key


def tr(key, **params):
    return lookup(_language, key, **params)


def persian_font(value):
    return rtl() or bool(_persian.search(value))


@lru_cache(2048)
def visual(value, fa=True):
    """Shape one complete line. Never store or transmit the rendered string."""
    if not fa:
        return value
    runs = {}

    def protect(match):
        token = match[0]
        if not token[0].isascii() or not token[0].isalpha():
            if token.count(".") < 2:
                token = token.translate(_digits).replace(".", "٫")
        marker = chr(0xE000 + len(runs))
        runs[marker] = token
        return marker

    # Keep ezafe above final heh even though the shaper removes vowel marks.
    line = _token.sub(protect, value.replace("هٔ", "ۀ"))
    if _persian.search(line):
        line = get_display(
            _shaper.reshape(line).replace("\ufba4", "ۀ"),
            base_dir="L" if value[:1].isascii() and value[:1].isalpha() else "R",
        )
    return "".join(runs.get(ch, ch) for ch in line)


def wrap_lines(value, width, measure):
    """Break on logical spaces only, keeping half-spaces and combining marks intact."""
    for paragraph in value.split("\n"):
        line = ""
        for word in paragraph.split():
            candidate = (line + " " + word).lstrip()
            if line and measure(candidate) > width:
                yield line
                line = word
            else:
                line = candidate
        yield line
