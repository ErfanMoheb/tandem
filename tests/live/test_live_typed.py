"""What is written or pasted in the app's box: with the microphone on or off, in the same conversation."""

from __future__ import annotations

import asyncio
import contextlib
import json
from types import SimpleNamespace

import pytest
from test_live_dropout import Live
from test_live_realtime import InTurn

from tandem.agent import Agent
from tandem.core.events import (
    AgentSaid,
    HotkeyPressed,
    LiveState,
    NeedsConfirmation,
    SpeechFinal,
    TaskStatus,
)
from tandem.core.types import ActionKind, now_ms
from tandem.decide.pasted import MARK, SHOWN, Pasted
from tandem.decide.router import RuleRouter
from tandem.live import run as live_run
from tandem.live.conductor import Conductor
from tandem.live.mode import LiveMode
from tandem.platforms.fake import FakePlatform


class Desk:
    """The real agent, conductor and live mode on a made-up computer, with the microphone off."""

    def __init__(self, *replies, listening=False):
        self.platform = FakePlatform()
        self.planner = InTurn(replies or ['done "ok"'])
        self.agent = Agent(self.platform, self.planner, router=RuleRouter())
        self.agent.conversation = True
        self.bus, self.lines, self.listening = self.agent.bus, [], listening
        self.conductor = Conductor(self.agent, self.bus, apps=["Google Chrome", "Chrome", "Notes"])
        self.mode = LiveMode(self.agent, self.conductor, self.silence, on_line=self.lines.append)
        self.got = self.bus.subscribe(LiveState, TaskStatus, AgentSaid)

    def silence(self):
        async def run():
            await asyncio.Event().wait()
        return SimpleNamespace(run=run, connected=True)

    async def __aenter__(self):
        self.task = asyncio.create_task(self.mode.run(start_on=self.listening))
        await asyncio.sleep(0.02)
        return self

    async def __aexit__(self, *_):
        self.task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await self.task
        await self.agent.close()

    async def until(self, ready, seconds=3.0):
        async with asyncio.timeout(seconds):
            while not ready():
                await asyncio.sleep(0.005)

    async def quiet(self):
        await self.until(lambda: not self.agent.running_instruction() and not self.conductor.queue)

    @property
    def did(self):
        return [(a.kind, a.text) for a in self.platform.performed]


async def test_a_typed_order_runs_with_the_microphone_off():
    async with Desk('type "hello"\ndone "Written."') as d:
        assert await d.mode.typed("write hello in my note") == "start"
        await d.quiet()
        assert d.did == [(ActionKind.TYPE, "hello")] and not d.mode.on
        assert "write hello in my note" in d.planner.seen[0]


async def test_simple_orders_need_no_model_and_run_in_order():
    async with Desk() as d:
        await d.mode.typed("open Chrome, then open Notes")
        await d.quiet()
        assert [k for k, _ in d.did] == [ActionKind.OPEN, ActionKind.OPEN] and not d.planner.seen


async def test_persian_orders_can_be_typed():
    async with Desk() as d:
        await d.mode.typed("کروم رو باز کن")
        await d.quiet()
        assert d.did and d.did[0][0] == ActionKind.OPEN and not d.planner.seen


async def test_one_typed_word_is_for_us_though_one_heard_word_is_not():
    async with Desk('done "Sure."') as d:
        assert await d.conductor.hear("Invoices") == "ignore"
        assert await d.mode.typed("Invoices") == "start"
        await d.quiet()
        assert len(d.planner.seen) == 1


async def test_what_is_typed_is_not_in_the_log():
    async with Desk() as d:
        await d.mode.typed("my password is hunter2, keep it in the note")
        await d.quiet()
        assert not any("hunter2" in line for line in d.lines) and any("typed (43 characters)" in x for x in d.lines)


async def test_pasted_text_goes_with_the_next_order_and_is_put_in_word_for_word():
    long = "Dear all,\nthe “budget” is 1,240.50 — see §3.\n" * 40
    async with Desk(f'type "Hi Sara\\n{MARK}"\ndone "Done."', 'done "Again."') as d:
        d.agent.pasted.put(long)
        await d.mode.typed("put this in my note after a hello to Sara")
        await d.quiet()
        assert d.did == [(ActionKind.TYPE, "Hi Sara\n" + long.strip())]
        assert "see §3" in d.planner.seen[0]
        await d.mode.typed("thanks, now do nothing")
        await d.quiet()
        assert "see §3" not in d.planner.seen[1]  # shown once


async def test_pasted_text_goes_with_a_spoken_order_too():
    async with Desk('done "It is about a budget."', listening=True) as d:
        d.agent.pasted.put("The budget is 1,240.50")
        d.bus.publish(SpeechFinal("What is this about, in one line?", 1))
        await d.until(lambda: d.planner.seen)
        assert "1,240.50" in d.planner.seen[0]


async def test_an_order_done_by_rule_leaves_the_pasted_text_for_the_next():
    async with Desk('done "ok"') as d:
        d.agent.pasted.put("A long letter")
        await d.mode.typed("open Notes")
        await d.quiet()
        assert d.agent.pasted.waiting
        await d.mode.typed("write a kind answer to it")
        await d.quiet()
        assert "A long letter" in d.planner.seen[-1] and not d.agent.pasted.waiting


async def test_only_pasted_text_still_asks_what_to_do():
    async with Desk('ask "What should I do with it?"') as d:
        assert await d.mode.typed("") == ""
        d.agent.pasted.put("A long letter")
        assert await d.mode.typed("  ") == "start"
        await d.quiet()
        assert "A long letter" in d.planner.seen[0]


def test_a_very_long_text_is_shown_in_part_and_kept_whole():
    p = Pasted()
    p.put("x" * (SHOWN + 500))
    shown = p.take()
    assert len(shown) < SHOWN + 600 and "500 more characters" in shown and p.take() == ""
    assert p.fill(f"a {MARK} b") == "a " + "x" * (SHOWN + 500) + " b"
    p.put("")
    assert not p.waiting and p.take() == "" and p.fill(MARK) == MARK


async def test_stop_ends_the_work_and_leaves_the_microphone_on():
    async with Desk("wait 5000", listening=True) as d:
        await d.mode.typed("watch this page for me")
        await d.until(lambda: d.planner.seen)
        await d.mode.stop_task()
        await d.until(lambda: not d.agent.running_instruction())
        assert d.mode.on


async def test_a_toggle_stops_typed_work_instead_of_opening_the_microphone():
    async with Desk("wait 5000") as d:
        await d.mode.typed("watch this page for me")
        await d.until(lambda: d.planner.seen)
        d.bus.publish(HotkeyPressed("toggle"))
        await d.until(lambda: not d.agent.running_instruction())
        assert not d.mode.on
        d.bus.publish(HotkeyPressed("toggle"))
        await d.until(lambda: d.mode.on)


async def test_on_and_off_mean_just_that():
    live = Live()
    task = asyncio.create_task(live.mode.run(start_on=False))
    await asyncio.sleep(0.01)
    for word, on in (("off", False), ("on", True), ("on", True), ("off", False), ("toggle", True)):
        live.bus.publish(HotkeyPressed(word))
        await asyncio.sleep(0.02)
        assert live.mode.on is on, word
    task.cancel()
    await asyncio.gather(task, return_exceptions=True)


async def test_a_typed_yes_answers_the_question_and_other_words_do_not():
    class Gate:
        def __init__(self):
            self.done = []

        def approve(self):
            self.done.append("approve")

        def cancel(self):
            self.done.append("cancel")

    live = Live()
    gate = Gate()
    c = Conductor(live.mode.agent, live.bus, safety=gate)
    live.mode.conductor = c
    await c.on_event(NeedsConfirmation(None, "send the message", at_ms=now_ms() - 3000))
    await live.mode.typed("make it shorter first")
    assert "approve" not in gate.done
    await c.on_event(NeedsConfirmation(None, "send the message", at_ms=now_ms() - 3000))
    await live.mode.typed("yes")
    assert gate.done[-1] == "approve"


async def test_the_apps_commands(monkeypatch):
    done = []

    async def typed(text):
        done.append(("say", text))
        if text == "boom":
            raise RuntimeError("no")

    async def stop_task():
        done.append(("stop",))

    bus = SimpleNamespace(publish=lambda ev: done.append((ev.name,)))
    pasted = SimpleNamespace(put=lambda text: done.append(("pasted", text)))
    rt = SimpleNamespace(agent=SimpleNamespace(bus=bus, pasted=pasted), mode=SimpleNamespace(typed=typed, stop_task=stop_task))
    q: asyncio.Queue[str] = asyncio.Queue()
    monkeypatch.setattr(live_run, "_stdin_lines", lambda: q)
    text = 'برو توی "یوتیوب"\nو بعد'
    for line in ("toggle", "on", "OFF", "stop", "say " + json.dumps("boom"), "say not json", "say " + json.dumps(text),
                 "pasted " + json.dumps("a\nb"), "what", "quit"):
        q.put_nowait(line + "\n")
    stop = asyncio.Event()
    await asyncio.wait_for(live_run._control(rt, stop), 2)
    assert stop.is_set()
    assert done == [("toggle",), ("on",), ("off",), ("stop",), ("say", "boom"), ("say", text), ("pasted", "a\nb")]


async def test_the_app_is_told_whether_the_microphone_is_on_and_when_the_paste_was_taken(capsys):
    async with Desk('wait 200\ndone "ok"') as d:
        rt = SimpleNamespace(agent=d.agent, mode=d.mode)
        report = asyncio.create_task(live_run._report(rt))
        await asyncio.sleep(0)
        d.agent.pasted.put("a letter")
        await d.mode.typed("read this")
        await d.until(lambda: d.planner.seen)
        d.bus.publish(HotkeyPressed("on"))
        await d.until(lambda: d.mode.on)
        await d.quiet()
        await asyncio.sleep(0.02)
        report.cancel()
    out = [json.loads(x) for x in capsys.readouterr().out.splitlines()]
    states = [(m["state"], m["mic"]) for m in out if m["t"] == "state"]
    assert ("working", False) in states and states[-1] == ("listening", True)
    assert {"t": "pasted"} in out


@pytest.mark.parametrize("line", ['files "cv"', 'files "cv pdf" in "~/Downloads"', 'files in "~/Downloads"'])
def test_the_files_line(line):
    from tandem.core.protocol import format_action, parse_line

    a = parse_line(line)
    assert a is not None and a.kind == ActionKind.FILES and format_action(a) == line


async def test_a_file_is_found_and_then_opened():
    async with Desk('files "cv"', 'open "~/Documents/My CV 2026.pdf"\ndone "Here it is."') as d:
        d.platform.files = ['"~/Documents/My CV 2026.pdf" (changed today)']
        await d.mode.typed("open my CV please, the pdf one")
        await d.quiet()
        assert d.platform.file_queries == [("cv", "")] and "My CV 2026.pdf" in d.planner.seen[1]
        assert d.did[-1] == (ActionKind.OPEN, "~/Documents/My CV 2026.pdf")
