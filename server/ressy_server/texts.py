from __future__ import annotations

LANGUAGES = ("it", "en")
DEFAULT_LANGUAGE = "it"

_language = DEFAULT_LANGUAGE

PLATFORM_LABEL = {"telegram": "Telegram", "discord": "Discord"}

_EN_COMMANDS = {
    "collega": "link",
    "scollega": "unlink",
    "stato": "status",
    "notifiche": "notify",
    "voce": "voice",
    "aiuto": "help",
}


def normalize_language(value: str | None) -> str:
    raw = (value or "").strip().lower().replace("_", "-")
    code = raw.split("-", 1)[0]
    return code if code in LANGUAGES else DEFAULT_LANGUAGE


def set_language(value: str | None) -> str:
    global _language
    _language = normalize_language(value)
    return _language


def language() -> str:
    return _language


def _en() -> bool:
    return _language == "en"


def cmd(platform: str, name: str) -> str:
    if _en():
        name = _EN_COMMANDS.get(name, name)
    return f"/{name}" if platform == "telegram" else f"!{name}"


def bot_commands() -> list[tuple[str, str]]:
    if _en():
        return [
            ("link", "Link this account to your PC"),
            ("status", "Status of the linked PC"),
            ("voice", "Voice replies: always, auto or never"),
            ("notify", "Alerts when the PC goes offline/online"),
            ("unlink", "Unlink this account"),
            ("help", "How Ressy works"),
        ]
    return [
        ("collega", "Collega questo account al tuo PC"),
        ("stato", "Stato del PC collegato"),
        ("voce", "Risposte vocali: sempre, auto o mai"),
        ("notifiche", "Avvisi quando il PC va offline/online"),
        ("scollega", "Scollega questo account"),
        ("aiuto", "Come funziona Ressy"),
    ]


def pair_instruction(platform: str, code: str, bot_name: str = "Ressy") -> str:
    if platform == "telegram":
        if _en():
            return f"Open the link or send {cmd(platform, 'collega')} {code} to the bot."
        return f"Apri il link oppure invia {cmd(platform, 'collega')} {code} al bot."
    if _en():
        return f"Send the bot {bot_name} a direct message: {cmd(platform, 'collega')} {code}"
    return f"Scrivi in privato al bot {bot_name}: {cmd(platform, 'collega')} {code}"


def welcome(platform: str, public_url: str) -> str:
    if _en():
        return (
            "👋 Hi! I'm Ressy's bot.\n\n"
            "From here you can control Ressy on your PC even when you're away: write to me or send me "
            "a voice message, she does it and answers you.\n\n"
            "To get started:\n"
            f"1. Install Ressy on your PC ({public_url})\n"
            "2. On the PC, click the Ressy icon next to the clock → “Link Telegram or Discord”\n"
            f"3. Send me the code you see: {cmd(platform, 'collega')} CODE\n\n"
            f"Commands: {cmd(platform, 'aiuto')}"
        )
    return (
        "👋 Ciao! Sono il bot di Ressy.\n\n"
        "Da qui comandi Ressy sul tuo PC anche quando sei lontano: scrivimi o mandami un vocale, "
        "lei esegue e ti risponde.\n\n"
        "Per iniziare:\n"
        f"1. Installa Ressy sul PC ({public_url})\n"
        f"2. Sul PC clicca l'icona di Ressy accanto all'orologio → «Collega Telegram o Discord»\n"
        f"3. Inviami il codice che vedi: {cmd(platform, 'collega')} CODICE\n\n"
        f"Comandi: {cmd(platform, 'aiuto')}"
    )


def help_text(platform: str) -> str:
    c = lambda n: cmd(platform, n)
    if _en():
        return (
            "🤖 How it works\n"
            "Write (or send a voice message) what you want your PC to do, for example:\n"
            "• open Spotify\n"
            "• message Marco on Discord that I'll be there in ten minutes\n"
            "• take a screenshot\n"
            "• turn the volume down to 30%\n"
            "• remind me in 20 minutes to take the pizza out\n\n"
            "Commands:\n"
            f"{c('collega')} CODE — link this account to your PC\n"
            f"{c('stato')} — PC status and preferences\n"
            f"{c('voce')} always | auto | never — voice replies\n"
            f"{c('notifiche')} on | off — alerts when the PC goes offline/online\n"
            f"{c('scollega')} — unlink this account\n\n"
            "If Ressy isn't running on the PC I'll tell you right away: in that case the command doesn't run."
        )
    return (
        "🤖 Come funziona\n"
        "Scrivi (o manda un vocale) quello che vuoi far fare al tuo PC, per esempio:\n"
        "• apri Spotify\n"
        "• scrivi su Discord a Marco che arrivo tra dieci minuti\n"
        "• fammi uno screenshot\n"
        "• abbassa il volume al 30%\n"
        "• ricordami tra 20 minuti di togliere la pizza\n\n"
        "Comandi:\n"
        f"{c('collega')} CODICE — collega questo account al tuo PC\n"
        f"{c('stato')} — stato del PC e delle preferenze\n"
        f"{c('voce')} sempre | auto | mai — risposte vocali\n"
        f"{c('notifiche')} on | off — avvisi quando il PC va offline/online\n"
        f"{c('scollega')} — scollega questo account\n\n"
        "Se Ressy non è attiva sul PC te lo dico subito: in quel caso il comando non viene eseguito."
    )


_CONSTANTS: dict[str, dict[str, str]] = {
    "it": {
        "LINK_USAGE": "Inviami il codice che vedi nell'app Ressy, per esempio: {command} K7P2QX",
        "LINK_BAD": (
            "❌ Codice non valido o scaduto.\n"
            "Generane uno nuovo sul PC (icona di Ressy → «Collega Telegram o Discord») e riprova."
        ),
        "LINK_RATE": "⏳ Troppi tentativi con codici errati. Riprova tra qualche minuto.",
        "NOT_LINKED": (
            "🔗 Questo account non è ancora collegato a nessun PC.\n"
            "Sul PC clicca l'icona di Ressy → «Collega Telegram o Discord», poi inviami il codice con {command} CODICE."
        ),
        "RATE_LIMIT": "🐢 Stai inviando troppi comandi: aspetta qualche secondo e riprova.",
        "STALE": (
            "⏳ Questo messaggio è arrivato mentre il bot era irraggiungibile, quindi non lo eseguo "
            "(per sicurezza non eseguo comandi in ritardo). Rimandalo se ti serve ancora."
        ),
        "TIMEOUT": "⏱️ Ressy non ha risposto in tempo: il comando potrebbe essere stato eseguito solo in parte.",
        "DISCONNECTED_DURING": (
            "⚠️ Ressy si è disconnessa mentre eseguiva il comando: non so se è stato completato."
        ),
        "AUDIO_TOO_LARGE": "🎙️ Il vocale è troppo lungo: il massimo è 5 minuti.",
        "UNSUPPORTED": "Per ora capisco solo messaggi di testo e vocali 🙂",
        "EMPTY_REPLY": "✅ Fatto.",
        "AGENT_ERROR": "⚠️ Ressy ha avuto un problema nell'eseguire il comando.",
        "INTERNAL_ERROR": "⚠️ Si è verificato un errore interno del bot. Riprova tra poco.",
        "NOT_LINKED_SHORT": "🔗 Nessun PC collegato a questo account.",
    },
    "en": {
        "LINK_USAGE": "Send me the code you see in the Ressy app, for example: {command} K7P2QX",
        "LINK_BAD": (
            "❌ Invalid or expired code.\n"
            "Make a new one on the PC (Ressy icon → “Link Telegram or Discord”) and try again."
        ),
        "LINK_RATE": "⏳ Too many attempts with wrong codes. Try again in a few minutes.",
        "NOT_LINKED": (
            "🔗 This account isn't linked to any PC yet.\n"
            "On the PC, click the Ressy icon → “Link Telegram or Discord”, then send me the code with {command} CODE."
        ),
        "RATE_LIMIT": "🐢 You're sending too many commands: wait a few seconds and try again.",
        "STALE": (
            "⏳ This message arrived while the bot was unreachable, so I won't run it "
            "(for safety I never run late commands). Send it again if you still need it."
        ),
        "TIMEOUT": "⏱️ Ressy didn't answer in time: the command may have run only in part.",
        "DISCONNECTED_DURING": (
            "⚠️ Ressy disconnected while running the command: I don't know if it finished."
        ),
        "AUDIO_TOO_LARGE": "🎙️ The voice message is too long: the limit is 5 minutes.",
        "UNSUPPORTED": "For now I only understand text and voice messages 🙂",
        "EMPTY_REPLY": "✅ Done.",
        "AGENT_ERROR": "⚠️ Ressy ran into a problem while running the command.",
        "INTERNAL_ERROR": "⚠️ The bot hit an internal error. Try again shortly.",
        "NOT_LINKED_SHORT": "🔗 No PC is linked to this account.",
    },
}


def __getattr__(name: str) -> str:
    try:
        return _CONSTANTS[_language][name]
    except KeyError:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}") from None


def link_ok(pc_name: str, online: bool) -> str:
    if _en():
        state = (
            "🟢 The PC is online: you can give her commands right away."
            if online
            else "🔴 The PC is offline right now: commands will work once Ressy is running."
        )
        return (
            f"✅ Linked to Ressy on the PC “{pc_name}”.\n{state}\n\n"
            "Try writing “open Spotify” or “take a screenshot”."
        )
    state = (
        "🟢 Il PC è online: puoi già darle comandi."
        if online
        else "🔴 Il PC ora è offline: i comandi funzioneranno quando Ressy sarà attiva."
    )
    return (
        f"✅ Collegato a Ressy sul PC «{pc_name}».\n{state}\n\n"
        "Prova a scrivermi «apri Spotify» oppure «fammi uno screenshot»."
    )


def offline(pc_name: str, last_seen: str) -> str:
    if _en():
        return (
            f"🔴 Offline: Ressy isn’t running on your PC “{pc_name}” (last contact: {last_seen}).\n"
            "The command will NOT run. Start Ressy on the PC and try again."
        )
    return (
        f"🔴 Offline: Ressy non è attiva sul tuo PC «{pc_name}» (ultimo contatto: {last_seen}).\n"
        "Il comando NON verrà eseguito. Avvia Ressy sul PC e riprova."
    )


def offline_notice(pc_name: str) -> str:
    if _en():
        return (
            f"🔴 Offline: Ressy disconnected from the PC “{pc_name}”.\n"
            "Commands won’t run until it’s back online: I’ll let you know when it returns."
        )
    return (
        f"🔴 Offline: Ressy si è disconnessa dal PC «{pc_name}».\n"
        "Finché non torna online i comandi non verranno eseguiti: ti avviso io quando rientra."
    )


def quit_notice(pc_name: str) -> str:
    if _en():
        return (
            f"🔴 Offline: Ressy was closed on the PC “{pc_name}”.\n"
            "Commands won’t run until you start it again."
        )
    return (
        f"🔴 Offline: Ressy è stata chiusa sul PC «{pc_name}».\n"
        "I comandi non verranno eseguiti finché non la riavvii."
    )


def online_notice(pc_name: str) -> str:
    if _en():
        return f"🟢 Online: Ressy is back online on the PC “{pc_name}”, you can give her commands."
    return f"🟢 Online: Ressy è di nuovo online sul PC «{pc_name}», puoi darle comandi."


def status(pc_name: str, online: bool, last_seen: str, presence_alerts: bool, voice_mode: int) -> str:
    if _en():
        voice = {0: "auto (only when you send a voice message)", 1: "always", 2: "never"}.get(voice_mode, "auto")
        state = "🟢 Online" if online else f"🔴 Offline (last contact: {last_seen})"
        return (
            f"🖥️ Linked PC: “{pc_name}”\n"
            f"Status: {state}\n"
            f"Online/offline alerts: {'on' if presence_alerts else 'off'}\n"
            f"Voice replies: {voice}"
        )
    voice = {0: "auto (solo se mandi un vocale)", 1: "sempre", 2: "mai"}.get(voice_mode, "auto")
    state = "🟢 Online" if online else f"🔴 Offline (ultimo contatto: {last_seen})"
    return (
        f"🖥️ PC collegato: «{pc_name}»\n"
        f"Stato: {state}\n"
        f"Avvisi online/offline: {'attivi' if presence_alerts else 'disattivati'}\n"
        f"Risposte vocali: {voice}"
    )


def unlinked(pc_name: str) -> str:
    if _en():
        return (
            f"🔌 Account unlinked from the PC “{pc_name}”.\n"
            "You can link it again whenever you like with a new code from the app."
        )
    return (
        f"🔌 Account scollegato dal PC «{pc_name}».\n"
        "Puoi ricollegarlo quando vuoi con un nuovo codice dall'app."
    )


def unlinked_by_pc(pc_name: str) -> str:
    if _en():
        return f"🔌 The PC “{pc_name}” unlinked this account: it won’t receive your commands anymore."
    return f"🔌 Il PC «{pc_name}» ha scollegato questo account: non riceverà più i tuoi comandi."


def moved(pc_name: str) -> str:
    if _en():
        return f"🔁 This account now controls the PC “{pc_name}”."
    return f"🔁 Questo account ora comanda il PC «{pc_name}»."


def presence_set(on: bool) -> str:
    if _en():
        return (
            "🔔 Alerts on: I'll message you when Ressy goes offline or comes back online."
            if on
            else "🔕 Alerts off: I won't message you when Ressy goes offline or comes back online."
        )
    return (
        "🔔 Avvisi attivi: ti scrivo quando Ressy va offline o torna online."
        if on
        else "🔕 Avvisi disattivati: non ti scriverò quando Ressy va offline o torna online."
    )


def voice_set(mode: int) -> str:
    if _en():
        return {
            0: "🎙️ Automatic voice replies: I'll answer by voice when you send me a voice message.",
            1: "🎙️ I'll always answer by voice too.",
            2: "💬 I'll answer in writing only.",
        }.get(mode, "🎙️ Automatic voice replies.")
    return {
        0: "🎙️ Risposte vocali in automatico: ti rispondo a voce quando mi mandi un vocale.",
        1: "🎙️ Ti risponderò sempre anche a voce.",
        2: "💬 Ti risponderò solo per iscritto.",
    }.get(mode, "🎙️ Risposte vocali in automatico.")


def voice_usage(platform: str, mode: int) -> str:
    if _en():
        return f"{voice_set(mode)}\nChange it with: {cmd(platform, 'voce')} always | auto | never"
    return f"{voice_set(mode)}\nCambia con: {cmd(platform, 'voce')} sempre | auto | mai"


def presence_usage(platform: str, on: bool) -> str:
    if _en():
        return f"{presence_set(on)}\nChange it with: {cmd(platform, 'notifiche')} on | off"
    return f"{presence_set(on)}\nCambia con: {cmd(platform, 'notifiche')} on | off"


def intruder_alert(platform: str, display: str, user_id: str) -> str:
    label = PLATFORM_LABEL.get(platform, platform)
    if _en():
        return (
            f"🚫 Someone tried to use your bot on {label}: {display} (id {user_id}).\n"
            "I blocked them and deleted the chat with them. The bot only answers you."
        )
    return (
        f"🚫 Qualcuno ha provato a usare il tuo bot su {label}: "
        f"{display} (id {user_id}).\n"
        "L'ho bloccato e ho cancellato la chat con lui. Il bot risponde solo a te."
    )
