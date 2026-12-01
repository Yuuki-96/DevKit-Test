"""Terminal color helpers (TTY-only and NO_COLOR-aware)."""

import os
import sys

_ANSI = {
    "red": "31",
    "green": "32",
    "yellow": "33",
    "bold": "1",
}


def enabled(stream=None):
    """Return True when ANSI color may be emitted on `stream`."""
    if os.environ.get("NO_COLOR") is not None:
        return False
    stream = stream if stream is not None else sys.stdout
    try:
        return bool(stream.isatty())
    except Exception:
        return False


def style(text, name, stream=None):
    """Wrap `text` in an ANSI escape when enabled, else return it unchanged."""
    if not enabled(stream):
        return text
    code = _ANSI.get(name)
    if code is None:
        return text
    return "\x1b[{code}m{text}\x1b[0m".format(code=code, text=text)
