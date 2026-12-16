"""Claude Code as the planner: `claude-code:<model>` (sonnet, opus, haiku, or a full model id).

Tandem runs the official `claude` program that is already installed and signed in on this Mac,
in headless mode, so the planner uses the owner's Claude plan (and its limits) instead of an API
key. Tandem never reads Claude Code's sign-in or settings: the program handles its own.

One long-lived process per conversation (per system prompt):

    claude -p --input-format stream-json --output-format stream-json --verbose
           --include-partial-messages --model <m> --system-prompt-file <file> --tools ""
           --strict-mcp-config --setting-sources "" --no-session-persistence
           --disable-slash-commands --effort low

Flags this version of `claude --help` does not list are left out. Each turn writes ONE stream-json
user message (text, screenshots as base64 image blocks) and streams the text deltas back. Claude
Code keeps the conversation, so a later turn sends only what is new since the last answer. When
the runner's history no longer continues the process's (trimmed, a new task, another system
prompt), a new process starts and gets the whole history in its first message.

- Usage comes from the turn's `result` event (from the stream events when an answer is cut off).
- A cut-off answer (aclose()/cancel) sends an `interrupt` control request at once; the next turn
  waits for that turn's `result` before writing, and starts a new process if it does not come.
- The process dying before any text: one restart with the full history, then a plain error.
- No event for `timeout_s`: the process is stopped and a plain error raised.
- ANTHROPIC_API_KEY / ANTHROPIC_AUTH_TOKEN / ANTHROPIC_BASE_URL are not passed on, so Claude Code
  uses its own sign-in (the plan), not Tandem's API key.
- Claude Code adds ~500 tokens of its own context (date, environment) to every conversation.
- `max_tokens` is not enforced: Claude Code has no per-request limit.
"""

from __future__ import annotations

import asyncio
import contextlib
import hashlib
import itertools
import json
import logging
import os
import shutil
import tempfile
from collections import deque
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ...core.interfaces import ChatMessage, Planner
from .base import image_media_type, png_b64, system_text

log = logging.getLogger(__name__)

DEFAULT_MODEL = "sonnet"
# Tandem.app started from Finder has a short PATH: also look where the installers put `claude`.
_USUAL_PLACES = ("~/.local/bin/claude", "~/.claude/local/claude", "/opt/homebrew/bin/claude",
                 "/usr/local/bin/claude")
_DROP_ENV = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL")
_OPTIONAL_FLAGS: tuple[tuple[str, ...], ...] = (
    ("--include-partial-messages",),
    ("--tools", ""),
    ("--strict-mcp-config",),
    ("--setting-sources", ""),
    ("--no-session-persistence",),
    ("--disable-slash-commands",),
)

NOT_INSTALLED = ("Claude Code is not installed on this Mac. Install it from claude.com/claude-code, "
                 "sign in once by running claude in Terminal, then try again "
                 "(or set TANDEM_CLAUDE_BIN to the claude program).")
NOT_SIGNED_IN = "Claude Code is not signed in. Run claude in Terminal, sign in, then try again."
LIMIT = "Your Claude plan's usage limit is reached for now. Try again later, or choose another planner."
_DRAIN_S = 5.0  # how long a cut-off answer may take to stop before its process is replaced

_help_cache: dict[str, str] = {}


class ClaudeCodeError(RuntimeError):
    """A plain sentence for the user; never a quote of Claude Code's sign-in."""


def find_claude(env: dict[str, str] | None = None) -> str | None:
    """TANDEM_CLAUDE_BIN, else `claude` on PATH, else the usual install places."""
    env = dict(os.environ) if env is None else env
    named = (env.get("TANDEM_CLAUDE_BIN") or "").strip()
    if named:
        path = os.path.expanduser(named)
        if os.sep not in path:
            return shutil.which(path, path=env.get("PATH"))
        return path if os.path.isfile(path) and os.access(path, os.X_OK) else None
    found = shutil.which("claude", path=env.get("PATH"))
    if found:
        return found
    for place in _USUAL_PLACES:
        path = os.path.expanduser(place)
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return None


def child_env(env: dict[str, str] | None = None) -> dict[str, str]:
    env = dict(os.environ) if env is None else dict(env)
    for name in _DROP_ENV:
        env.pop(name, None)
    return env


async def help_text(binary: str) -> str:
    """`claude --help` (about 20 ms), once per program, to leave out flags it does not have."""
    if binary not in _help_cache:
        proc = await asyncio.create_subprocess_exec(binary, "--help", stdin=asyncio.subprocess.DEVNULL,
                                                    stdout=asyncio.subprocess.PIPE,
                                                    stderr=asyncio.subprocess.DEVNULL)
        try:
            out, _ = await asyncio.wait_for(proc.communicate(), 10)
        except TimeoutError:
            with contextlib.suppress(ProcessLookupError):
                proc.kill()
            out = b""
        _help_cache[binary] = out.decode("utf-8", "replace")
    return _help_cache[binary]


def build_command(binary: str, model: str, help_: str, *, system_file: str | None, system: str,
                  effort: str = "") -> list[str]:
    cmd = [binary, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
           "--model", model]
    if system_file:
        cmd += ["--system-prompt-file", system_file]
    elif system:
        cmd += ["--system-prompt", system]
    for flag in _OPTIONAL_FLAGS:
        if flag[0] in help_:
            cmd += list(flag)
    if effort and "--effort" in help_:
        cmd += ["--effort", effort]
    return cmd


def content_blocks(messages: list[ChatMessage]) -> list[dict[str, Any]]:
    """One user message's content. More than one message (a new process catching up, or a turn
    that was recorded without asking the model) is written out as a transcript first."""
    blocks: list[dict[str, Any]] = []

    def add(m: ChatMessage, label: str = "") -> None:
        blocks.append({"type": "text", "text": f"{label}{m.text}" if m.text else (label or "(empty)")})
        for img in m.images if m.role == "user" else []:
            blocks.append({"type": "image", "source": {"type": "base64", "media_type": image_media_type(img),
                                                       "data": png_b64(img)}})

    *earlier, last = messages
    if earlier:
        blocks.append({"type": "text", "text": "(Earlier in this conversation, for context. Your own earlier "
                                               "answers are marked \"You wrote:\".)"})
        for m in earlier:
            add(m, "You wrote:\n" if m.role == "assistant" else "")
        blocks.append({"type": "text", "text": "(Now:)"})
    add(last, "You wrote:\n" if last.role == "assistant" else "")
    return blocks


def _usage(u: dict[str, Any] | None) -> dict[str, int] | None:
    if not u:
        return None
    def n(name: str) -> int:
        return int(u.get(name) or 0)
    return {"input": n("input_tokens"), "cache_read": n("cache_read_input_tokens"),
            "cache_write": n("cache_creation_input_tokens"), "output": n("output_tokens")}


def explain(result: dict[str, Any], error: str = "", model: str = "") -> str:
    """The `result` event of a failed turn as one plain sentence."""
    api_error = str(result.get("api_error") or "")
    status = result.get("api_error_status")
    text = str(result.get("result") or "").strip()
    if error == "authentication_failed" or api_error in ("no_credential", "authentication_failed") \
            or status == 401 or "Not logged in" in text:
        return NOT_SIGNED_IN
    if error == "rate_limit" or api_error == "rate_limit" or status == 429 or "limit reached" in text.lower():
        return LIMIT
    if status == 404 or "model" in text.lower() and ("not found" in text.lower() or "invalid" in text.lower()):
        return f"Claude Code cannot use the model {model!r}: try sonnet, opus or haiku."
    if text:
        return f"Claude Code could not answer: {text[:200]}"
    return "Claude Code could not answer right now. Try again in a minute."


def _head(conv: list[ChatMessage]) -> str:
    """What identifies a conversation: the start of its first message, before any screen listing
    (the runner later replaces old listings with a stub, which must not look like a new one)."""
    return conv[0].text.split("Screen:", 1)[0][:300] if conv else ""


class _Died(Exception):
    pass


@dataclass
class _Session:
    proc: asyncio.subprocess.Process
    system: str
    system_file: str | None
    partial: bool  # text arrives as deltas (--include-partial-messages)
    roles: list[str] = field(default_factory=list)  # the conversation the process holds, by role
    head: str = ""  # the start of its first message
    dirty: bool = False  # an answer was cut off: its `result` is still to come
    open_turn: bool = False  # a user message was written and its `result` not read yet
    stderr: deque[str] = field(default_factory=lambda: deque(maxlen=20))
    model: str = ""  # the model id Claude Code reports
    _ids: itertools.count = field(default_factory=lambda: itertools.count(1))
    _stderr_task: asyncio.Task[None] | None = None

    @property
    def alive(self) -> bool:
        return self.proc.returncode is None

    def continues(self, conv: list[ChatMessage]) -> bool:
        n = len(self.roles)
        return len(conv) > n and [m.role for m in conv[:n]] == self.roles and (not n or _head(conv) == self.head)

    def write(self, obj: dict[str, Any]) -> None:
        """Synchronous on purpose: usable from a `finally` that is being cancelled."""
        assert self.proc.stdin is not None
        self.proc.stdin.write((json.dumps(obj) + "\n").encode())

    def interrupt(self) -> None:
        with contextlib.suppress(Exception):
            self.write({"type": "control_request", "request_id": f"tandem-{next(self._ids)}",
                        "request": {"subtype": "interrupt"}})
        self.dirty = True

    async def read(self, timeout: float) -> dict[str, Any]:
        assert self.proc.stdout is not None
        while True:
            line = await asyncio.wait_for(self.proc.stdout.readline(), timeout)
            if not line:
                with contextlib.suppress(Exception):
                    await asyncio.wait_for(self.proc.wait(), 2)
                raise _Died(self.proc.returncode)
            try:
                return json.loads(line)
            except json.JSONDecodeError:
                log.debug("claude-code: not JSON: %.200s", line)

    async def drain(self) -> bool:
        """Read up to the `result` of the turn that was cut off."""
        try:
            async with asyncio.timeout(_DRAIN_S):
                while (await self.read(_DRAIN_S)).get("type") != "result":
                    pass
        except (TimeoutError, _Died):
            return False
        self.dirty = self.open_turn = False
        return True

    def kill(self) -> None:
        if self.alive:
            with contextlib.suppress(ProcessLookupError):
                self.proc.kill()
        if self._stderr_task is not None:
            self._stderr_task.cancel()
        if self.system_file:
            with contextlib.suppress(OSError):
                os.unlink(self.system_file)


class ClaudeCodePlanner(Planner):
    """Example: `ClaudeCodePlanner("sonnet")`. `binary` overrides TANDEM_CLAUDE_BIN / PATH."""

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        *,
        binary: str | None = None,
        env: dict[str, str] | None = None,
        name: str | None = None,
        effort: str = "low",
        timeout_s: float = 90.0,
        max_sessions: int = 3,
        workdir: str | None = None,
    ) -> None:
        """`timeout_s`: the longest wait for any event while answering. `max_sessions`: processes
        kept at once (one per system prompt: the planner, a talker, a reflection)."""
        self.model = model or DEFAULT_MODEL
        self.name = name or f"claude-code:{self.model}"
        self.env = dict(os.environ) if env is None else dict(env)
        self.binary = binary
        self.effort = effort
        self.timeout_s = timeout_s
        self.max_sessions = max_sessions
        self.workdir = workdir
        self._sessions: dict[str, _Session] = {}
        self._locks: dict[str, asyncio.Lock] = {}
        self._dead: list[_Session] = []  # stopped, still to be reaped
        self.resolved_model = ""  # what Claude Code reported in its init event

    last_usage: dict[str, int] | None = None

    # ------------------------------------------------------------ processes

    def _binary(self) -> str:
        found = self.binary or find_claude(self.env)
        if not found:
            raise ClaudeCodeError(NOT_INSTALLED)
        return found

    def _dir(self) -> str:
        """An empty folder of our own as the working directory: no project's files or CLAUDE.md."""
        if self.workdir is None:
            path = Path(tempfile.gettempdir()) / f"tandem-claude-code-{os.getuid()}"
            path.mkdir(mode=0o700, exist_ok=True)
            self.workdir = str(path)
        return self.workdir

    async def _spawn(self, system: str) -> _Session:
        binary = self._binary()
        help_ = await help_text(binary)
        system_file = None
        if system and ("system-prompt-file" in help_ or "system-prompt[-file]" in help_):
            fd, system_file = tempfile.mkstemp(prefix="system-", suffix=".txt", dir=self._dir())
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(system)
        cmd = build_command(binary, self.model, help_, system_file=system_file, system=system, effort=self.effort)
        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE, env=child_env(self.env), cwd=self._dir(), limit=2**24)
        except OSError as e:
            if system_file:
                os.unlink(system_file)
            raise ClaudeCodeError(NOT_INSTALLED) from e
        s = _Session(proc, system, system_file, partial="--include-partial-messages" in cmd)
        s._stderr_task = asyncio.create_task(self._collect_stderr(s))
        return s

    @staticmethod
    async def _collect_stderr(s: _Session) -> None:
        assert s.proc.stderr is not None
        with contextlib.suppress(Exception):
            async for line in s.proc.stderr:
                s.stderr.append(line.decode("utf-8", "replace").rstrip())

    def _forget(self, key: str) -> None:
        s = self._sessions.pop(key, None)
        if s is not None:
            s.kill()
            self._dead.append(s)

    async def _prepare(self, key: str, system: str, conv: list[ChatMessage]) -> tuple[_Session, list[ChatMessage]]:
        s = self._sessions.get(key)
        if s is not None and s.alive and s.continues(conv) and (not s.dirty or await s.drain()):
            return s, conv[len(s.roles):]
        if s is not None:
            self._forget(key)
        while len(self._sessions) >= self.max_sessions:
            self._forget(next(iter(self._sessions)))  # the oldest
        s = await self._spawn(system)
        self._sessions[key] = s
        return s, conv

    async def aclose(self) -> None:
        """Stop every process and wait for them to exit."""
        for key in list(self._sessions):
            self._forget(key)
        dead, self._dead = self._dead, []
        for s in dead:
            with contextlib.suppress(Exception):
                await asyncio.wait_for(s.proc.wait(), 5)

    def close(self) -> None:
        for key in list(self._sessions):
            self._forget(key)

    # ------------------------------------------------------------ one turn

    async def stream(self, messages: list[ChatMessage], *, max_tokens: int = 800) -> AsyncIterator[str]:
        system = system_text(messages)
        conv = [m for m in messages if m.role != "system"] or [ChatMessage("user", "(start)")]
        key = hashlib.sha256(system.encode()).hexdigest()
        lock = self._locks.setdefault(key, asyncio.Lock())
        self.last_usage = None
        async with lock:
            for attempt in (0, 1):
                s, new = await self._prepare(key, system, conv)
                yielded = False
                usage: dict[str, Any] = {}
                try:
                    s.write({"type": "user", "message": {"role": "user", "content": content_blocks(new)},
                             "parent_tool_use_id": None, "session_id": ""})
                    s.open_turn = True
                    assert s.proc.stdin is not None
                    await s.proc.stdin.drain()
                    async with contextlib.aclosing(self._answer(s, usage)) as answer:
                        async for text in answer:
                            yielded = True
                            yield text
                    return
                except _Died as e:
                    self._forget(key)
                    tail = " | ".join(list(s.stderr)[-3:])
                    log.warning("claude-code stopped (exit %s) %s", e.args[0] if e.args else "?", tail[:300])
                    if yielded or attempt:
                        raise ClaudeCodeError(f"Claude Code stopped while answering (exit code {s.proc.returncode})."
                                              ) from None
                except (BrokenPipeError, ConnectionResetError):
                    self._forget(key)
                    if yielded or attempt:
                        raise ClaudeCodeError("Claude Code stopped while answering.") from None
                except TimeoutError:
                    self._forget(key)
                    raise ClaudeCodeError(f"Claude Code did not answer within {self.timeout_s:.0f} s.") from None
                finally:
                    if self.last_usage is None:
                        self.last_usage = _usage(usage) if usage else None
                    if key in self._sessions and self._sessions[key] is s:
                        if s.open_turn and s.alive and not s.dirty:
                            # cut off (aclose/cancel): stop the answer, keep the process
                            s.interrupt()
                        s.roles, s.head = [m.role for m in conv] + ["assistant"], _head(conv)

    async def _answer(self, s: _Session, usage: dict[str, Any]) -> AsyncIterator[str]:
        error = ""
        while True:
            ev = await s.read(self.timeout_s)
            kind = ev.get("type")
            if kind == "stream_event":
                e = ev.get("event") or {}
                et = e.get("type")
                if et == "content_block_delta":
                    d = e.get("delta") or {}
                    if d.get("type") == "text_delta" and d.get("text"):
                        yield d["text"]
                elif et == "message_start":
                    usage.update((e.get("message") or {}).get("usage") or {})
                elif et == "message_delta":
                    usage.update({k: v for k, v in (e.get("usage") or {}).items() if v})
            elif kind == "assistant":
                msg = ev.get("message") or {}
                if ev.get("error") or msg.get("model") == "<synthetic>":
                    error = str(ev.get("error") or error)
                    continue
                if not s.partial:  # no deltas from this version: the whole block at once
                    for block in msg.get("content") or []:
                        if block.get("type") == "text" and block.get("text"):
                            yield block["text"]
            elif kind == "system" and ev.get("subtype") == "init":
                s.model = self.resolved_model = str(ev.get("model") or "")
            elif kind == "result":
                s.dirty = s.open_turn = False
                if ev.get("is_error") or ev.get("subtype") not in (None, "success"):
                    self.last_usage = _usage(usage) if usage else None
                    raise ClaudeCodeError(explain(ev, error, self.model))
                self.last_usage = _usage(ev.get("usage")) or (_usage(usage) if usage else None)
                return

    async def warm(self) -> None:
        """Find the program and read its flags; the process itself starts with the first turn,
        when the system prompt is known."""
        with contextlib.suppress(Exception):
            await help_text(self._binary())
