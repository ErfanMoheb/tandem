"""Live mode: Tandem listens while it is on, acts, and can be talked to while it works.

    hotkey ──► on / off
    microphone ──► Whisper (streaming) ──► SpeechPartial / SpeechFinal
    SpeechFinal ──► Conductor ──► start / change / stop / queue / answer / continue

Off means the microphone is closed and nothing runs. The overlay shows which it is. With `rest_s`
set, it also turns itself off once nothing has been asked of it for that long.
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
import os
from collections.abc import Callable, Coroutine
from functools import partial
from typing import Any

from ..core.events import (
    ActionStarted,
    AgentSaid,
    EventBus,
    HotkeyPressed,
    LiveState,
    NeedsConfirmation,
    SpeechFinal,
    SpeechPartial,
    TaskStatus,
    Trouble,
)
from ..core.interfaces import SpeechSource
from ..core.protocol import without_typed
from ..core.types import ActionKind, now_ms
from ..decide.runner import is_stop_phrase
from ..overlay.wording import shortcut_label
from .clauses import ClauseCutter, is_command, looks_unfinished, strip_fillers
from .conductor import Conductor

log = logging.getLogger("tandem.live")

MIC_SETTINGS = "x-apple.systempreferences:com.apple.preference.security?Privacy_Microphone"


def rest_seconds() -> float:
    """TANDEM_REST_S: turn off after this long with nothing to do. 0, or anything unclear: never."""
    try:
        return max(0.0, float(os.environ.get("TANDEM_REST_S", "") or 0))
    except ValueError:
        return 0.0


_WORD_MS = 300.0  # about how long a word takes to say, when the recogniser gives only the end


class LiveMode:
    def __init__(
        self,
        agent: Any,
        conductor: Conductor,
        make_speech: Callable[[], SpeechSource],
        *,
        on_line: Callable[[str], None] | None = None,
        mic_check: Callable[[], Any] | None = None,  # async () -> problem text or None
    ) -> None:
        self.agent, self.conductor, self.make_speech = agent, conductor, make_speech
        self.bus: EventBus = agent.bus
        self.on_line = on_line or (lambda _line: None)
        self.mic_check = mic_check
        self.on = False
        self.unfinished_s = 2.5  # how long to wait for the rest of an unfinished sentence
        self.silence_s = 6.0  # no words for this long: nobody is speaking, whatever was heard last
        self.eager_s = 0.25  # a harmless command heard last runs once its words hold still this long
        self.retry_s, self.retry_most_s = 0.3, 5.0  # speech dropped out: the first wait, the longest
        self.steady_s = 2.0  # a new connection that lasts this long is a good one
        self.trouble_s, self.give_up_s = 3.0, 60.0  # without speech: say so, and stop trying
        self.rest_s = 0.0  # nothing to do for this long: close the microphone (0: never)
        self.rest_again_s = 1.0  # due while a task runs or somebody speaks: how soon to look again
        self._open_words: SpeechPartial | None = None  # heard, and not finished yet
        self._next_utterance = 0
        self._cutter = ClauseCutter()  # steps of the utterance being spoken
        self._utterance = -1  # whose words the steps handed out now are
        self._speech: asyncio.Task[None] | None = None
        self._switching = asyncio.Lock()  # the shortcut may come while it turns itself off
        self._tasks: list[asyncio.Task[Any]] = []

    async def run(self, *, start_on: bool = True) -> None:
        """Run until cancelled."""
        await self.agent.start()
        hot = self.bus.subscribe(HotkeyPressed)
        heard = self.bus.subscribe(SpeechPartial, SpeechFinal)
        log_q = self.bus.subscribe(TaskStatus, AgentSaid, ActionStarted)
        timing = self.bus.subscribe(SpeechFinal, ActionStarted)
        worked = self.bus.subscribe(LiveState, ActionStarted, AgentSaid, NeedsConfirmation)
        self._tasks = [
            asyncio.create_task(self._rest(worked)),
            asyncio.create_task(self._follow(self.bus.subscribe(SpeechPartial, SpeechFinal))),
            asyncio.create_task(self._keep_going("conductor", self.conductor.watch)),
            asyncio.create_task(self._keep_going("listening", partial(self._listen, heard))),
            asyncio.create_task(self._log(log_q)),
            # end of speech -> first action, the number Gate 1 is judged on
            asyncio.create_task(self.agent._time_speech_to_action(timing)),
        ]
        try:
            if start_on:
                await self.turn_on()
            else:
                self.bus.publish(LiveState("off"))
            while True:
                want = (await hot.get()).name  # "toggle", or what it should be: "on", "off"
                # (with the microphone off a typed request may be running: a toggle stops that)
                busy = self.on or bool(self.agent.running_instruction())
                await (self.turn_on() if want == "on" or want != "off" and not busy else self.turn_off())
        finally:
            await self.turn_off(announce=False)
            for t in self._tasks:
                t.cancel()
            await asyncio.gather(*self._tasks, return_exceptions=True)

    async def typed(self, text: str) -> str:
        """A request written in the app's box, with the microphone on or off. It belongs to the same
        conversation as what is said. Returns the decision (for logs and tests)."""
        said = text.strip()
        if not said:
            if not self.agent.pasted.waiting:
                return ""
            said = "I have pasted something for you."
        self.conductor.speaking(True)  # the hand that goes from the keys to the mouse is not taking over
        try:
            cutter = ClauseCutter()
            steps = cutter.finish(said) if "\n" not in said and is_command(said) else []
            if len(steps) > 1 and not self.conductor.is_answer(said) and all(map(self.conductor.by_rule, steps)):
                decision = await self.conductor.hear(steps[0], whole=False, typed=True)
                for i, step in enumerate(steps[1:], 1):
                    await self.conductor.hear_more(step, steps[:i])
            else:
                decision = await self.conductor.hear(said, typed=True)
        finally:
            self.conductor.speaking(False)
        self.on_line(f"typed ({len(said)} characters) -> {decision}")
        return decision

    async def stop_task(self) -> None:
        """Stop what is being done and what waits behind it. The microphone stays as it is."""
        self.conductor.speaking(False)
        await self.conductor.hear("stop", typed=True)
        self.on_line("stopped from the window")

    async def turn_on(self) -> None:
        async with self._switching:
            await self._turn_on()

    async def turn_off(self, *, announce: bool = True) -> None:
        async with self._switching:
            await self._turn_off(announce)

    async def _turn_on(self) -> None:
        if self.on:
            return
        if self.mic_check is not None:
            problem = await self.mic_check()
            if problem:  # never claim to be listening when nothing can be heard
                self.on_line(f"NOT listening: {problem}")
                self.bus.publish(LiveState("off"))
                self.bus.publish(AgentSaid("I can't hear anything: the microphone is blocked."))
                self.bus.publish(Trouble("I can't hear: the microphone is blocked.", "Allow Tandem to use it, then turn "
                                         "me on again.", [{"label": "Open Settings", "do": "open", "value": MIC_SETTINGS}]))
                return
        self.on = True
        self._speech = asyncio.create_task(self._run_speech())
        self.bus.publish(LiveState("listening"))
        self.on_line("live mode ON: listening")

    async def _rest(self, q: asyncio.Queue[Any]) -> None:
        """Turn off when nothing has been done or said for `rest_s`. Talk that is not for Tandem
        does not count: a microphone left on beside a conversation is what this is for."""
        clock = asyncio.get_running_loop().time
        due, was_on = 0.0, False
        while True:
            if self.on and not was_on:
                due = clock() + self.rest_s
            was_on = self.on
            armed = self.on and self.rest_s > 0
            try:  # (never 0: that gives up without looking at what is waiting in the queue)
                ev = await asyncio.wait_for(q.get(), max(0.001, due - clock()) if armed else None)
            except TimeoutError:
                words = self._open_words
                speaking = words is not None and now_ms() - words.at_ms < self.silence_s * 1000
                if speaking or self.agent.running_instruction():
                    due = clock() + self.rest_again_s
                elif self.on:
                    self.on_line(f"nothing to do for {self.rest_s:g} s")
                    await self.turn_off()
                continue
            if isinstance(ev, LiveState):  # ("listening" also comes after talk that was ignored)
                was_on = was_on and ev.state != "off"
            elif not isinstance(ev, ActionStarted) or ev.action.kind not in (ActionKind.IGNORE, ActionKind.WAIT):
                due = clock() + self.rest_s

    async def _turn_off(self, announce: bool) -> None:
        was_on, self.on = self.on, False
        if self._speech is not None:
            self._speech.cancel()
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await self._speech
            self._speech = None
        self._open_words = None
        self.conductor.queue.clear()
        self.conductor.speaking(False)
        with contextlib.suppress(Exception):
            await self.agent.stop()
        if announce:
            self.bus.publish(LiveState("off"))
            if was_on:
                self.on_line("live mode OFF: microphone closed")

    async def _run_speech(self) -> None:
        """Hear until cancelled. When the source ends or fails, connect again after a short,
        growing delay; say so when that takes long, and give up in the end."""
        clock = asyncio.get_running_loop().time
        lost: float | None = None  # since when nothing is heard (None: all is well)
        said = False  # the trouble has been shown
        delay = self.retry_s
        again = 0.0  # when to connect
        source: Any = None
        run: asyncio.Task[None] | None = None
        up: float | None = None  # since when this connection is open
        try:
            while True:
                if run is None:
                    if (left := again - clock()) > 0:
                        await asyncio.sleep(min(left, 0.1))
                    else:
                        run, up = asyncio.create_task(self._hear_once(made := [])), None
                        await asyncio.sleep(0)
                        source = made[0] if made else None
                else:
                    await asyncio.wait({run}, timeout=None if lost is None else min(0.1, self.steady_s))
                    if run.done():
                        e = run.exception()
                        if isinstance(e, (PermissionError, ImportError)):  # trying again cannot help
                            return self._deaf(e)
                        log.warning("speech dropped out: %s", f"{type(e).__name__}: {e}" if e else "it ended")
                        self._keep_words()
                        run, up, problem = None, None, e
                        lost = clock() if lost is None else lost
                        again, delay = clock() + delay, min(delay * 2, self.retry_most_s)
                    elif getattr(source, "connected", True):
                        up = clock() if up is None else up
                        if lost is not None and clock() - up >= self.steady_s:
                            log.info("hearing again after %.1f s", clock() - lost)
                            if said:
                                self.bus.publish(LiveState("listening"))
                                self.on_line("hearing again")
                            lost, said, delay = None, False, self.retry_s
                if lost is None or up is not None:
                    continue
                if clock() - lost >= self.give_up_s:
                    return self._deaf(problem)
                if not said and clock() - lost >= self.trouble_s:
                    said = True
                    self.on_line("microphone problem: the speech service dropped out; trying again")
                    self.bus.publish(Trouble("I can't hear you right now.",
                                             "The speech service dropped out. I am trying to get it back."))
        finally:
            if run is not None:
                run.cancel()
                await asyncio.gather(run, return_exceptions=True)

    async def _hear_once(self, made: list[Any]) -> None:
        source = self.make_speech()
        if hasattr(source, "_next_id"):  # every source counts from 0: its words would pass for old ones
            source._next_id = self._next_utterance
        made.append(source)
        await source.run()

    def _deaf(self, e: BaseException | None) -> None:
        log.error("microphone stopped: %s", e)
        self.on_line(f"microphone problem: {f'{type(e).__name__}: {e}' if e else 'the speech service ended'}")
        self.on = False
        self.bus.publish(LiveState("off"))
        self.bus.publish(Trouble("I can't hear you right now.",
                                 f"The speech service dropped out. Press {shortcut_label()} to try again."))

    async def _follow(self, q: asyncio.Queue[Any]) -> None:
        """Remember what was heard last, at once (`_listen` may be busy with earlier words)."""
        while True:
            ev = await q.get()
            self._next_utterance = max(self._next_utterance, ev.utterance_id + 1)
            self._open_words = ev if isinstance(ev, SpeechPartial) else None

    def _keep_words(self) -> None:
        """The connection went in the middle of a sentence: what was heard of it is what was said."""
        words, self._open_words = self._open_words, None
        if words is not None and words.text.strip() and now_ms() - words.at_ms < self.silence_s * 1000:
            self.bus.publish(SpeechFinal(words.text.strip(), words.utterance_id))

    async def _keep_going(self, name: str, work: Callable[[], Coroutine[Any, Any, None]]) -> None:
        """Run `work` again when it fails: one bad event must not leave Tandem deaf."""
        while True:
            try:
                return await work()
            except Exception:
                log.exception("%s failed; going on", name)
                self.conductor.speaking(False)
                await asyncio.sleep(0.05)

    async def _listen(self, q: asyncio.Queue[Any]) -> None:
        stopped_utterance = -1
        # (kept outside: after a failure, the steps already handed out must not run again)
        cutter, cutter_id = self._cutter, self._utterance
        held = ""  # "what about the...": waiting for the rest
        speaking = False
        first_heard: dict[int, float] = {}  # when each utterance was
        clock = asyncio.get_running_loop().time
        guess: tuple[str, int, float, str, float] | None = None  # clause, words, due, text, began
        while True:
            if held or speaking or guess:
                wait = self.unfinished_s if held else self.silence_s
                if guess is not None:
                    wait = min(wait, max(0.0, guess[2] - clock()))
                try:
                    ev = await asyncio.wait_for(q.get(), wait)
                except TimeoutError:
                    if guess is not None and clock() >= guess[2]:
                        # its words have held still: do it now, while the rest is still being said
                        g, guess = guess, None
                        if cutter.eager_clause(g[3], self.conductor.harmless) == g[:2]:
                            await self._early(g[0], g[1], g[3], cutter, g[4])
                        continue
                    speaking = False
                    if not held:  # the end never came (another language, a lost connection)
                        self.conductor.speaking(False)
                        continue
                    decision = await self.conductor.hear(held)
                    self.on_line(f'heard "{held}" -> {decision}')
                    self.conductor.speaking(False)
                    held = ""
                    continue
            else:
                ev = await q.get()
            if not self.on or not ev.text.strip():
                continue
            if not isinstance(ev, SpeechPartial) or ev.utterance_id != cutter_id:
                guess = None
            if ev.utterance_id != cutter_id:
                cutter_id = self._utterance = ev.utterance_id
                self._cutter = cutter = ClauseCutter(moved=partial(self.conductor.moved, cutter_id))
            began = first_heard.setdefault(ev.utterance_id, ev.at_ms)
            if len(first_heard) > 20:
                del first_heard[next(iter(first_heard))]
            self.conductor.overheard(ev.utterance_id, ev.text)
            if isinstance(ev, SpeechPartial):
                # "stop" must not wait for the end-of-speech pause: act on the first hearing
                if is_stop_phrase(ev.text) and self.agent.running_instruction():
                    stopped_utterance = ev.utterance_id
                    await self.conductor.hear(ev.text)
                    self.on_line(f'heard "{ev.text.strip()}" -> stop (while still listening)')
                elif ev.utterance_id != stopped_utterance:
                    speaking = True
                    self.conductor.speaking(True)
                    # "Open Chrome, start YouTube": opening something is instant and harmless,
                    # so do it the moment anything follows it, before the words have settled
                    # (settling costs about a second, which is most of the sentence).
                    while (early := cutter.open_clause(ev.text, self.conductor.opens_something)) is not None:
                        cutter.take_words(*early, ev.text)
                        self._log_early(early[0])
                        await self._step(early[0], cutter, began)
                        guess = None
                    # "open Chrome" with nothing after it yet: do it as soon as its words are the
                    # same in two versions in a row, or have held still for `eager_s`, not when
                    # the recogniser finalises them (about a second later). If the final words
                    # turn out different, the cutter hands them out again and they run as said.
                    if (now := cutter.eager_clause(ev.text, self.conductor.harmless)) is None:
                        guess = None
                    elif guess is not None and guess[:2] == now:
                        guess = None
                        await self._early(*now, ev.text, cutter, began)
                    else:
                        guess = (*now, clock() + self.eager_s, ev.text, began)
                    if not ev.stable:
                        continue
                    # act on each finished step while the rest is still being said
                    # (what does not begin as a request may be talk to somebody else: the planner
                    # sees all of it together, and only harmless lines run before its end)
                    for step in cutter.feed(ev.stable) if cutter.given or is_command(ev.stable) else ():
                        await self._step(step, cutter, began)
                    # A simple command ("open Gmail on Chrome") need not wait for the next step
                    # to begin: once every word heard has settled, i.e. the speaker has paused
                    # for a moment, do it. Only commands the router can do: quick and harmless.
                    paused = ev.stable.split() == ev.text.split()
                    if paused:
                        rest = self._as_open(cutter.pending(ev.stable), cutter.given)
                        if self.conductor.is_move(rest) or (
                                len(rest.split()) >= 2 and self.conductor.quick(rest)):
                            await self._step(cutter.take_pending(ev.stable), cutter, began)
                    # the rest needs the planner: let it see the words as they come, so that it
                    # can open what is already clear
                    part = cutter.unfinished(ev.stable, paused)
                    if part is not None and await self.conductor.unfinished(f"{held} {part[0]}".strip(), part[1]):
                        cutter.shown = part[2]
                        self.conductor.drafted((cutter_id, *cutter.draft_span(ev.stable, part[2])))
                continue
            if ev.utterance_id == stopped_utterance:
                continue  # already acted on its partial
            if ev.speech_end_ms:  # (what is said reaches us up to a second later)
                began = min(began, ev.speech_start_ms or ev.speech_end_ms - _WORD_MS * len(ev.text.split()))
            before = len(cutter.given)
            rest = cutter.finish(ev.text)
            said = strip_fillers(ev.text) or ev.text
            # ("Yes. Go ahead." is one answer, not two steps)
            if before or len(cutter.given) > 1 and is_command(said) and not self.conductor.is_answer(said):
                # the first step has been done already (it must not run again here), or there are
                # several steps: the earlier ones are under way, or this one sentence held a few
                for i, step in enumerate(rest):
                    await self._step(step, cutter, began, upto=before + i)
                speaking = False
                self.conductor.speaking(False)
                continue
            if held:
                said, held = f"{held} {said}", ""
            if looks_unfinished(said) and not self.conductor.is_move(said):
                held = said.strip().rstrip(".?!,")
                continue
            words = (ev.utterance_id, cutter.spans[0][0], cutter.spans[-1][1]) if cutter.spans else None
            decision = await self.conductor.hear(said, words, began_ms=began, utterance=ev.utterance_id)
            speaking = False
            self.conductor.speaking(False)
            self.on_line(f'heard "{said.strip()}" -> {decision}')
            if decision == "ignore":
                self.bus.publish(LiveState("listening"))  # back from "thinking"

    def _log_early(self, clause: str) -> None:
        actions = self.conductor._route(clause)
        log.info('early "%s" -> %s', clause, "; ".join(a.raw or a.kind.value for a in actions) or "?")

    async def _early(self, clause: str, words: int, text: str, cutter: ClauseCutter, began: float) -> None:
        """Run a harmless step guessed from words that have not been finalised."""
        cutter.take_words(clause, words, text, loose=True)
        self._log_early(clause)
        await self._step(clause, cutter, began)

    def _as_open(self, step: str, earlier: list[str]) -> str:
        """"Gmail", of "open Chrome and then Gmail", as the command it is."""
        opens = self.conductor.opens_something
        return f"open {step}" if earlier and opens(earlier[-1]) and opens(f"open {step}") else step

    async def _step(self, step: str, cutter: ClauseCutter, began: float, upto: int | None = None) -> None:
        """`upto`: how many steps came before this one (default: all but the newest)."""
        earlier = cutter.given[:-1] if upto is None else cutter.given[:upto]
        words = (self._utterance, *cutter.spans[len(earlier)])
        step = self._as_open(step, earlier)
        if earlier:
            decision = await self.conductor.hear_more(step, earlier, words)
        else:
            decision = await self.conductor.hear(step, words, began_ms=began, whole=False)
        self.on_line(f'heard step {len(earlier) + 1} "{step}" -> {decision}')

    async def _log(self, q: asyncio.Queue[Any]) -> None:
        last_end: tuple[str, str] | None = None
        while True:
            ev = await q.get()
            if isinstance(ev, TaskStatus):
                key = (ev.task_id, ev.state)
                if key == last_end:
                    continue  # the runner and the agent both announce the end of a task
                last_end = key
            if isinstance(ev, AgentSaid):
                self.on_line(f"tandem: {ev.text}")
            elif isinstance(ev, TaskStatus) and ev.state in ("done", "failed", "stopped", "needs_input"):
                self.on_line(f"[{ev.state}] {without_typed(ev.message)}")
            elif isinstance(ev, ActionStarted) and ev.action.raw:
                typed = ev.action.kind == ActionKind.TYPE  # (may be a password)
                self.on_line(f"  type ({len(ev.action.text)} characters)" if typed else f"  {ev.action.raw}")
