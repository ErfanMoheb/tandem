"""Persian orders, as people say them and as recognisers write them."""

from __future__ import annotations

import pytest

from tandem.core.persian import ends_step, fold, is_correction, talks_about_it, to_command


@pytest.mark.parametrize("text, order", [
    ("کروم رو باز کن", "open google chrome"),
    ("کروم را باز کن.", "open google chrome"),
    ("كروم رو باز كن", "open google chrome"),  # Arabic kaf
    ("گوگل کروم رو برام باز کن", "open google chrome"),
    ("لطفاً تلگرام رو باز کن", "open telegram"),
    ("خب، حالا یوتیوب رو باز کن", "open youtube"),
    ("برو تو یوتیوب", "open youtube"),
    ("برو توی جیمیل", "open gmail"),
    ("باز کن سافاری رو", "open safari"),
    ("Chrome رو باز کن", "open chrome"),
    ("وی‌اس‌کد رو باز کن", "open visual studio code"),  # with half-spaces
    ("یه تب جدید باز کن", "new tab"),
    ("این تب رو ببند", "close tab"),
    ("اسکرول کن پایین", "scroll down"),
    ("برو ته صفحه", "scroll to the bottom"),
    ("ذخیره‌ش کن", "save"),
    ("بزرگ‌تر کن", "zoom in"),
    ("آندو کن", "undo"),
])
def test_simple_orders(text, order):
    assert to_command(text) == order


@pytest.mark.parametrize("text", [
    "کروم رو باز نکن", "کروم رو باز کنم؟", "نگفتم کروم رو باز کن", "بهش گفتم کروم رو باز کن", "اگه خواستی کروم رو باز کن",
    "فایل گزارش رو باز کن", "کروم", "کروم رو", "باز کن", "یه ایمیل به علی بنویس", "سلام خوبی", "کروم رو باز کن و برو تو یوتیوب",
    "open Chrome", "", "فایل رو پاک کن", "ایمیل رو بفرست",
])
def test_anything_else_is_for_the_planner(text):
    assert to_command(text) is None


def test_the_verb_ends_a_step():
    assert ends_step("کروم رو باز کن")
    assert ends_step("برو تو یوتیوب")
    for unfinished in ("کروم رو", "کروم رو باز", "کروم رو باز کنم", "برو تو", "open Chrome"):
        assert not ends_step(unfinished), unfinished


def test_other_scripts_are_left_alone():
    for text in ("Don’t  send", "हाँ जी", "送信", ""):
        assert fold(text) == text
    assert fold("مي‌خواهم ۱۲") == "می خواهم 12"


def test_talk_and_corrections():
    assert talks_about_it("نگفتم کروم رو باز کن") and not talks_about_it("کروم رو باز کن")
    assert is_correction("نه، منظورم سافاری بود") and is_correction("وایسا") and not is_correction("کروم رو باز کن")
