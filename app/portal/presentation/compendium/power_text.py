"""Split bird power text into literal text and registered inline icons."""

import re
from dataclasses import dataclass

from .icons import POWER_TEXT_ICONS, IconData


_TOKEN = re.compile(r"\[([a-z_]+)\]")


@dataclass(frozen=True, slots=True)
class PowerSegment:
    text: str = ""
    icon: IconData | None = None


def parse_power_text(text: str) -> tuple[PowerSegment, ...]:
    """Preserve unknown tokens and all whitespace in the surrounding text."""
    segments = []
    start = 0
    for match in _TOKEN.finditer(text):
        icon = POWER_TEXT_ICONS.get(match[1])
        if icon is None:
            continue
        if start < match.start():
            segments.append(PowerSegment(text=text[start:match.start()]))
        segments.append(PowerSegment(icon=icon))
        start = match.end()
    if start < len(text):
        segments.append(PowerSegment(text=text[start:]))
    return tuple(segments)
