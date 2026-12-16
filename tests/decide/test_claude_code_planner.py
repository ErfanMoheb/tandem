"""The Claude Code planner against a fake `claude` (tests/decide/fake_claude.py): streaming over
one long-lived process, screenshots, usage, the process dying, cut-off answers, a missing program,
and `tandem check-key claude-code`. Nothing here runs the real Claude Code."""

from __future__ import annotations

import asyncio
import contextlib
import json
import sys
from pathlib import Path

import pytest

from tandem.core.interfaces import ChatMessage
from tandem.decide.planners import make_planner
from tandem.decide.planners.claude_code import (
    LIMIT,
    NOT_INSTALLED,
    NOT_SIGNED_IN,
    ClaudeCodeError,
    ClaudeCodePlanner,
    find_claude,
)
from tandem.interface import check_key, cli

FAKE = Path(__file__).with_name("fake_claude.py")
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 16
SYSTEM = ChatMessage("system", "You are Tandem.")


@pytest.fixture
def fake(tmp_path):
    """A `claude` program in tmp_path, its log, and the env that selects it."""
    binary = tmp_path / "claude"
    binary.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{FAKE}" "$@"\n')
    binary.chmod(0o755)
    logfile = tmp_path / "log.jsonl"

    def make(mode: str = "ok", **kw) -> ClaudeCodePlanner:
        env = {"PATH": "/usr/bin:/bin", "TANDEM_CLAUDE_BIN": str(binary), "FAKE_CLAUDE_MODE": mode,
               "FAKE_CLAUDE_LOG": str(logfile), "FAKE_CLAUDE_STATE": str(tmp_path / "died"),
               "ANTHROPIC_API_KEY": "sk-ant-not-for-claude-code"}
        return ClaudeCodePlanner(kw.pop("model", "sonnet"), env=env, workdir=str(tmp_path / "work"), **kw)

    def log() -> list[dict]:
        return [json.loads(line) for line in logfile.read_text().splitlines()] if logfile.exists() else []

    (tmp_path / "work").mkdir()
    make.log = log  # type: ignore[attr-defined]
    make.binary = binary  # type: ignore[attr-defined]
    return make


async def collect(planner, messages) -> str:
    return "".join([c async for c in planner.stream(messages)])


def starts(log: list[dict]) -> list[dict]:
    return [e for e in log if "argv" in e]


def users(log: list[dict]) -> list[dict]:
    return [e for e in log if e.get("type") == "user"]


async def test_streams_turns_over_one_process_sending_only_what_is_new(fake):
    p = fake()
    conv = [SYSTEM, ChatMessage("user", "open notes please")]
    chunks = [c async for c in p.stream(conv)]
    assert len(chunks) > 1 and "".join(chunks) == 'say "turn 1: 0 images: open notes please"\n'
    conv += [ChatMessage("assistant", "say ok"), ChatMessage("user", "now close it")]
    assert await collect(p, conv) == 'say "turn 2: 0 images: now close it"\n'
    log = fake.log()
    assert len(starts(log)) == 1  # one long-lived process
    argv = starts(log)[0]["argv"]
    for flag in ("-p", "--include-partial-messages", "--strict-mcp-config", "--no-session-persistence"):
        assert flag in argv
    assert argv[argv.index("--model") + 1] == "sonnet"
    assert argv[argv.index("--tools") + 1] == "" and argv[argv.index("--setting-sources") + 1] == ""
    assert argv[argv.index("--effort") + 1] == "low"
    assert "--system-prompt-file" in argv  # the help text says the file form exists
    assert not starts(log)[0]["has_api_key"]  # Claude Code uses its own sign-in, not Tandem's key
    second = users(log)[1]["message"]["content"]
    assert [b["text"] for b in second] == ["now close it"]  # not the whole history again
    assert p.resolved_model == "claude-sonnet-5-5"
    await p.aclose()


async def test_screenshots_go_as_base64_image_blocks(fake):
    p = fake()
    assert "1 images" in await collect(p, [SYSTEM, ChatMessage("user", "what is this", [PNG])])
    block = users(fake.log())[0]["message"]["content"][1]
    assert block["type"] == "image" and block["source"]["media_type"] == "image/png"
    assert block["source"]["type"] == "base64" and block["source"]["data"]
    await p.aclose()


async def test_usage_comes_from_the_result_event(fake):
    p = fake()
    await collect(p, [SYSTEM, ChatMessage("user", "hi")])
    assert p.last_usage == {"input": 3, "cache_read": 4000, "cache_write": 50, "output": 12}
    await p.aclose()


async def test_a_history_that_does_not_continue_starts_a_new_process_with_all_of_it(fake):
    p = fake()
    await collect(p, [SYSTEM, ChatMessage("user", "first task")])
    trimmed = [SYSTEM, ChatMessage("user", "second task")]  # e.g. a new conversation
    await collect(p, trimmed + [ChatMessage("assistant", "say a"), ChatMessage("user", "and more")])
    log = fake.log()
    assert len(starts(log)) == 2
    texts = [b["text"] for b in users(log)[1]["message"]["content"] if b["type"] == "text"]
    assert any("Earlier in this conversation" in t for t in texts)
    assert "You wrote:\nsay a" in texts and texts[-1] == "and more"
    await p.aclose()


async def test_another_system_prompt_gets_its_own_process(fake):
    p = fake()
    await collect(p, [SYSTEM, ChatMessage("user", "a")])
    await collect(p, [ChatMessage("system", "You are the talker."), ChatMessage("user", "b")])
    await collect(p, [SYSTEM, ChatMessage("user", "a"), ChatMessage("assistant", "x"), ChatMessage("user", "c")])
    assert len(starts(fake.log())) == 2
    await p.aclose()


async def test_process_death_before_any_text_restarts_once(fake):
    p = fake("die-once")
    assert "turn 1" in await collect(p, [SYSTEM, ChatMessage("user", "hello")])
    assert len(starts(fake.log())) == 2
    await p.aclose()


async def test_process_that_keeps_dying_is_a_plain_error(fake):
    p = fake("die-always")
    with pytest.raises(ClaudeCodeError, match="stopped while answering"):
        await collect(p, [SYSTEM, ChatMessage("user", "hello")])
    assert len(starts(fake.log())) == 2  # one restart, no more
    await p.aclose()


async def test_death_after_text_is_not_retried(fake):
    p = fake("die-mid")
    got: list[str] = []
    with pytest.raises(ClaudeCodeError, match="stopped while answering"):
        async for c in p.stream([SYSTEM, ChatMessage("user", "hello")]):
            got.append(c)
    assert "".join(got) == 'say "half' and len(starts(fake.log())) == 1
    await p.aclose()


async def test_a_cut_off_answer_is_interrupted_and_the_process_kept(fake):
    p = fake("slow")
    conv = [SYSTEM, ChatMessage("user", "count")]
    agen = p.stream(conv)
    got = [await agen.__anext__() for _ in range(3)]
    await agen.aclose()
    assert got == ["0\n", "1\n", "2\n"]
    # The next turn waits for the interrupted one to finish, then continues the same process.
    conv += [ChatMessage("assistant", "0\n1\n2"), ChatMessage("user", "go on")]
    agen = p.stream(conv)
    assert await agen.__anext__() == "0\n"
    await agen.aclose()
    assert any(e.get("type") == "control_request" and e["request"]["subtype"] == "interrupt"
               for e in fake.log())
    assert len(starts(fake.log())) == 1
    assert users(fake.log())[1]["message"]["content"][0]["text"] == "go on"
    await p.aclose()


async def test_task_cancel_also_interrupts(fake):
    p = fake("slow")
    first = asyncio.Event()

    async def consume():
        async for _ in p.stream([SYSTEM, ChatMessage("user", "count")]):
            first.set()

    task = asyncio.create_task(consume())
    await first.wait()
    task.cancel()
    with contextlib.suppress(asyncio.CancelledError):
        await task
    assert p._sessions and next(iter(p._sessions.values())).dirty  # interrupt sent, result awaited
    await p.aclose()


async def test_no_answer_within_the_timeout_is_a_plain_error(fake):
    p = fake("hang", timeout_s=0.5)
    with pytest.raises(ClaudeCodeError, match="did not answer within"):
        await collect(p, [SYSTEM, ChatMessage("user", "hello")])
    assert not p._sessions  # the hung process was stopped
    await p.aclose()


@pytest.mark.parametrize(("mode", "message"), [("signed-out", NOT_SIGNED_IN), ("limit", LIMIT)])
async def test_claude_code_errors_are_plain_sentences(fake, mode, message):
    p = fake(mode)
    got: list[str] = []
    with pytest.raises(ClaudeCodeError) as e:
        async for c in p.stream([SYSTEM, ChatMessage("user", "hello")]):
            got.append(c)
    assert str(e.value) == message and got == []  # "Not logged in" never reaches the runner
    await p.aclose()


async def test_missing_program(tmp_path):
    env = {"PATH": str(tmp_path), "TANDEM_CLAUDE_BIN": str(tmp_path / "nope")}
    assert find_claude(env) is None
    p = ClaudeCodePlanner("sonnet", env=env, workdir=str(tmp_path))
    with pytest.raises(ClaudeCodeError) as e:
        await collect(p, [SYSTEM, ChatMessage("user", "hello")])
    assert str(e.value) == NOT_INSTALLED


def test_factory_specs():
    assert make_planner("claude-code", env={}).model == "sonnet"
    p = make_planner("claude-code:opus", env={"TANDEM_EFFORT": "medium"})
    assert isinstance(p, ClaudeCodePlanner) and p.name == "claude-code:opus" and p.effort == "medium"
    assert make_planner("claude-code:claude-haiku-5-5", env={}).model == "claude-haiku-5-5"


# ---------------------------------------------------------------- check-key claude-code


async def test_check_reports_the_model(fake):
    env = {"TANDEM_CLAUDE_BIN": str(fake.binary), "FAKE_CLAUDE_MODE": "ok", "PATH": "/usr/bin:/bin"}
    result = await check_key.check("claude-code", "", env=env)
    assert result == {"ok": True, "model": "claude-sonnet-5-5"}
    result = await check_key.check("claude-code:haiku", "", env=env)
    assert result == {"ok": True, "model": "claude-haiku-5-5"}


async def test_check_not_signed_in_and_not_installed(fake, tmp_path):
    env = {"TANDEM_CLAUDE_BIN": str(fake.binary), "FAKE_CLAUDE_MODE": "signed-out", "PATH": "/usr/bin:/bin"}
    result = await check_key.check("claude-code", "", env=env)
    assert result == {"ok": False, "reason": "not-signed-in", "message": NOT_SIGNED_IN}
    result = await check_key.check("claude-code", "", env={"TANDEM_CLAUDE_BIN": str(tmp_path / "x"),
                                                            "PATH": str(tmp_path)})
    assert result == {"ok": False, "reason": "not-installed", "message": NOT_INSTALLED}


def test_check_key_command_needs_no_key_on_stdin(monkeypatch, capsys, fake):
    monkeypatch.setenv("TANDEM_CLAUDE_BIN", str(fake.binary))
    monkeypatch.setenv("FAKE_CLAUDE_MODE", "ok")
    monkeypatch.setattr("sys.stdin.readline", lambda: pytest.fail("read stdin"), raising=False)
    monkeypatch.setattr("getpass.getpass", lambda *a: pytest.fail("asked for a key"))
    assert cli.main(["check-key", "claude-code"]) == 0
    assert json.loads(capsys.readouterr().out) == {"ok": True, "model": "claude-sonnet-5-5"}
