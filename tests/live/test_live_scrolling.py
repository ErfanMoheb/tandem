""""Keep scrolling": goes on by itself until the user says something else."""

from __future__ import annotations

import pytest
from test_live_typed import Desk

from tandem.core.protocol import format_action, parse_line
from tandem.core.types import ActionKind
from tandem.decide import runner as runner_module
from tandem.decide.prompt import build_system_prompt
from tandem.decide.router import RuleRouter
from tandem.live.conductor import scroll_pace


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(runner_module, "SCROLL_EVERY_MS", 50.0)


def scrolls(d):
    return [a for a in d.platform.performed if a.kind == ActionKind.SCROLL]


@pytest.mark.parametrize("said, way", [
    ("keep scrolling", "down"), ("Keep scrolling down.", "down"), ("keep scrolling up", "up"),
    ("scroll down slowly", "down"), ("scroll slowly", "down"), ("scroll down until I say stop", "down"),
    ("scroll the page until I tell you to stop", "down"), ("please keep on scrolling", "down"),
    ("scroll down and don't stop", "down"), ("auto scroll", "down"), ("continue scrolling", "down"),
    ("آروم برو پایین", "down"), ("اسکرول کن تا بگم وایسا", "down"), ("همینجوری برو بالا", "up"),
])
def test_the_ways_to_say_it(said, way):
    (action,) = RuleRouter().route(said, None).actions
    assert (action.kind, action.direction, action.shape) == (ActionKind.SCROLL, way, "nonstop")


@pytest.mark.parametrize("said", ["scroll down", "scroll down a bit", "scroll up 5"])
def test_an_ordinary_scroll_still_ends(said):
    (action,) = RuleRouter().route(said, None).actions
    assert action.shape == ""


def test_the_planner_can_write_it():
    action = parse_line("scroll down nonstop on #e5")
    assert (action.shape, action.amount) == ("nonstop", 1)
    assert format_action(action) == "scroll down nonstop on #e5"
    assert format_action(parse_line("scroll up 4")) == "scroll up 4"
    assert "nonstop" in build_system_prompt()


@pytest.mark.parametrize("said, times", [
    ("faster", 1.8), ("Go faster.", 1.8), ("a bit faster", 1.8), ("speed up", 1.8), ("تندتر", 1.8), ("یکم سریع‌تر برو", 1.8),
    ("slower", 1 / 1.8), ("slow down", 1 / 1.8), ("too fast", 1 / 1.8), ("آروم‌تر", 1 / 1.8), ("یواش تر", 1 / 1.8),
    ("open the faster one", None), ("scroll down", None),
])
def test_faster_and_slower(said, times):
    assert scroll_pace(said) == times


async def test_it_goes_on_until_stop():
    async with Desk() as d:
        await d.mode.typed("keep scrolling")
        await d.until(lambda: len(scrolls(d)) >= 4)
        await d.mode.stop_task()
        await d.quiet()
        n = len(scrolls(d))
        assert not d.agent.scrolling()
        await d.mode.typed("scroll up 2")
        await d.quiet()
        assert [(a.direction, a.amount) for a in scrolls(d)[n:]] == [("up", 2)]


@pytest.mark.parametrize("heard", ["open Notes", "یادداشت‌ها رو باز کن"])
async def test_the_next_request_ends_it_and_is_done(heard):
    async with Desk() as d:
        await d.mode.typed("scroll down slowly")
        await d.until(lambda: len(scrolls(d)) >= 2)
        await d.conductor.hear(heard)
        await d.until(lambda: any(a.kind == ActionKind.OPEN for a in d.platform.performed))
        await d.quiet()
        assert d.platform.performed[-1].text.lower() == "notes"


async def test_talk_in_the_room_does_not_end_it_and_faster_changes_its_pace():
    async with Desk() as d:
        await d.mode.typed("keep scrolling")
        await d.until(d.agent.scrolling)
        for said in ("oh, good, looks good", "uh"):
            assert await d.conductor.hear(said) == "ignore"
        assert d.agent.scrolling()
        runner = d.agent._session
        before = runner.scroll_every_ms
        runner.scroll_every_ms = 400.0
        assert await d.conductor.hear("faster") == "pace"
        assert runner.scroll_every_ms == pytest.approx(400 / 1.8) and before == 50
        assert await d.conductor.hear("آروم‌تر") == "pace"
        assert runner.scroll_every_ms == pytest.approx(400)
        assert d.agent.scrolling()


async def test_it_does_not_go_on_for_ever(monkeypatch):
    monkeypatch.setattr(runner_module, "SCROLL_LIMIT_MS", 120.0)
    async with Desk() as d:
        await d.mode.typed("keep scrolling")
        await d.until(lambda: len(scrolls(d)) >= 1)
        await d.quiet()
        assert 1 <= len(scrolls(d)) <= 5


async def test_a_guess_from_half_a_sentence_does_not_start_it():
    async with Desk() as d:
        assert d.conductor.harmless("scroll down")
        assert not d.conductor.harmless("keep scrolling")


async def test_how_they_want_things_done_goes_with_every_request(monkeypatch):
    from tandem.agent import build_agent

    monkeypatch.setenv("TANDEM_INSTRUCTIONS", "Use Apple Mail for email.")
    agent = build_agent("fake", planner="none")
    assert agent.instructions == "Use Apple Mail for email."
    async with Desk() as d:
        d.agent.instructions = agent.instructions + "x" * 5000
        prompt = d.agent._make_runner().system_prompt
        assert "HOW THIS USER WANTS THINGS DONE" in prompt and "Use Apple Mail for email." in prompt
        assert "x" * 2001 not in prompt
        d.agent.instructions = " "
        assert "HOW THIS USER WANTS" not in d.agent._make_runner().system_prompt
