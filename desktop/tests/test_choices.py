from __future__ import annotations

import asyncio

from ressy.tools import choices
from ressy.tools.registry import Channel, Tool, ToolContext, ToolRegistry, params

OPTIONS = ["Manuel D'amelia (marfflive)", "Marco Rossi (mrossi)", "Marco Bianchi (mb)", "girroma, Drester (gruppo)"]


def test_pick_by_number_and_ordinal():
    assert choices.pick("2", OPTIONS) == 1
    assert choices.pick("il secondo", OPTIONS) == 1
    assert choices.pick("Ressy, il terzo", OPTIONS) == 2
    assert choices.pick("the first one", OPTIONS) == 0
    assert choices.pick("l'ultimo", OPTIONS) == 3
    assert choices.pick("numero 9", OPTIONS) is None


def test_pick_by_name_and_cancel():
    assert choices.pick("Marco Rossi", OPTIONS) == 1
    assert choices.pick("manuel", OPTIONS) == 0
    assert choices.pick("girroma", OPTIONS) == 3
    assert choices.pick("Marco", OPTIONS) is None
    assert choices.pick("annulla", OPTIONS) == choices.CANCEL
    assert choices.pick("apri spotify e alza il volume", OPTIONS) is None


def test_a_choice_is_kept_per_channel_and_runs_the_tool_again():
    seen: list[dict] = []

    def send(ctx, args):
        seen.append(args)
        if not args.get("_choice"):
            raise choices.ChoiceNeeded("Quale?", tool="send", args=args, options=OPTIONS[:2])
        return f"Inviato a {args['_choice']}."

    registry = ToolRegistry()
    registry.add(Tool("send", "invia", params({"recipient": {"type": "string"}}), send))
    ctx = ToolContext(channel=Channel("telegram", "7"), services=None)
    asyncio.run(registry.invoke("send", {"recipient": "mar"}, ctx))
    offered = choices.pending(ctx.channel.key)
    assert offered is not None and offered.options == OPTIONS[:2]
    assert choices.pending(Channel("voice").key) is None
    out = asyncio.run(registry.invoke("send", {**offered.args, "_choice": offered.options[1]}, ctx))
    assert "Marco Rossi" in out
    choices.clear(ctx.channel.key)
    assert choices.pending(ctx.channel.key) is None
