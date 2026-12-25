"""A small counter app. Change this file to make your own."""
from __future__ import annotations

from copy import deepcopy
import re

MANIFEST = {
    "schema": "pixelmug.provider.v1",
    "id": "example.counter",
    "display_name": "Counter template",
    "version": "0.3.1",
    "data_classification": "public",
    "output": {"kind": "rgb888", "width": 32, "height": 16},
    "input_events": ["counter.increment", "counter.decrement", "counter.reset", "counter.color"],
    "capabilities": [],
    "default_enabled": False,
    "description": "A small counter. Change it to make your own app.",
    "category": "Template example",
    # Each label is also a voice command, so choose words that are easy to say and
    # sound different from each other. check_voice.py reviews them.
    "controls": [
        {"name": "counter.increment", "label": "Add one", "kind": "button", "data": {"step": 1}},
        {"name": "counter.decrement", "label": "Subtract one", "kind": "button", "data": {"step": 1}},
        {"name": "counter.reset", "label": "Start over", "kind": "button", "data": {}},
        {"name": "counter.color", "label": "Number color", "kind": "select", "options": [
            {"label": "Yellow numbers", "data": {"color": "yellow"}},
            {"label": "Green numbers", "data": {"color": "green"}},
            {"label": "Purple numbers", "data": {"color": "purple"}},
        ]},
    ],
}

COLORS = {"yellow": 0xF2DB8C, "green": 0x7BE08A, "purple": 0xC79BFF}

_FONT = {
    "0": ("111", "101", "101", "101", "111"), "1": ("010", "110", "010", "010", "111"),
    "2": ("111", "001", "111", "100", "111"), "3": ("111", "001", "111", "001", "111"),
    "4": ("101", "101", "111", "001", "001"), "5": ("111", "100", "111", "001", "111"),
    "6": ("111", "100", "111", "101", "111"), "7": ("111", "001", "010", "010", "010"),
    "8": ("111", "101", "111", "101", "111"), "9": ("111", "101", "111", "001", "111"),
    "C": ("111", "100", "100", "100", "111"), "O": ("111", "101", "101", "101", "111"),
    "U": ("101", "101", "101", "101", "111"), "N": ("101", "111", "111", "111", "101"),
    "T": ("111", "010", "010", "010", "010"),
}


def _draw(value, color="yellow"):
    pixels = [0x101923] * 512
    for text, y, color in (("COUNT", 1, 0x7CCDC7), (str(value), 9, COLORS[color])):
        left = (32 - (len(text) * 4 - 1)) // 2
        for position, char in enumerate(text):
            for row, pattern in enumerate(_FONT[char]):
                for column, bit in enumerate(pattern):
                    if bit == "1":
                        pixels[(y + row) * 32 + left + position * 4 + column] = color
    return pixels


class CounterProvider:
    def __init__(self):
        self._session = None
        self._sequence = 0
        self._count = 0
        self._color = "yellow"

    def get_manifest(self):
        return deepcopy(MANIFEST)

    def start(self, context):
        if self._session is not None:
            raise RuntimeError("counter already active")
        if (type(context) is not dict or set(context) != {"session_id", "surface"}
                or type(context["session_id"]) is not str
                or re.fullmatch(r"[0-9a-f]{32}", context["session_id"]) is None
                or context["surface"] != MANIFEST["output"]):
            raise ValueError("invalid counter context")
        self._session = context["session_id"]
        self._sequence = self._count = 0
        self._color = "yellow"

    def update(self, now_ms):
        if self._session is None:
            raise RuntimeError("counter is inactive")
        if type(now_ms) is not int or not 0 <= now_ms <= 2 ** 53 - 3001:
            raise ValueError("invalid counter clock")
        self._sequence += 1
        return {
            "schema": "pixelmug.provider-frame.v1",
            "provider_id": MANIFEST["id"],
            "session_id": self._session,
            "sequence": self._sequence,
            "observed_at_ms": now_ms,
            "expires_at_ms": now_ms + 3000,
            "data_classification": "public",
            "content": {"kind": "rgb888", "width": 32, "height": 16, "pixels": _draw(self._count, self._color)},
            "status": {"state": "fresh", "summary": "Counter is running"},
            "text": {"title": "Counter template", "body": "Value: " + str(self._count)
                     + "\nTap the mug or use a button to change it."},
        }

    def handle_event(self, event):
        if self._session is None:
            raise RuntimeError("counter is inactive")
        if type(event) is not dict or set(event) != {"name", "data"}:
            raise ValueError("invalid counter event")
        name, data = event["name"], event["data"]
        if name == "counter.reset" and type(data) is dict and data == {}:
            self._count = 0
        elif (name in ("counter.increment", "counter.decrement")
              and type(data) is dict and set(data) == {"step"}
              and type(data["step"]) is int and data["step"] == 1):
            self._count = max(0, min(9999, self._count + (1 if name == "counter.increment" else -1)))
        elif (name == "counter.color" and type(data) is dict and set(data) == {"color"}
              and type(data["color"]) is str and data["color"] in COLORS):
            self._color = data["color"]
        else:
            raise ValueError("unsupported counter action")

    def stop(self, reason):
        self._session = None
        self._sequence = self._count = 0
        self._color = "yellow"


def create_provider():
    return CounterProvider()
