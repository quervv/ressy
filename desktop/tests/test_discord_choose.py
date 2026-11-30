from __future__ import annotations

import pytest

from ressy.tools import choices, discord
from ressy.tools.registry import ToolError
from ressy.tools.screen import Line, Word

WINDOW = type("W", (), {"hwnd": 1})()


def row(text: str, y: int, gap: str | None = None) -> Line:
    words = []
    x = 100
    for part in text.split(" "):
        words.append(Word(part, x, y, len(part) * 8, 14))
        x += len(part) * 8 + 4
    if gap:
        x += 30
        words.append(Word(gap, x, y, len(gap) * 8, 14))
    return Line(text if not gap else f"{text} {gap}", tuple(words))


@pytest.fixture
def fake(monkeypatch):
    log: list[str] = []
    state = {"rows": {}}
    monkeypatch.setattr(discord, "_switcher_rows", lambda w, q: (log.append(f"type:{q}"), state["rows"].get(q, []))[1])
    monkeypatch.setattr(discord, "_clear_switcher", lambda: log.append("clear"))
    monkeypatch.setattr(discord.winapi, "tap", lambda vk: log.append(f"tap:{vk}"))
    monkeypatch.setattr(discord.winapi, "click", lambda x, y: log.append(f"click:{y}"))
    monkeypatch.setattr(discord.winapi, "window_title", lambda h: "x")
    monkeypatch.setattr(discord, "_wait_confirmed", lambda *a, **k: "title")
    state["log"] = log
    return state


def test_row_label_splits_name_username_and_marks_groups():
    assert discord.row_label(row("Manuel D'amelia", 10, "marfflive")) == "Manuel D'amelia (marfflive)"
    assert discord.row_label(row("Marco", 10)) == "Marco"
    assert discord.row_label(row("girroma, Drester, Scorpion", 10)).endswith("(gruppo)")
    assert discord.label_name("Manuel D'amelia (marfflive)") == "Manuel D'amelia"


def test_username_shaped_last_word_is_split_without_geometry():
    assert discord.row_label(row("MasterNexus7 root.lunary", 10)) == "MasterNexus7 (root.lunary)"
    assert discord.row_label(row("MARSLUKE marsluke", 10)) == "MARSLUKE (marsluke)"
    assert discord.row_label(row("comeback del beffardo", 10)) == "comeback del beffardo"
    assert discord.row_label(row("Founder » Benjamin Netanyahu", 10)) == "Founder » Benjamin Netanyahu"


def test_a_clear_first_match_presses_enter(fake):
    fake["rows"]["Marco Rossi"] = [row("Marco Rossi", 10, "mrossi"), row("Marco Bianchi", 40, "mb")]
    discord._choose_chat(WINDOW, "Marco Rossi", "user", {})
    assert fake["log"] == ["type:Marco Rossi", f"tap:{discord.winapi.VK['enter']}"]


def test_a_clear_match_further_down_is_clicked(fake):
    fake["rows"]["Luca"] = [row("Marco", 10, "m1"), row("Luca", 40, "l1")]
    discord._choose_chat(WINDOW, "Luca", "user", {})
    assert fake["log"] == ["type:Luca", "click:47"]


def test_two_people_with_the_name_are_offered(fake):
    fake["rows"]["Marco"] = [row("Marco Rossi", 10, "mrossi"), row("Marco Bianchi", 40, "mb"), row("girroma, Drester", 70)]
    with pytest.raises(choices.ChoiceNeeded) as info:
        discord._choose_chat(WINDOW, "Marco", "user", {"recipient": "Marco", "message": "ciao"})
    assert info.value.options == ["Marco Rossi (mrossi)", "Marco Bianchi (mb)", "girroma, Drester (gruppo)"]
    assert "1. Marco Rossi (mrossi)" in str(info.value) and "gruppo" in str(info.value)
    assert info.value.tool_args["_query"] == "Marco" and fake["log"][-1] == "clear"


def test_a_name_not_found_retries_with_the_first_part(fake):
    fake["rows"]["Marcello"] = []
    fake["rows"]["Marc"] = [row("Marco Rossi", 10, "mrossi"), row("Marc.D", 40, "md")]
    with pytest.raises(choices.ChoiceNeeded) as info:
        discord._choose_chat(WINDOW, "Marcello", "user", {})
    assert fake["log"][:3] == ["type:Marcello", "clear", "type:Marc"]
    assert info.value.tool_args["_query"] == "Marc"
    assert info.value.options[0] == "Marco Rossi (mrossi)"


def test_nothing_found_says_so(fake):
    with pytest.raises(discord._Stuck):
        discord._choose_chat(WINDOW, "Zzzz", "user", {})


def test_at_most_six_options(fake):
    fake["rows"]["Ma"] = [row(f"Mario{i}", 10 + i * 30, f"u{i}") for i in range(8)]
    with pytest.raises(choices.ChoiceNeeded) as info:
        discord._choose_chat(WINDOW, "Ma", "user", {})
    assert len(info.value.options) == 6


def test_the_picked_option_is_opened(fake):
    fake["rows"]["Marco"] = [row("Marco Rossi", 10, "mrossi"), row("Marco Bianchi", 40, "mb")]
    discord._choose_chat(WINDOW, "Marco", "user", {"_query": "Marco", "_choice": "Marco Bianchi (mb)"})
    assert fake["log"] == ["type:Marco", "click:47"]
    fake["log"].clear()
    discord._choose_chat(WINDOW, "Marco", "user", {"_query": "Marco", "_choice": "Marco Rossi (mrossi)"})
    assert fake["log"][-1] == f"tap:{discord.winapi.VK['enter']}"
    with pytest.raises(ToolError):
        discord._choose_chat(WINDOW, "Marco", "user", {"_query": "Marco", "_choice": "Sparito (x)"})


def test_switcher_rows_ignore_the_panel_behind_and_the_footer():
    lines = [
        Line("mar", (Word("mar", 600, 100, 30, 16),)),
        Line("Manuel D'amelia marfflive", (Word("Manuel", 605, 140, 50, 14),)),
        Line("TipoMC fan club", (Word("TipoMC", 604, 180, 80, 14),)),
        Line("Suggerimento: Inizia le ricerche", (Word("Suggerimento:", 561, 230, 90, 14),)),
        Line("Benvenuto/a", (Word("Benvenuto/a", 560, 300, 90, 14),)),
        Line("chat", (Word("chat", 300, 150, 40, 14),)),
    ]
    rows = discord._result_rows(lines, "mar")
    assert [r.text for r in rows] == ["Manuel D'amelia marfflive", "TipoMC fan club"]
    lines.append(Line("Altra finestra", (Word("Altra", 1422, 200, 60, 14),)))
    assert [r.text for r in discord._result_rows(lines, "mar", centre=830)] == ["Manuel D'amelia marfflive", "TipoMC fan club"]
