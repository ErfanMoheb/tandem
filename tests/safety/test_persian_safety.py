"""The brake in Persian: a button called "ارسال" is as risky as one called "Send", and a yes or a
no must be understood however it is spelled."""

from __future__ import annotations

import pytest

from tandem.core.protocol import parse_line
from tandem.core.types import AXSnapshot, Risk, UIElement
from tandem.decide.runner import is_stop_phrase
from tandem.safety import RuleSafetyGate
from tandem.safety.answer import Question


def click(label: str, role: str = "button") -> Risk:
    snapshot = AXSnapshot("Safari", "w", {"e1": UIElement("e1", role, label)})
    return RuleSafetyGate().assess(parse_line("click #e1"), snapshot).risk


@pytest.mark.parametrize("label", [
    "ارسال", "إرسال", "ارسال پیام", "حذف", "حذف کردن", "پاک کردن", "پرداخت", "پرداخت نهایی", "ثبت سفارش", "تکمیل خرید", "انتقال وجه",
    "انتشار", "تأیید پرداخت", "امضا", "حذف برنامه", "ذخیره نکن", "ثبت‌نام", "كارت به كارت",
])
def test_risky_buttons_need_a_yes(label):
    assert click(label) == Risk.CONFIRM


@pytest.mark.parametrize("label", ["جستجو", "بازگشت", "تنظیمات", "صفحه بعد", "ارسالی‌ها", "بازگردانی حذف", "لغو ارسال", "پرداختی‌های من"])
def test_other_buttons_do_not(label):
    assert click(label) != Risk.CONFIRM


def test_password_fields_in_persian():
    """The same as for a field called "Password"."""
    def typing_into(name: str) -> Risk:
        snapshot = AXSnapshot("Safari", "w", {"e1": UIElement("e1", "textfield", name, focused=True)})
        return RuleSafetyGate().assess(parse_line('type "hello"'), snapshot).risk
    assert typing_into("رمز عبور") == typing_into("شماره كارت") == typing_into("Password") == Risk.CONFIRM
    assert typing_into("نام") != Risk.CONFIRM


YES = ["آره", "آره.", "بله", "بله، لطفاً", "باشه", "انجام بده", "آره، انجام بده", "بفرستش", "آره بفرست", "آره، بفرستش", "بله بفرستش لطفا"]
NO = ["نه", "نه، نفرست", "نفرستش", "وایسا", "صبر کن", "ولش کن", "بی‌خیال", "نمی‌خوام", "آره نه", "نخیر", "آره ولی نفرست", "کنسل"]
NEITHER = ["آره مامان دارم میام", "بفرست", "آره ولی اول ساعتش رو عوض کن", "آره، حذفش کن", "به علی بفرستش", "خب حالا به کی میره؟", "سلام"]


@pytest.mark.parametrize("text, means", [(t, "yes") for t in YES] + [(t, "no") for t in NO] + [(t, "") for t in NEITHER])
def test_what_counts_as_a_yes_to_sending(text, means):
    question = Question(verbs=("send",))
    question.asked_ms -= 2000
    assert question.answer(text) == means


def test_a_yes_to_deleting_is_not_one_to_sending():
    question = Question(verbs=("delete",))
    question.asked_ms -= 2000
    assert question.answer("آره، حذفش کن") == "yes"
    assert question.answer("بفرستش") == ""


def test_a_countdown_in_persian():
    question = Question(verbs=("send",))
    question.asked_ms -= 2000
    assert question.go("بفرست") == "go" and question.go("همین الان بفرست") == "go"
    assert question.go("نه نفرست") == "no"
    assert question.go("باشه") == ""  # said to everybody, like "okay"


@pytest.mark.parametrize("text", ["وایسا", "وایسا!", "صبر کن", "بسه", "ولش کن", "بی‌خیال", "نه نه وایسا", "کنسل"])
def test_stop(text):
    assert is_stop_phrase(text)


def test_not_a_stop():
    for text in ("وایسا ببینم چی شد", "صبر کن تا دانلود تموم شه", "آهنگ رو نگه دار"):
        assert not is_stop_phrase(text)
