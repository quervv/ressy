from __future__ import annotations

import time
from datetime import timezone

import pytest

from ressy_server import texts
from ressy_server.settings import Settings
from ressy_server.timefmt import format_last_seen

SAMPLES = {
    "welcome": lambda p: texts.welcome(p, "https://ressy.top"),
    "help_text": lambda p: texts.help_text(p),
    "link_ok_on": lambda p: texts.link_ok("Desk", True),
    "link_ok_off": lambda p: texts.link_ok("Desk", False),
    "offline": lambda p: texts.offline("Desk", "x"),
    "offline_notice": lambda p: texts.offline_notice("Desk"),
    "quit_notice": lambda p: texts.quit_notice("Desk"),
    "online_notice": lambda p: texts.online_notice("Desk"),
    "status": lambda p: texts.status("Desk", False, "x", True, 1),
    "unlinked": lambda p: texts.unlinked("Desk"),
    "unlinked_by_pc": lambda p: texts.unlinked_by_pc("Desk"),
    "moved": lambda p: texts.moved("Desk"),
    "presence_on": lambda p: texts.presence_set(True),
    "presence_off": lambda p: texts.presence_set(False),
    "voice_0": lambda p: texts.voice_set(0),
    "voice_usage": lambda p: texts.voice_usage(p, 1),
    "presence_usage": lambda p: texts.presence_usage(p, True),
    "intruder": lambda p: texts.intruder_alert(p, "Mallory", "42"),
    "pair": lambda p: texts.pair_instruction(p, "K7P2QX", "RessyBot"),
}
CONSTANTS = sorted(texts._CONSTANTS["it"])
ITALIAN_WORDS = ("collega", "scollega", "notifiche", "comandi", "è ", "Ciao", "Fatto", "vocale", "sempre", " mai")


@pytest.fixture(autouse=True)
def _reset_language():
    texts.set_language("it")
    yield
    texts.set_language("it")


def test_default_is_italian():
    assert texts.language() == "it"
    assert Settings().language == "it"
    assert Settings.from_env({}).language == "it"


@pytest.mark.parametrize(
    "raw, expected",
    [("en", "en"), ("EN", "en"), ("en-GB", "en"), ("en_US", "en"), ("it", "it"), ("", "it"), (None, "it"), ("fr", "it")],
)
def test_normalize_language(raw, expected):
    assert texts.normalize_language(raw) == expected


def test_settings_language_from_env():
    assert Settings.from_env({"RESSY_LANGUAGE": "en"}).language == "en"
    assert Settings.from_env({"RESSY_LANGUAGE": " English "}).language == "it"
    assert Settings.from_env({"RESSY_LANGUAGE": "de"}).language == "it"


def test_both_languages_have_the_same_constants():
    assert set(texts._CONSTANTS["it"]) == set(texts._CONSTANTS["en"])
    with pytest.raises(AttributeError):
        texts.NOT_A_MESSAGE


def test_italian_wording_is_unchanged():
    assert texts.cmd("telegram", "collega") == "/collega"
    assert texts.cmd("discord", "notifiche") == "!notifiche"
    assert texts.LINK_BAD == (
        "❌ Codice non valido o scaduto.\n"
        "Generane uno nuovo sul PC (icona di Ressy → «Collega Telegram o Discord») e riprova."
    )
    assert texts.EMPTY_REPLY == "✅ Fatto."
    assert texts.offline_notice("Desk") == (
        "🔴 Offline: Ressy si è disconnessa dal PC «Desk».\n"
        "Finché non torna online i comandi non verranno eseguiti: ti avviso io quando rientra."
    )
    assert texts.online_notice("Desk") == "🟢 Online: Ressy è di nuovo online sul PC «Desk», puoi darle comandi."
    assert "/collega CODICE" in texts.welcome("telegram", "https://ressy.top")
    assert "!voce sempre | auto | mai" in texts.help_text("discord")
    assert texts.pair_instruction("telegram", "K7P2QX") == "Apri il link oppure invia /collega K7P2QX al bot."
    assert texts.pair_instruction("discord", "K7P2QX", "Bot") == "Scrivi in privato al bot Bot: !collega K7P2QX"
    assert [name for name, _ in texts.bot_commands()] == ["collega", "stato", "voce", "notifiche", "scollega", "aiuto"]


def test_english_uses_english_aliases():
    texts.set_language("en")
    assert texts.cmd("telegram", "collega") == "/link"
    assert texts.cmd("discord", "notifiche") == "!notify"
    assert texts.cmd("telegram", "start") == "/start"
    help_tg = texts.help_text("telegram")
    for alias in ("/link CODE", "/status", "/voice always | auto | never", "/notify on | off", "/unlink"):
        assert alias in help_tg
    assert "!notify on | off" in texts.help_text("discord")
    assert "/help" in texts.welcome("telegram", "https://ressy.top")
    assert texts.NOT_LINKED.format(command=texts.cmd("discord", "collega")).endswith("!link CODE.")
    assert texts.pair_instruction("telegram", "K7P2QX") == "Open the link or send /link K7P2QX to the bot."
    assert texts.pair_instruction("discord", "K7P2QX", "Bot").endswith("!link K7P2QX")
    assert [name for name, _ in texts.bot_commands()] == ["link", "status", "voice", "notify", "unlink", "help"]


@pytest.mark.parametrize("platform", ["telegram", "discord"])
def test_english_messages_have_no_italian(platform):
    texts.set_language("en")
    outputs = [fn(platform) for fn in SAMPLES.values()] + [getattr(texts, name) for name in CONSTANTS]
    outputs += [desc for _, desc in texts.bot_commands()]
    for text in outputs:
        for word in ITALIAN_WORDS:
            assert word not in text, (word, text)


@pytest.mark.parametrize("platform", ["telegram", "discord"])
def test_languages_differ_everywhere(platform):
    italian = {key: fn(platform) for key, fn in SAMPLES.items()}
    italian.update({name: getattr(texts, name) for name in CONSTANTS})
    texts.set_language("en")
    for key, fn in SAMPLES.items():
        assert fn(platform) != italian[key], key
    for name in CONSTANTS:
        assert getattr(texts, name) != italian[name], name


def test_english_matches_site_demo():
    texts.set_language("en")
    assert texts.quit_notice("PC") == (
        "🔴 Offline: Ressy was closed on the PC “PC”.\nCommands won’t run until you start it again."
    )
    assert texts.offline("PC", "a few seconds ago") == (
        "🔴 Offline: Ressy isn’t running on your PC “PC” (last contact: a few seconds ago).\n"
        "The command will NOT run. Start Ressy on the PC and try again."
    )
    assert texts.online_notice("PC") == "🟢 Online: Ressy is back online on the PC “PC”, you can give her commands."


def test_last_seen_in_both_languages():
    now = time.time()
    assert format_last_seen(None, now, timezone.utc) == "mai"
    assert format_last_seen(now - 5, now, timezone.utc) == "pochi secondi fa"
    assert format_last_seen(now - 120, now, timezone.utc) == "2 minuti fa"
    texts.set_language("en")
    assert format_last_seen(None, now, timezone.utc) == "never"
    assert format_last_seen(now - 5, now, timezone.utc) == "a few seconds ago"
    assert format_last_seen(now - 60, now, timezone.utc) == "1 minute ago"
    assert format_last_seen(now - 120, now, timezone.utc) == "2 minutes ago"
    assert format_last_seen(now - 86400 * 5, now, timezone.utc).startswith("on ")
