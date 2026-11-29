from __future__ import annotations

from datetime import datetime, timezone, tzinfo
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from . import texts


def get_zone(name: str) -> tzinfo:
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError):
        return timezone.utc


def format_last_seen(ts: float | None, now: float, tz: tzinfo) -> str:
    en = texts.language() == "en"
    if not ts:
        return "never" if en else "mai"
    delta = max(0.0, now - ts)
    if delta < 60:
        return "a few seconds ago" if en else "pochi secondi fa"
    if delta < 3600:
        minutes = int(delta // 60)
        if en:
            return "1 minute ago" if minutes == 1 else f"{minutes} minutes ago"
        return "1 minuto fa" if minutes == 1 else f"{minutes} minuti fa"
    then = datetime.fromtimestamp(ts, tz)
    today = datetime.fromtimestamp(now, tz).date()
    if then.date() == today:
        return f"today at {then:%H:%M}" if en else f"oggi alle {then:%H:%M}"
    if (today - then.date()).days == 1:
        return f"yesterday at {then:%H:%M}" if en else f"ieri alle {then:%H:%M}"
    if en:
        return f"on {then:%d/%m/%Y} at {then:%H:%M}"
    return f"il {then:%d/%m/%Y} alle {then:%H:%M}"
