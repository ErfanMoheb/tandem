"""Persian (Farsi) as it is spoken and as recognisers write it.

One place for everything the rest of Tandem needs to know about the language:

    fold()        one spelling: Arabic and Persian letters, half-spaces, vowel marks, digits
    to_command()  "کروم رو باز کن" -> "open google chrome", for the rules that act without a model
    ends_step()   whether a step may end here. Persian puts the verb last, so an order is complete
                  the moment its imperative is said: that is what lets it run mid-sentence

to_command() translates whole, simple orders and nothing else. Anything it is not sure of is None
and goes to the planner in the user's own words: being wrong is worse than being slow here.
"""

from __future__ import annotations

import re
import unicodedata

_LETTERS = str.maketrans({
    "ي": "ی", "ى": "ی", "ئ": "ی", "ك": "ک", "ة": "ه", "ۀ": "ه", "أ": "ا", "إ": "ا", "ٱ": "ا", "آ": "ا", "ؤ": "و",
    "\u200c": " ", "\u200b": "", "\u200d": "", "\u200e": "", "\u200f": "", "\u00a0": " ", "ـ": "",
    **{chr(0x06F0 + i): str(i) for i in range(10)}, **{chr(0x0660 + i): str(i) for i in range(10)},
})
_PERSIAN = re.compile(r"[\u0600-\u06ff]")


def is_persian(text: str) -> bool:
    return bool(_PERSIAN.search(text))


def fold(text: str) -> str:
    """The same words in one spelling. Other scripts come back unchanged but for their spaces."""
    if not is_persian(text):
        return text
    t = unicodedata.normalize("NFKC", text).translate(_LETTERS)
    t = "".join(c for c in t if not (0x064B <= ord(c) <= 0x0655 or ord(c) == 0x0670))
    return " ".join(t.split())


def _words(text: str) -> str:
    return " ".join(re.sub(r"[^\w\s]", " ", fold(text).lower()).split())


# Names as people say them -> what the router calls them
_NAMES: dict[str, str] = {}
for _english, _said in {
    "google chrome": "گوگل کروم، کروم",
    "safari": "سافاری",
    "firefox": "فایرفاکس، فایر فاکس",
    "finder": "فایندر",
    "telegram": "تلگرام",
    "whatsapp": "واتساپ، واتس اپ، واتس آپ",
    "microsoft word": "ورد، مایکروسافت ورد",
    "microsoft excel": "اکسل، مایکروسافت اکسل",
    "microsoft powerpoint": "پاورپوینت، پاور پوینت",
    "microsoft outlook": "اوت لوک، اوتلوک",
    "microsoft teams": "تیمز، مایکروسافت تیمز",
    "spotify": "اسپاتیفای، اسپوتیفای",
    "terminal": "ترمینال",
    "notes": "نوت، نوتس، یادداشت، یادداشت ها",
    "calendar": "تقویم، کلندر",
    "reminders": "یادآورها، ریمایندر، ریمایندرز",
    "messages": "پیام ها، مسیجز",
    "photos": "فوتوز، عکس ها",
    "preview": "پریویو",
    "zoom": "زوم",
    "slack": "اسلک",
    "calculator": "ماشین حساب، کلکولیتور",
    "system settings": "تنظیمات سیستم، تنظیمات مک",
    "visual studio code": "وی اس کد، ویژوال استودیو کد",
    "matlab": "متلب",
    "youtube": "یوتیوب، یوتوب",
    "gmail": "جیمیل، جی میل",
    "google": "گوگل",
    "wikipedia": "ویکی پدیا، ویکیپدیا",
    "github": "گیت هاب، گیتهاب",
    "linkedin": "لینکدین، لینکداین",
    "instagram": "اینستاگرام، اینستا",
    "twitter": "توییتر، توئیتر",
    "netflix": "نتفلیکس",
    "chatgpt": "چت جی پی تی",
    "claude": "کلاد، کلود",
    "google drive": "گوگل درایو",
    "google docs": "گوگل داکس",
    "google sheets": "گوگل شیتس، گوگل شیت",
    "google calendar": "گوگل کلندر، تقویم گوگل",
    "google maps": "گوگل مپ، گوگل مپس، نقشه گوگل",
}.items():
    for _name in _said.split("،"):
        _NAMES[_words(_name)] = _english

_OBJECT = r"(?: ?(?:رو|را|و))?"  # "کروم رو", "کروم را", "کرومو"
_FOR_ME = r"(?: (?:برام|واسم|برای من|برا من|لطفا))?"
_POLITE = re.compile(
    r"^(?:(?:تندم|سلام|خب|خوب|حالا|الان|لطفا|بی زحمت|زحمت نکش|میشه|می شه|میتونی|می تونی|اول|یه لحظه|"
    r"و|بعد|بعدش|سپس|بعد از اون|یه|یک)(?: |$))+")
_AFTER = re.compile(r"(?: (?:لطفا|مرسی|ممنون|برام|واسم|دیگه|الان|حالا))+$")
_ALL = "|".join(re.escape(n) for n in sorted(_NAMES, key=len, reverse=True))
_WHAT = rf"(?P<name>{_ALL}|[a-z][a-z0-9 .&+-]{{0,38}}?)"  # Latin: "Chrome رو باز کن"
_OPEN = (
    re.compile(rf"^(?:برنامه |اپ |سایت )?{_WHAT}{_OBJECT}{_FOR_ME} (?:باز ?کن|وا ?کن|بیار بالا|بیار|اجرا کن)$"),
    re.compile(rf"^(?:باز ?کن|اجرا کن) (?:برنامه |اپ |سایت )?{_WHAT}{_OBJECT}$"),
    re.compile(rf"^برو (?:تو|توی|به|سراغ|رو|روی|داخل) (?:برنامه |اپ |سایت )?{_WHAT}$"),
)

_PHRASES: dict[str, str] = {}
for _order, _said in {
    "scroll down": "برو پایین، بیا پایین، برو پایین تر، اسکرول کن پایین، اسکرول کن به پایین، یکم برو پایین",
    "scroll up": "برو بالا، بیا بالا، برو بالاتر، برو بالا تر، اسکرول کن بالا، اسکرول کن به بالا، یکم برو بالا",
    "keep scrolling down": "همینجوری برو پایین، همینجور برو پایین، همینطوری برو پایین، همینطور برو پایین، هی برو پایین، "
                           "آروم برو پایین، آروم آروم برو پایین، یواش یواش برو پایین، اسکرول کن تا بگم وایسا، اسکرول کن تا بگم بسه، "
                           "برو پایین تا بگم وایسا، برو پایین تا بگم بسه، همینجوری اسکرول کن، همینطوری اسکرول کن، آروم اسکرول کن، "
                           "به اسکرول ادامه بده، هی اسکرول کن",
    "keep scrolling up": "همینجوری برو بالا، همینطوری برو بالا، آروم برو بالا، آروم آروم برو بالا، برو بالا تا بگم وایسا، برو بالا تا بگم بسه",
    "scroll to the bottom": "برو ته صفحه، برو پایین صفحه، برو آخر صفحه، برو انتهای صفحه",
    "scroll to the top": "برو اول صفحه، برو بالای صفحه، برو سر صفحه",
    "go back": "برگرد، برگرد عقب، برو عقب، برو صفحه قبل، برو صفحه قبلی، برگرد صفحه قبل، برگرد صفحه قبلی",
    "go forward": "برو جلو، برو صفحه بعد، برو صفحه بعدی",
    "new tab": "تب جدید، تب جدید باز کن، تب جدید وا کن",
    "close tab": "تب رو ببند، تب را ببند، این تب رو ببند، این تب را ببند، تبو ببند",
    "next tab": "تب بعد، تب بعدی، برو تب بعدی، برو به تب بعدی، برو تب بعد",
    "previous tab": "تب قبل، تب قبلی، برو تب قبلی، برو به تب قبلی، برو تب قبل",
    "new window": "پنجره جدید، پنجره جدید باز کن",
    "close window": "پنجره رو ببند، پنجره را ببند، این پنجره رو ببند، این پنجره را ببند",
    "minimize": "پنجره رو کوچیک کن، مینیمایز کن، پنجره رو مینیمایز کن",
    "reload": "رفرش کن، صفحه رو رفرش کن، ریلود کن",
    "zoom in": "زوم کن، بزرگ تر کن، بزرگتر کن، بزرگترش کن، بزرگ ترش کن",
    "zoom out": "زوم اوت کن، کوچیک تر کن، کوچیکتر کن، کوچیکترش کن، کوچک تر کن، کوچکتر کن",
    "select all": "همه رو انتخاب کن، همه را انتخاب کن، همش رو انتخاب کن، همه چیو انتخاب کن",
    "copy": "کپی کن، کپیش کن، کپی ش کن، اینو کپی کن، این رو کپی کن",
    "paste": "پیست کن، پیستش کن، بچسبون، بچسبونش، اینجا پیست کن",
    "undo": "آندو کن، برش گردون",
    "save": "ذخیره کن، ذخیره ش کن، ذخیرش کن، سیو کن، سیوش کن",
    "take a screenshot": "اسکرین شات بگیر، اسکرینشات بگیر، از صفحه عکس بگیر، از صفحه اسکرین شات بگیر",
    "press enter": "اینتر بزن، اینتر رو بزن",
    "press escape": "اسکیپ بزن، اسکیپ رو بزن",
}.items():
    for _p in _said.split("،"):
        _PHRASES[_words(_p)] = _order

STOP = frozenset(_words(p) for p in (
    "وایسا", "وایستا", "واستا", "بایست", "صبر کن", "بسه", "بس کن", "استاپ", "ولش کن", "ول کن", "نگه دار", "دست نگه دار",
    "کنسل", "کنسل کن", "لغو کن", "بیخیال", "بی خیال", "بیخیالش", "تمومش کن", "وایسا وایسا", "نه وایسا", "نه نه وایسا", "نه صبر کن",
))


def to_command(text: str) -> str | None:
    """The English order for a whole, simple Persian one, or None."""
    if not is_persian(text):
        return None
    said = _words(text)
    if said in _PHRASES:
        return _PHRASES[said]
    said = _AFTER.sub("", _POLITE.sub("", said))
    if said in _PHRASES:
        return _PHRASES[said]
    for pattern in _OPEN:
        if m := pattern.match(said):
            name = m["name"].strip()
            return f"open {_NAMES.get(name, name)}"
    return None


# Imperatives a spoken order ends with. Only forms that cannot be anything else once a space
# follows: "کن" is one, "کنم" and "کنی" are other words.
_IMPERATIVE = (r"کن|بزن|ببند|برو|بیا|بیار|بنویس|بفرست|بفرستش|بگرد|برگرد|بگیر|بذار|بزار|بردار|بخون|بده|بساز|"
               r"ببر|بکش|بچسبون|پیدا ?ش? کن|بگو|نشون بده|بخر|بپرس")
# "کروم رو باز کن بعد ..." or "... و برو تو یوتیوب": a sequencing word after a finished order,
# or the next order itself. "و" alone separates only after an imperative ("نون و پنیر" is one thing).
SEPARATOR = (r"(?:(?<=کن)|(?<=بزن)|(?<=ببند)|(?<=برو)|(?<=بیار)|(?<=بنویس)|(?<=بفرست)|(?<=بگیر)|(?<=بذار)|(?<=بده)|"
             r"(?<=بساز)|(?<=بخون)|(?<=برگرد)|(?<=یوتیوب)|(?<=جیمیل)|(?<=کروم)|(?<=سافاری)|(?<=گوگل)|(?<=تلگرام))"
             r"[،,;.؛]?\s+(?:و\s+بعد(?:ش)?|بعد(?:ش)?\s+هم|بعد\s+از\s+اون|و\s+سپس|بعدشم|بعدش|سپس|بعد|و)\s+")
_ENDS = re.compile(rf"(?<!\w)(?:{_IMPERATIVE})[،,;.؛!؟]?$")
_GO_TO = re.compile(rf"(?<!\w)برو (?:تو|توی|به|سراغ|رو|روی|داخل) (?:{_ALL})[،,;.؛!؟]?$")
_LAST_WORD_OPEN = re.compile(rf"(?<!\w)باز ?کن(?: (?:{_ALL}))?$")


def ends_step(text: str) -> bool:
    """"کروم رو باز کن" is a whole step whatever is said next; "کروم رو" is not."""
    if not is_persian(text):
        return False
    said = fold(text).lower()
    return bool(_ENDS.search(said) or _GO_TO.search(said) or _LAST_WORD_OPEN.search(said)) or _words(text) in _PHRASES


# About doing it, or not wanting it: never an order to act on before the end is heard.
_ABOUT = re.compile(
    r"(?<!\w)(?:نگفتم|نمیخوام|نمی خوام|نمیخواهم|نباید|لازم نیست|اگه|اگر|وقتی|هر وقت|قبل از|چطور|چطوری|چجوری|چه جوری|چرا|"
    r"گفتم|گفت|بهش|بهشون|میگم|می گم|داشتم|داشت|میخواستم|می خواستم)(?!\w)")


def talks_about_it(text: str) -> bool:
    return is_persian(text) and bool(_ABOUT.search(fold(text)))


_TURNS = re.compile(
    r"^(?:نه|نه نه|وایسا|صبر کن|ببخشید|اشتباه|اشتباه شد|منظورم|نکن|نخیر|عوضش)(?!\w)|(?<!\w)(?:منظورم|نه اون|نه این|به جاش|به جای اون)(?!\w)")


def is_correction(text: str) -> bool:
    return is_persian(text) and bool(_TURNS.search(_words(text)))
