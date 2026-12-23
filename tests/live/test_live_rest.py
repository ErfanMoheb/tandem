"""Left on with nothing to do, Tandem closes the microphone by itself (TANDEM_REST_S)."""

from __future__ import annotations

import asyncio
import contextlib
from types import SimpleNamespace

import pytest
from test_live_dropout import Live

from tandem.core.events import ActionStarted, AgentSaid, HotkeyPressed, LiveState, SpeechPartial
from tandem.core.types import Action, ActionKind
from tandem.live.mode import rest_seconds
from tandem.overlay.coral import capsule
from tandem.overlay.strip import Strip

REST = 0.15


class Resting(Live):
    def __init__(self, rest_s=REST):
        super().__init__()
        self.mode.rest_s, self.mode.rest_again_s = rest_s, 0.02
        self.task = None

    async def __aenter__(self):
        self.task = asyncio.create_task(self.mode.run())
        await self.until(lambda: self.mode.on)
        return self

    async def __aexit__(self, *_):
        self.task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await self.task

    async def until(self, ready, seconds=2.0):
        async with asyncio.timeout(seconds):
            while not ready():
                await asyncio.sleep(0.005)

    async def keep(self, event, seconds):
        """Publish `event()` again and again, faster than the rest is long."""
        end = asyncio.get_running_loop().time() + seconds
        while asyncio.get_running_loop().time() < end:
            self.bus.publish(event())
            await asyncio.sleep(REST / 5)


async def test_it_turns_off_and_the_shortcut_turns_it_on_again():
    async with Resting() as live:
        await live.until(lambda: not live.mode.on)
        assert any("nothing to do" in x for x in live.lines)
        await live.until(lambda: live.mode._speech is None)
        live.bus.publish(HotkeyPressed("toggle"))
        await live.until(lambda: live.mode.on)
        await live.until(lambda: not live.mode.on)  # and the next rest is counted afresh


async def test_the_shortcut_pressed_while_it_turns_itself_off_turns_it_on():
    async with Resting() as live:
        stopping, go = asyncio.Event(), asyncio.Event()

        async def slow_stop(task_id=None):
            stopping.set()
            await go.wait()

        live.mode.agent.stop = slow_stop
        await asyncio.wait_for(stopping.wait(), 2)
        live.mode.rest_s = 0.0
        live.bus.publish(HotkeyPressed("toggle"))
        await asyncio.sleep(0.02)
        go.set()
        await live.until(lambda: live.mode.on and live.mode._speech is not None)
        states = [e.state for e in iter(lambda: live.got.get_nowait() if not live.got.empty() else None, None)]
        assert states == ["listening", "off", "listening"]


async def test_never_unless_it_is_asked_to():
    async with Resting(rest_s=0.0) as live:
        await asyncio.sleep(REST * 3)
        assert live.mode.on


@pytest.mark.parametrize("event", [
    lambda: ActionStarted(Action(ActionKind.CLICK)), lambda: AgentSaid("Four."),
])
async def test_work_and_answers_keep_it_on(event):
    async with Resting() as live:
        await live.keep(event, REST * 3)
        assert live.mode.on
        await live.until(lambda: not live.mode.on)


@pytest.mark.parametrize("event", [
    lambda: LiveState("listening"),  # comes after every sentence that was for somebody else
    lambda: ActionStarted(Action(ActionKind.IGNORE)),
])
async def test_talk_that_is_not_for_it_does_not(event):
    async with Resting() as live:
        talk = asyncio.create_task(live.keep(event, 2.0))
        await live.until(lambda: not live.mode.on, 1.0)
        talk.cancel()


async def test_not_in_the_middle_of_a_sentence_or_a_task():
    async with Resting() as live:
        live.mode.silence_s = 0.4
        live.bus.publish(SpeechPartial("what I would like is", 0))
        await asyncio.sleep(REST * 1.6)
        assert live.mode.on
        live.mode.agent.running = "book a table"
        await asyncio.sleep(0.5)
        assert live.mode.on
        live.mode.agent.running = ""
        await live.until(lambda: not live.mode.on)


@pytest.mark.parametrize(("value", "seconds"), [("60", 60.0), ("", 0.0), ("0", 0.0), ("-5", 0.0), ("soon", 0.0)])
def test_the_setting(monkeypatch, value, seconds):
    monkeypatch.setenv("TANDEM_REST_S", value)
    assert rest_seconds() == seconds


def test_the_screen_names_the_shortcut_that_was_chosen(monkeypatch):
    def off():
        strip = Strip(lambda *_: SimpleNamespace(cancel=lambda: None))
        strip.handle(LiveState("listening"))
        strip.handle(LiveState("off"))
        return strip.message()

    monkeypatch.delenv("TANDEM_SHORTCUT", raising=False)
    assert "⌃⌥Space" in off()["text"]
    monkeypatch.setenv("TANDEM_SHORTCUT", "⌃⌥T")
    assert "⌃⌥T" in off()["text"] and "⌃⌥T" in capsule(off()).hint
