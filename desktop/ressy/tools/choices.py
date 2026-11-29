from __future__ import annotations

import re
import threading
import time
from dataclasses import dataclass, field
from typing import Any

from ..i18n import tr
from ..speech.textnorm import normalize, similarity
from .registry import NeedsInputError

TTL_S = 300.0
CANCEL = -1

_ORDINALS = {
    0: ("1", "uno", "una", "primo", "prima", "first", "one", "1st", "1o", "1a"),
    1: ("2", "due", "secondo", "seconda", "second", "two", "2nd", "2o", "2a"),
    2: ("3", "tre", "terzo", "terza", "third", "three", "3rd", "3o", "3a"),
    3: ("4", "quattro", "quarto", "quarta", "fourth", "four", "4th"),
    4: ("5", "cinque", "quinto", "quinta", "fifth", "five", "5th"),
    5: ("6", "sei", "sesto", "sesta", "sixth", "six", "6th"),
}
_WORD_TO_INDEX = {word: index for index, words in _ORDINALS.items() for word in words}
_LAST = ("ultimo", "ultima", "last")
_CANCEL = (
    "annulla", "lascia stare", "lascia perdere", "nessuno", "nessuna", "niente", "no grazie", "stop",
    "cancel", "never mind", "nevermind", "none", "forget it",
)
_FILLER = frozenset(
    "il lo la l i gli le un una numero n opzione scelta quello quella quelli metti scegli prendi voglio dico "
    "mandalo mandala manda a al alla su in e ok va bene si sì the number option pick choose play send to "
    "ressy ressi resi please per favore grazie".split()
)


class ChoiceNeeded(NeedsInputError):

    def __init__(self, question: str, *, tool: str, args: dict[str, Any], options: list[str]) -> None:
        super().__init__(question)
        self.tool = tool
        self.tool_args = dict(args)
        self.options = list(options)


@dataclass
class Pending:
    tool: str
    args: dict[str, Any]
    options: list[str]
    created: float = field(default_factory=time.monotonic)


_lock = threading.Lock()
_pending: dict[str, Pending] = {}


def numbered(options: list[str]) -> str:
    return "\n".join(f"{i}. {option}" for i, option in enumerate(options, 1))


def offer(channel_key: str, exc: ChoiceNeeded) -> None:
    with _lock:
        _pending[channel_key] = Pending(exc.tool, exc.tool_args, exc.options)


def pending(channel_key: str) -> Pending | None:
    with _lock:
        item = _pending.get(channel_key)
        if item is not None and time.monotonic() - item.created > TTL_S:
            _pending.pop(channel_key, None)
            return None
        return item


def clear(channel_key: str) -> None:
    with _lock:
        _pending.pop(channel_key, None)


def pick(text: str, options: list[str]) -> int | None:
    raw = normalize(text)
    if not raw or not options:
        return None
    if any(raw == c or raw.startswith(c + " ") for c in _CANCEL):
        return CANCEL
    words = [w for w in raw.split() if w not in _FILLER]
    if not words:
        return None
    if len(words) <= 2:
        for word in words:
            index = _WORD_TO_INDEX.get(word.rstrip("°ºª."))
            if index is None and re.fullmatch(r"\d+", word):
                index = int(word) - 1
            if index is not None:
                return index if 0 <= index < len(options) else None
            if word in _LAST:
                return len(options) - 1
    said = " ".join(words)
    best, best_score = None, 0.0
    for index, option in enumerate(options):
        opt = normalize(option)
        if not opt:
            continue
        if said == opt or re.search(rf"\b{re.escape(said)}\b", opt):
            score = 1.0 if said == opt else 0.9
        else:
            head = opt[: max(len(said) + 2, 4)]
            score = max(similarity(said, opt), similarity(said, head))
        if score > best_score:
            best, best_score = index, score
    if best is not None and best_score >= 0.72:
        ties = [o for o in options if re.search(rf"\b{re.escape(said)}\b", normalize(o))]
        if len(ties) > 1 and best_score < 1.0:
            return None
        return best
    return None


def cancelled_text() -> str:
    return tr("Va bene, lascio stare.")
