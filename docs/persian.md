# Persian

Everything about the language is in one file, `tandem/core/persian.py`. The rest of Tandem calls it in
five places.

| Where | What it does in Persian |
| --- | --- |
| `safety/rules.py` | Knows risky buttons, message fields, password and card fields by their Persian names |
| `safety/answer.py` | Understands yes, no and "send it now" when a risky step waits for an answer |
| `decide/runner.py`, `agent.py` | "وایسا", "صبر کن", "ولش کن" and the like stop at once |
| `decide/router.py` | Runs simple orders (open, scroll, tabs, zoom, save ...) by rule, with no model call |
| `live/clauses.py` | Cuts a request into steps while it is being spoken |

## Why Persian needs its own rule for cutting

In English the verb comes first: after "open Chrome" any joining word shows that the step is over. In
Persian it comes last («کروم رو باز کن»), so a step is complete exactly when its imperative has been
said. `ends_step()` looks for that. «کنم» and «کنی» are other words and do not count, and neither does
an order with «نگفتم», «اگه» or «بهش گفتم» in front of it.

## Spelling

`fold()` gives a word one spelling before anything is compared: Arabic ي and ك, half-spaces, vowel
marks, آ and ا, Persian and Arabic digits. Recognisers and web pages use all of them.

## What is tested

By unit tests and through the real live pipeline with scripted speech (`tests/core/test_core_persian.py`,
`tests/safety/test_persian_safety.py`, `tests/live/test_live_realtime.py`).

**Not measured yet:** a real voice speaking Persian, Soniox's accuracy on it, and the spoken replies.

## Adding words

App and site names are in `_NAMES`, whole orders in `_PHRASES`, words that stop in `STOP`. Add a line and
a test. If you are not sure that an order always means one thing, leave it out: the planner gets it in
the user's own words.
