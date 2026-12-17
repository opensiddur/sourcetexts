"""The shared marker for names of God (``j:divineName``), and the check that lists misses.

Every importer marks names with :func:`mark_divine_names` instead of a rule of its own
(issue #391; the scope is in ``schema/JLPTEI-3.md``, "Special inline tags"):

* every name of the God of Israel, with its suffixes; a prefix letter stays outside;
* substitute spellings (kuf for heh, a hyphen inside the name, ``ה׳``/``ד׳``, G-d, Hashem)
  get ``type="circumlocution"``; ``יְיָ`` is the name as printed and is untyped;
* curated epithets (HaMakom, the Holy One, blessed be He…), and the acronyms that are a
  whole epithet (``הקב״ה``, ``רבש״ע``);
* never part of an acronym (the ``י`` of ``בא״י``: the ``tei:expan`` beside it is marked) or
  of a word; never pronouns, other gods, or text inside ``tei:title``.

Hebrew words are matched by consonant skeleton, with the pointing deciding the words whose
consonants are shared with other words: El (``אֵל``, tsere) against the preposition ``אֶל``,
Adonai (``אֲדֹנָי``, qamats) against ``אֲדֹנִי``, Shaddai and Yah by their dagesh and mappiq. Those
names are left alone in unpointed text, where the consonants cannot decide. Tzevaot is a name
only after another name (``יְיָ צְבָאוֹת``, ``אֱלֹהֵי צְבָאוֹת``).

Words that look like names in a context that makes them something else are listed as
*exceptions*: phrases in which the word the pattern stars (``*אלהים* אחרים``) is not a name.
:data:`DEFAULT_EXCEPTIONS` covers other gods in liturgical phrasing; a project adds its own
reviewed list through ``exceptions``. Exceptions that belong to one verse of Scripture (a
verse where ``אֱלֹהִים`` are judges) are listed by verse in ``divine_names_verses.yaml``. They
are for editions of Scripture, which have no reading of their own: the Tanakh importers pass
them in (``verse_exceptions=verse_exceptions()``), and they then apply to the text inside the
verse's milestone and to the notes on it. A translated liturgical edition is decided by its
own translation instead: a word its translator renders as God is a name there.

``python -m opensiddur.importer.util.divine_names <project directory|file>...`` lists the
unmarked candidates, the marked pronouns, the marks to normalize and the Yiddish ligatures
in Hebrew and Aramaic text (which hide a name: ``לַײָ``), without changing anything. With ``--write`` it marks the names in place instead, for files that no importer
can regenerate.
"""

from __future__ import annotations

import argparse
import fnmatch
import re
import sys
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping
from copy import deepcopy
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import yaml
from lxml import etree

TEI_NS = "http://www.tei-c.org/ns/1.0"
J_NS = "http://jewishliturgy.org/ns/jlptei/2"
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"
XML_ID = "{http://www.w3.org/XML/1998/namespace}id"
PROCESSING_NS = "http://jewishliturgy.org/ns/processing"
DIVINE_NAME = f"{{{J_NS}}}divineName"
CIRCUMLOCUTION = "circumlocution"
#: A word that is a name on one reading of its verse (``קֹלֹת אֱלֹהִים``, "mighty thunderings").
INTERPRETATION = "interpretation"

#: Text inside these elements is never marked: titles are out of scope, the header is
#: metadata, and bibliographic citations and link labels are not the text.
SKIPPED_ELEMENTS = frozenset(
    {
        f"{{{TEI_NS}}}teiHeader",
        f"{{{TEI_NS}}}title",
        f"{{{TEI_NS}}}bibl",
        f"{{{TEI_NS}}}ref",
        f"{{{TEI_NS}}}idno",
        # A number, and elements that cannot hold a j:divineName (a character, a glyph,
        # punctuation, code).
        f"{{{TEI_NS}}}num",
        f"{{{TEI_NS}}}c",
        f"{{{TEI_NS}}}g",
        f"{{{TEI_NS}}}pc",
        f"{{{TEI_NS}}}code",
        DIVINE_NAME,
    }
)
#: Languages written in Hebrew letters that are not Hebrew or Aramaic: their words are not
#: matched against Hebrew names, except in Yiddish (:func:`_matches_hebrew`).
NON_HEBREW_LANGUAGES_IN_HEBREW_SCRIPT = ("yi", "lad", "gug", "qya")

# ── Hebrew words ─────────────────────────────────────────────────────────────

LETTER = "\u05d0-\u05ea"
#: Points and accents (not maqaf U+05BE, paseq U+05C0, sof pasuq U+05C3, nun hafukha U+05C6).
#: Points and accents, and the characters some editions put between them inside a word: the
#: combining grapheme joiner and zero-width joiner (``יְהוֽ͏ָה``) and the varika (``אֵלְﬞכָה``).
MARK = "\u0591-\u05bd\u05bf\u05c1\u05c2\u05c4\u05c5\u05c7\u034f\u200d\ufb1e"
GERESH = "\u05f3'"
#: Gershayim between letters marks an acronym (``\u05d1\u05d0\u05f4\u05d9``, ``\u05d4\u05e7\u05d1\u05f4\u05d4``); a straight double quote
#: stands in for it in some sources.
GERSHAYIM = '\u05f4"'
#: The Yiddish ligatures (and ``\u05f2\u05b7``). Hebrew and Aramaic text spells them as two letters; no
#: Unicode normalization does that, since only U+FB1F decomposes, and only to U+05F2.
LIGATURES = "\u05f0\u05f1\u05f2\ufb1f"
#: Languages whose text must not use :data:`LIGATURES`.
LIGATURE_FREE_LANGUAGES = ("he", "arc", "jpa", "tmr")
HYPHEN = "-\u2011"
#: A Hebrew word: letters with their marks, possibly one hyphen inside (``אֱ-לֹהֵינוּ``), and
#: possibly a closing geresh (``ה׳``).
_HEBREW_WORD = re.compile(
    rf"[{LETTER}][{LETTER}{MARK}]*(?:[{HYPHEN}][{LETTER}][{LETTER}{MARK}]*)?"
    rf"(?:[{GERESH}](?![{LETTER}]))?"
)
_LETTER = re.compile(rf"[{LETTER}]")
#: An acronym: letters with gershayim between them, once or more (``בָּ״אַ״יְ``), and a
#: geresh that may close it (``ב״ה׳``). A straight double quote counts only before the
#: last letter (``הקב"ה``, ``בא"י``): before more letters it is a quotation mark that
#: lacks its space (``אמר"יְיָ"``).
_ACRONYM = re.compile(
    rf"[{LETTER}][{LETTER}{MARK}]*"
    rf"(?:\u05f4[{LETTER}][{LETTER}{MARK}]*|\"[{LETTER}][{MARK}]*(?![{LETTER}{MARK}]))+"
    rf"(?:[{GERESH}](?![{LETTER}]))?"
)

SHEVA, HATAF_SEGOL, HATAF_PATAH, HATAF_QAMATS = "\u05b0", "\u05b1", "\u05b2", "\u05b3"
HIRIQ, TSERE, SEGOL, PATAH, QAMATS = "\u05b4", "\u05b5", "\u05b6", "\u05b7", "\u05b8"
QAMATS_QATAN = "\u05c7"
DAGESH, SHIN_DOT, SIN_DOT = "\u05bc", "\u05c1", "\u05c2"
VOWELS = frozenset(
    "\u05b0\u05b1\u05b2\u05b3\u05b4\u05b5\u05b6\u05b7\u05b8\u05b9\u05ba\u05bb\u05c7"
)

#: Prefix letters before a name: conjunction, relative (שֶׁ, כְּשֶׁ, Aramaic דְּ), preposition,
#: and for the names that take it, the article (``הָאֵל``, ``לָאֵל`` keeps its ה in no
#: letter, but ``הָאֱלֹהִים`` does).
_PREFIX = re.compile(r"ו?(?:[כמ]?ש|ד)?[בכלמ]?")
_PREFIX_WITH_ARTICLE = re.compile(r"ו?(?:[כמ]?ש|ד)?[בכלמ]?ה?")

#: The vowels a prefix letter takes in pointed text (וּ is a vav with dagesh and no vowel,
#: so ו is not checked). A word whose would-be prefix is pointed otherwise is another word:
#: שֹׁאֵל "asks", מַקֵּל "staff", שְׂמֹאלָהּ "her left".
_PREFIX_VOWELS = {
    "ש": frozenset({SEGOL, PATAH, HATAF_SEGOL}),
    # Some sources print qamats as qamats qatan (דׇּ, הׇ).
    "ד": frozenset({SHEVA, PATAH, HIRIQ, QAMATS, QAMATS_QATAN, TSERE}),
    "ב": frozenset({SHEVA, PATAH, QAMATS, QAMATS_QATAN, HIRIQ, TSERE, SEGOL}),
    "כ": frozenset({SHEVA, PATAH, QAMATS, QAMATS_QATAN, HIRIQ, TSERE, SEGOL}),
    "ל": frozenset({SHEVA, PATAH, QAMATS, QAMATS_QATAN, HIRIQ, TSERE, SEGOL}),
    "מ": frozenset({HIRIQ, TSERE}),
    "ה": frozenset({PATAH, QAMATS, QAMATS_QATAN, SEGOL}),
}


def _prefix_pointed(word: Word, p: int) -> bool:
    """Whether the first ``p`` letters of a pointed word are pointed as prefix letters."""
    if not word.pointed:
        return True
    for i, letter in enumerate(word.skeleton[:p]):
        allowed = _PREFIX_VOWELS.get(letter)
        if allowed is None:
            continue
        marks = set(word.marks(i))
        if letter == "ש" and SIN_DOT in marks:
            return False
        if marks & VOWELS and not allowed & marks:
            # A letter left unpointed (האֵל) may still be a prefix.
            return False
    return True


_ELOHIM_SUFFIXES = ("ים", "ינו", "יך", "יכם", "יכן", "יהם", "יהן", "יו", "יה", "י")
_ELOHIM_STEMS = ("אלה", "אלוה")
_ELOHIM_SUBSTITUTE_STEMS = ("אלק", "אלוק")
_ELOHIM = frozenset(s + x for s in _ELOHIM_STEMS for x in _ELOHIM_SUFFIXES) | {
    "אלהא",
    "אלהנא",
    "אלהכון",
    "אלההון",
}
_ELOHIM_SUBSTITUTES = frozenset(
    s + x for s in _ELOHIM_SUBSTITUTE_STEMS for x in _ELOHIM_SUFFIXES
) | {"אלקא", "אלקנא"}

#: Words before ``ה׳``/``ד׳`` that make it a number (the fifth day, chapter four).
_NUMBER_CONTEXT_BEFORE = frozenset(
    {
        "יום",
        "ביום",
        "ליום",
        "פרק",
        "בפרק",
        "פסוק",
        "בפסוק",
        "סימן",
        "פסוקים",
        "פרקים",
        "שנה",
        "סעיף",
        "דף",
        "עמוד",
        "שנת",
        "חלק",
        "אות",
        "ניסן",
        "אייר",
        "סיון",
        "סיוון",
        "תמוז",
        "אב",
        "אלול",
        "תשרי",
        "חשון",
        "חשוון",
        "מרחשון",
        "כסלו",
        "כסליו",
        "טבת",
        "שבט",
        "אדר",
    }
)
#: Words after ``ה׳``/``ד׳`` that make it a number (four verses, four cups).
_NUMBER_CONTEXT_AFTER = frozenset(
    {
        "פסוקים",
        "כוסות",
        "פעמים",
        "ימים",
        "פרקים",
        "בנים",
        "מינים",
        "אמות",
        "ראשים",
        "חומשי",
        "אוירים",
        "עינויים",
        "דברים",
        "אותיות",
        "שורות",
        "ברכות",
        "מזמורים",
        "חרוזים",
        "תנועות",
        "אבנים",
        "בתים",
        "טורים",
        "סימנים",
        "פרשיות",
        # Dates: ד׳ אייר, ה׳ סיון.
        "ניסן",
        "אייר",
        "סיון",
        "סיוון",
        "תמוז",
        "אב",
        "באב",
        "אלול",
        "תשרי",
        "חשון",
        "חשוון",
        "כסלו",
        "כסליו",
        "טבת",
        "שבט",
        "אדר",
        # The Masorah's counts and letter names (``<ה׳ מל>``, ``ה׳ רב׳``, ``ד׳ דג׳``).
        "מל",
        "חס",
        "חד",
        "דג",
        "רב",
        # Yiddish: ה׳ טעג "five days", ד׳ מאָל "four times".
        "טעג",
        "טאג",
        "יאר",
        "מאל",
        "וואכן",
        "חדשים",
    }
)


def skeleton(word: str) -> str:
    """The consonants of a word: no points, hyphen or geresh."""
    return "".join(_LETTER.findall(word))


@dataclass(frozen=True)
class Word:
    """A Hebrew word in a string: where it is and what its letters carry."""

    start: int
    end: int
    text: str

    @property
    def skeleton(self) -> str:
        return skeleton(self.text)

    @property
    def hyphenated(self) -> bool:
        return any(h in self.text for h in HYPHEN)

    @property
    def geresh(self) -> bool:
        return self.text[-1] in GERESH

    def letter_offsets(self) -> list[int]:
        return [m.start() for m in _LETTER.finditer(self.text)]

    def marks(self, letter_index: int) -> str:
        """The points and accents on the letter at ``letter_index`` (negative counts back)."""
        offsets = self.letter_offsets()
        start = offsets[letter_index] + 1
        end = start
        while end < len(self.text) and re.match(f"[{MARK}]", self.text[end]):
            end += 1
        return self.text[start:end]

    @property
    def pointed(self) -> bool:
        return any(c in VOWELS for c in self.text)


def hebrew_words(text: str) -> list[Word]:
    return [Word(m.start(), m.end(), m.group()) for m in _HEBREW_WORD.finditer(text)]


@dataclass(frozen=True)
class Span:
    """A stretch of a string to wrap in ``j:divineName``."""

    start: int
    end: int
    type: str | None = None


def _name_in_word(word: Word, previous_is_name: bool) -> tuple[int, str | None] | None:
    """If the word is (prefix +) a name: how many prefix letters it has, and its @type."""
    s = word.skeleton
    if not s:
        return None
    # A hyphen is allowed only inside a name, after its first letter: א-להינו, ש-די.
    hyphen_letter = None
    if word.hyphenated:
        before = word.text[: next(i for i, c in enumerate(word.text) if c in HYPHEN)]
        hyphen_letter = len(skeleton(before))
    for p in range(0, len(s)):
        prefix, stem = s[:p], s[p:]
        if not stem:
            break
        found = _stem_type(word, prefix, stem, p, previous_is_name)
        if found is None:
            continue
        if not prefix.endswith("הללו") and not _prefix_pointed(word, p):
            continue
        kind, typ = found
        if hyphen_letter is not None:
            if hyphen_letter != p + 1:
                continue
            typ = CIRCUMLOCUTION
        if word.geresh and kind != "abbreviation":
            continue
        return p, typ
    return None


def _stem_type(word: Word, prefix: str, stem: str, p: int, previous_is_name: bool):
    """(kind, @type) if ``stem`` after ``prefix`` is a name, else None."""
    plain = _PREFIX.fullmatch(prefix) is not None
    article = _PREFIX_WITH_ARTICLE.fullmatch(prefix) is not None
    if word.geresh:
        # ה׳ and ד׳, with prefixes (לה׳, וה׳). The caller excludes numbers by context.
        if stem in ("ה", "ד") and plain:
            return "abbreviation", CIRCUMLOCUTION
        return None
    if plain and stem in ("יהוה", "יי", "ייי"):
        return "name", None
    if plain and stem in ("יקוק", "ידוד"):
        # Pointed like the name (יְדֹוָד), not יִדּוֹד "will flee" or כִּידוֹד "sparks".
        if not set(word.text[word.letter_offsets()[p] :]) & VOWELS or (
            set(word.marks(p)) & {SHEVA, HATAF_PATAH, HATAF_SEGOL}
            and DAGESH not in word.marks(p + 1)
        ):
            return "name", CIRCUMLOCUTION
        return None
    if article and stem in _ELOHIM:
        return "name", None
    if article and stem in _ELOHIM_SUBSTITUTES:
        return "name", CIRCUMLOCUTION
    if plain and stem == "אלוה":
        return "name", None
    if plain and stem == "אלה" and DAGESH in word.marks(-1):
        # Eloah (אֱלוֹהַּ, Aramaic אֱלָהּ): the mappiq tells it from אֵלֶּה, "these".
        return "name", None
    if article and stem in ("אל", "אלי") and TSERE in word.marks(p):
        # El has tsere, the preposition אֶל segol; אֵלִי "my God", not אֵלַי "to me".
        if stem == "אלי" and HIRIQ not in word.marks(p + 1):
            return None
        return "name", None
    if stem == "קל" and (word.hyphenated or (not prefix and TSERE in word.marks(p))):
        # קֵל or ק-ל; with a prefix, קֵל is another word (שֹׁקֵל, מֵקֵל).
        if plain:
            return "name", CIRCUMLOCUTION
    if plain and stem in ("אדני", "אדוני") and QAMATS in word.marks(-2):
        # Adonai has qamats under the nun; אֲדֹנִי "my master", אֲדֹנַי "my lords".
        return "name", None
    if plain and stem == "שדי":
        shin, dalet = word.marks(p), word.marks(p + 1)
        if (
            SIN_DOT not in shin
            and (SHIN_DOT in shin or word.hyphenated)
            and (PATAH in shin or QAMATS in shin or word.hyphenated)
            and ((DAGESH in dalet and HIRIQ not in dalet) or word.hyphenated)
        ):
            return "name", None
    if plain and stem == "שקי" and word.hyphenated:
        return "name", CIRCUMLOCUTION
    if stem == "יה" and (plain or prefix in ("הללו", "והללו", "יהללו")):
        # Yah: qamats and mappiq tell it from Aramaic לֵיהּ "to him"; הללויה needs neither.
        # With a prefix, the yod has no dagesh (דַּיָּהּ "enough for her").
        if prefix.endswith("הללו") or (
            QAMATS in word.marks(-2)
            and DAGESH in word.marks(-1)
            and not (prefix and DAGESH in word.marks(-2))
        ):
            return "name", None
        return None
    if stem == "צבאות" and not prefix and previous_is_name:
        return "name", None
    return None


@dataclass(frozen=True)
class Pattern:
    """A phrase in which the starred words are (or, as an exception, are not) a name.

    Written as words separated by spaces, with the target words between asterisks:
    ``"*אלהים* אחרים"``, ``"ברוך *המקום*"``. Hebrew words compare by skeleton; the first
    word of the phrase may carry prefix letters in the text."""

    words: tuple[str, ...]
    first: int
    last: int
    type: str | None = None

    @classmethod
    def parse(cls, text: str, type: str | None = None) -> Pattern:
        words, first, last, inside = [], None, None, False
        for raw in text.split():
            starts, ends = raw.startswith("*"), raw.endswith("*")
            raw = raw.strip("*")
            if starts:
                inside, first = True, len(words)
            if inside:
                last = len(words)
            if ends:
                inside = False
            words.append(skeleton(raw) or raw)
        if first is None:
            raise ValueError(f"Pattern {text!r} stars no word")
        return cls(tuple(words), first, last, type)


def _matches_at(pattern: Pattern, words: list[Word], i: int) -> bool:
    """Whether the pattern's words match ``words`` starting at index ``i``."""
    if i < 0 or i + len(pattern.words) > len(words):
        return False
    for k, expected in enumerate(pattern.words):
        actual = words[i + k].skeleton
        if actual == expected:
            continue
        if k == 0 and actual.endswith(expected):
            if _PREFIX_WITH_ARTICLE.fullmatch(actual[: -len(expected)]):
                continue
        # The target may carry a prefix the pattern leaves out (``לֵאלֹהִים אֲחֵרִים``),
        # but a pattern that spells a prefix (``*באלהיהם*``) needs it.
        if (
            k == pattern.first
            and _stem_of_text(expected) == expected
            and _stem_of(words[i + k]) == expected
        ):
            continue
        return False
    return True


def _stem_of(word: Word) -> str:
    found = _name_in_word(word, True)
    return word.skeleton[found[0] :] if found else word.skeleton


def _stem_of_text(text: str) -> str:
    return _stem_of(Word(0, len(text), text))


#: Phrases in which a word that looks like a name is not one: other gods, and El in the
#: names of places and people (Bethel, Asahel).
DEFAULT_EXCEPTIONS: tuple[str, ...] = (
    # Psalm 34:17: "evildoers", not the Creator. Also audit an older mistaken mark.
    "*עשי* רע",
    "*אלהים* אחרים",
    "*אלהים* אחר",
    "*אלהי* העמים",
    "*אלהי* הגוים",
    "*אלהי* נכר",
    "*אלהי* הנכר",
    "*אלהי* מצרים",
    "*אלהי* מסכה",
    "*אלהי* כסף",
    "*אלהי* זהב",
    "*אל* זר",
    "*אל* נכר",
    "*אל* אחר",
    "בית *אל*",
    "עשה *אל*",
    "יפתח *אל*",
    "*אל* פארן",
    # "Mighty mountains" (Psalms 36:7) in every translated edition: Birnbaum, Marmorstein,
    # Metsudah, Asher.
    "הררי *אל*",
    # Micah 4:5: "all the peoples walk each in the name of its god".
    "איש בשם *אלהיו*",
    # Aleinu: "and pray to a god that cannot save".
    "*אל* לא יושיע",
    # Psalm 82:1, 6: human judges, "godlike beings", not God.
    "בקרב *אלהים* ישפט",
    "אמרתי *אלהים* אתם",
    "כל *אלהים*",
    "כל *האלהים*",
    "אלהי *האלהים*",
    "אלהי *אלהים*",
    "*באלהיהם*",
    "*ובאלהיהם*",
    "השמש *אלהיהם*",
    "בידו *ד׳*",
    # The letter named, in a note on a large or small letter (``ה׳ רבתי``, the ה of
    # ``הַלַיְיָ תִּגְמְלוּ``; the ד of ``אֶחָד``).
    "*ה׳* רבתי",
    "*ד׳* רבתי",
    "*ה׳* זעירא",
    "*ד׳* זעירא",
    # The letter named in a note on pointing or the Masorah (``געיה בה׳ החלומה``).
    "*ה׳* החלומה",
    "נמסר על *ה׳*",
    # Yiddish: "the ה of the Name" (``דעם ה׳ פון שם הוי״ה``).
    "*ה׳* פון שם",
    # Men called Lord: an emperor, a king, a peer, the Lord Protector.
    "our *Lord* the Emperor",
    "our *Lord* the King",
    "*Lord* Tennyson",
    "*Lord* Protector",
    # An idol: "pray to a god who cannot save" (Aleinu).
    "a *God* who cannot save",
    # A man of David's guard (1 Chronicles 11:34).
    "*Hashem* the Gizonite",
    # The name of a hymn, cited like a title.
    "*Yah* Ribon",
    "*Yah* Ribbon",
    # Zurishaddai, a man's name (Numbers 1:6).
    "צורי *שדי*",
)

#: Hebrew epithets. HaMakom only in the phrases where it is God, never "the place".
HEBREW_EPITHETS: tuple[str | Pattern, ...] = (
    "*הקדוש ברוך הוא*",
    "*רבונו של עולם*",
    "*רבון העולמים*",
    "*רבון העולם*",
    "*רבון כל המעשים*",
    "*אדון כל הנשמות*",
    "*רבון כל העולמים*",
    "ברוך *המקום*",
    "*המקום* ברוך הוא",
    "*המקום* ינחם",
    "*המקום* ירחם",
    "*המקום* יברך",
    "לפני *המקום*",
    "רצון *המקום*",
    # The Haggadah's "what favours the Omnipresent has shown us" (Feinstein).
    "*מקום* עלינו",
    "קרבנו *המקום*",
    # Epithets every translation renders as God: the Holy One of Jacob and of Israel, the
    # Lord of lords (Deuteronomy 10:17, Psalms 136:3), the Lord before whom the earth
    # trembles (Psalms 114:7).
    "*קדוש יעקב*",
    "*קדוש ישראל*",
    "*אדני* האדנים",
    "מלפני *אדון*",
    # HaShem as a name, in the phrases where it is one: "HaShem, blessed be He", "if HaShem
    # wills". Alone it is mostly "the Name" (קידוש השם, אנשי השם).
    Pattern.parse("*השם* יתברך", CIRCUMLOCUTION),
    Pattern.parse("ירצה *השם*", CIRCUMLOCUTION),
)


#: Acronyms that are a whole epithet, as consonant skeletons with their @type: HaKadosh
#: Barukh Hu, Ribbono shel Olam and HaShem Yitbarakh. A prefix letter stays outside
#: (``שֶׁהקב״ה``).
HEBREW_EPITHET_ACRONYMS: tuple[tuple[str, str | None], ...] = (
    ("הקבה", None),
    ("רבשע", None),
    ("השית", CIRCUMLOCUTION),
)


def _acronyms(text: str) -> list[Word]:
    return [Word(m.start(), m.end(), m.group()) for m in _ACRONYM.finditer(text)]


def _acronym_epithet(acronym: Word) -> Span | None:
    """The span of an acronym that is a whole epithet, without its prefix letters."""
    s = acronym.skeleton
    for epithet, typ in HEBREW_EPITHET_ACRONYMS:
        prefix = s[: len(s) - len(epithet)]
        if s.endswith(epithet) and _PREFIX.fullmatch(prefix):
            if not _prefix_pointed(acronym, len(prefix)):
                return None
            offset = acronym.letter_offsets()[len(prefix)] if prefix else 0
            return Span(acronym.start + offset, acronym.end, typ)
    return None


@cache
def _default_exceptions() -> list[Pattern]:
    return _compile(DEFAULT_EXCEPTIONS)


def _compile(patterns: Iterable[str | Pattern]) -> list[Pattern]:
    return [p if isinstance(p, Pattern) else Pattern.parse(p) for p in patterns]


def hebrew_spans(
    text: str,
    *,
    previous_is_name: bool = False,
    exceptions: Iterable[str | Pattern] = (),
    epithets: Iterable[str | Pattern] = HEBREW_EPITHETS,
    before: str = "",
    after: str = "",
) -> list[Span]:
    """The names in a Hebrew string, as spans without their prefixes.

    ``before`` and ``after`` are the text on either side of the string (in the elements
    next to it, such as a name already marked): their words are context for exceptions
    and numbers, never marked."""
    words = _hyphens_split(hebrew_words(text))
    before_words = _hyphens_split(hebrew_words(before))[-4:]
    context = before_words + words + _hyphens_split(hebrew_words(after))[:4]
    offset = len(before_words)
    # An exception with a type marks its word with that type instead of leaving it out.
    given = _compile(exceptions)
    exception_patterns = _default_exceptions() + [e for e in given if not e.type]
    typings = [e for e in given if e.type]
    spans: list[Span] = []
    # A word inside an acronym is never a name on its own (the י of בא״י); an acronym that
    # is a whole epithet is marked whole.
    acronyms = _acronyms(text)
    in_acronym = {
        i
        for i, word in enumerate(words)
        if any(a.start <= word.start < a.end for a in acronyms)
    }
    spans += filter(None, map(_acronym_epithet, acronyms))
    taken: set[int] = set()
    for pattern in _compile(epithets):
        for i in range(len(words)):
            if _matches_at(pattern, words, i) and not (taken | in_acronym) & set(
                range(i + pattern.first, i + pattern.last + 1)
            ):
                first, last = words[i + pattern.first], words[i + pattern.last]
                start = first.start
                if pattern.first == 0:
                    # Leave prefix letters on the first word outside the mark.
                    extra = len(first.skeleton) - len(pattern.words[0])
                    if extra > 0:
                        start += first.letter_offsets()[extra]
                spans.append(Span(start, last.end, pattern.type))
                taken |= set(range(i + pattern.first, i + pattern.last + 1))
    name_at: dict[int, bool] = {}
    for i, word in enumerate(words):
        if i in in_acronym:
            name_at[i] = False
            continue
        if i in taken:
            name_at[i] = True
            continue
        joined = i == 0 or _only_separators(text[words[i - 1].end : word.start])
        before = previous_is_name if i == 0 else (name_at.get(i - 1, False) and joined)
        if i == 0 and not _only_separators(text[: word.start]):
            before = False
        found = _name_in_word(word, before)
        if found is None:
            name_at[i] = False
            continue
        prefix_letters, typ = found
        if word.geresh and (
            _is_number(context, i + offset) or _in_letter_range(text, words, i)
        ):
            name_at[i] = False
            continue
        if any(
            _matches_at(e, context, i + offset - e.first) for e in exception_patterns
        ):
            name_at[i] = False
            continue
        for t in typings:
            if _matches_at(t, context, i + offset - t.first):
                typ = t.type
        start = word.start + (
            word.letter_offsets()[prefix_letters] if prefix_letters else 0
        )
        spans.append(Span(start, word.end, typ))
        name_at[i] = True
    return sorted(spans, key=lambda s: s.start)


def _hyphens_split(words: list[Word]) -> list[Word]:
    """A hyphen that is not inside a name joins two words, like a maqaf."""
    out = []
    for word in words:
        if word.hyphenated and _name_in_word(word, True) is None:
            cut = next(i for i, c in enumerate(word.text) if c in HYPHEN)
            out.append(Word(word.start, word.start + cut, word.text[:cut]))
            out.append(Word(word.start + cut + 1, word.end, word.text[cut + 1 :]))
        else:
            out.append(word)
    return out


def _only_separators(between: str) -> bool:
    """Whether only space, maqaf, paseq or a hyphen separates two words (not a comma)."""
    return re.fullmatch(r"[\s\u05be\u05bd\u05c0\u2011-]*", between) is not None


def _in_letter_range(text: str, words: list[Word], i: int) -> bool:
    """Whether a letter with a geresh is an end of a range of numbers (``א׳-ה׳``)."""
    for left, right in ((i - 1, i), (i, i + 1)):
        other = left if left != i else right
        if 0 <= other < len(words) and words[other].geresh:
            between = text[words[left].end : words[right].start]
            if between and all(c in HYPHEN for c in between):
                return True
    return False


def _is_number(words: list[Word], i: int) -> bool:
    before = words[i - 1].skeleton if i else ""
    after = words[i + 1].skeleton if i + 1 < len(words) else ""
    return before in _NUMBER_CONTEXT_BEFORE or after in _NUMBER_CONTEXT_AFTER


# ── English ──────────────────────────────────────────────────────────────────

#: English names, case-sensitive (lowercase "god" and "lord" are not the name). The article
#: of "the Almighty", "the Eternal" and "the Holy One" stays outside.
_ENGLISH_NAMES: tuple[tuple[str, str | None], ...] = (
    (r"Holy\s+One,?\s+[Bb]lessed\s+(?:be|is)\s+He", None),
    (r"(?<=\b[Tt]he )[Bb]lessed\s+Holy\s+One\b", None),
    (r"\bHoly\s+One\b", None),
    (r"Master\s+of\s+the\s+[Uu]niverse\b", None),
    (r"Master\s+of\s+(?:the\s+)?[Ww]orlds?\b", None),
    (r"Master\s+of\s+(?:all\s+souls|might|wonders)\b", None),
    (r"Ribbono [Ss]hel [Oo]lam", None),
    (r"[Hh]a-?[Kk]adosh,? [Bb]aru(?:ch|kh) [Hh]u", None),
    (r"(?<=\b[Tt]he )Omnipresent\b", None),
    (r"\b[Hh]a-?[Mm]akom\b", None),
    (r"\bG[-\u2011\u2010'\u2019]d\b", CIRCUMLOCUTION),
    (r"\bL[-\u2011\u2010'\u2019]rd\b", CIRCUMLOCUTION),
    (r"\b(?:Hashem|HaShem|Ha-Shem|Ha-shem)\b", CIRCUMLOCUTION),
    (r"\bGOD\b", None),
    (r"\bGod\b", None),
    (r"\bLORD\b", None),
    (r"\bLord\b", None),
    # Not the adjective of "Thy Almighty power".
    (
        r"(?<!\bThy )(?<!\bthy )(?<!\bThine )(?<!\bthine )(?<!\bYour )(?<!\byour )"
        r"(?<!\bHis )(?<!\bhis )\bAlmighty\b",
        None,
    ),
    (r"(?:(?<=\b[Tt]he )|(?<=\bO ))Eternal\b|\bEternal(?= One\b)", None),
    (r"\bAdon(?:ai|oy)\b", None),
    (r"\bElohim\b", None),
    (r"\b(?:El )?Shadd?ai\b", None),
    (r"(?:(?<=\bthe )|(?<=\bThe ))Cause\b", None),
    ("(?:(?<=\\bour )|(?<=\\bOur )|(?<=\\bmy )|(?<=\\bMy )|(?<=\\bO ))Rock\\b", None),
    (
        "\\bRock(?=\\s+of\\s+(?:(?:my|our)\\s+(?:salvation|life|fortress)|the\\s+worlds|Jacob|Israel|Ages|eternit(?:y|ies)|all\\s+eternity)\\b)",
        None,
    ),
    ("\\bRock(?=\\s+(?:who\\s+is\\s+perfect|whose\\s+work\\s+is\\s+perfect)\\b)", None),
    ("\\bRock(?=\\s+is\\s+righteous\\s+and\\s+abundant\\s+in\\s+deeds\\b)", None),
    ("\\bRock(?=\\s+knows\\s+those\\s+who\\s+trust\\s+in\\s+Him\\b)", None),
    ("\\bRock(?=\\s+has\\s+clothed\\s+the\\s+creatures\\b)", None),
    ("(?<=\\bwill of the )Rock\\b", None),
    ("(?<=\\bserve their )Rock(?=,\\s+call\\s+their\\s+Creator\\b)", None),
    ("(?<=\\bconfess his sins and those of his tribe before the )Rock\\b", None),
    ("(?<=\\bkindnesses of the eternal )Rock\\b", None),
    (
        r"(?:(?<=\btheir )|(?<=\bour )|(?<=\bOur )|(?<=\bhis )|(?<=\bmy )|(?<=\bMy )|(?<=\bthe )|(?<=\bThe ))Creator\b",
        None,
    ),
    (
        r"\bCreator(?=\s+of\s+(?:dawn|the\s+beginning|the\s+great\s+lights|all|holy\s+beings)\b)",
        None,
    ),
    (r"(?:(?<=\bhis )|(?<=\bmy )|(?<=\bMy )|(?<=\bits ))Maker\b", None),
    (r"\bYH[VW]H\b", None),
    (r"\bYah\b", None),
)
_ENGLISH = re.compile(
    "|".join(f"(?P<n{i}>{p})" for i, (p, _) in enumerate(_ENGLISH_NAMES))
)

#: Pronouns: never ``j:divineName`` (the check reports one that is marked).
PRONOUNS = frozenset(
    w.lower()
    for w in (
        "He Him His Himself They Them Their Theirs Themself Themselves "
        "Thou Thee Thy Thine Thyself You Your Yours Yourself "
        "She Her Hers Herself"
    ).split()
)


def _english_excepted(text: str, span: Span, exceptions) -> bool:
    """Whether an exception in Latin script (``*Hashem* the Gizonite``) covers ``span``."""
    for pattern in _compile(exceptions):
        if any(re.search(f"[{LETTER}]", w) for w in pattern.words):
            continue
        parts = [re.escape(w) for w in pattern.words]
        inside = r"\s+".join(parts[pattern.first : pattern.last + 1])
        regex = r"\s+".join(
            [*parts[: pattern.first], f"({inside})", *parts[pattern.last + 1 :]]
        )
        for m in re.finditer(rf"\b{regex}\b", text):
            if m.span(1) == (span.start, span.end):
                return True
    return False


#: "God" joined by a hyphen to a common word ("God-fearing", "God-given") is part of that word.
#: A name joined to another name or a proper noun is still a name: "Hallelu-Yah",
#: "Adonai-nissi", "Lord-God".
_ENGLISH_COMPOUND_AFTER = re.compile(rf"^[{HYPHEN}][a-z]")


def _english_compound(name: str, after: str) -> bool:
    return name in ("God", "GOD") and bool(_ENGLISH_COMPOUND_AFTER.match(after))


def english_spans(text: str, *, before: str = "", after: str = "") -> list[Span]:
    spans = []
    context = before + text + after
    # A source line wrap is whitespace, including in a lookbehind such as "our Rock".
    # Keep an exact map so the marked span retains every original character.
    letters, offsets = [], []
    for index, character in enumerate(context):
        normalized = " " if character.isspace() else character
        if normalized == " " and letters and letters[-1] == " ":
            continue
        letters.append(normalized)
        offsets.append(index)
    for m in _ENGLISH.finditer("".join(letters)):
        start, end = offsets[m.start()], offsets[m.end() - 1] + 1
        if start < len(before) or end > len(before) + len(text):
            continue
        if _english_compound(m.group(), context[end:]):
            continue
        typ = _ENGLISH_NAMES[int(m.lastgroup[1:])][1]
        spans.append(Span(start - len(before), end - len(before), typ))
    return spans


# ── Yiddish ──────────────────────────────────────────────────────────────────

#: Yiddish names of God, as consonant skeletons: Got with its old spellings and endings
#: (``גאָטט``, ``גאָטס``, ``גאָטשׂ``, ``גאָטם``), Gotenyu, the Creator and the Most High. Hebrew
#: names inside Yiddish (``רבונו של עולם``, ``ה׳``) are matched as Hebrew.
_YIDDISH_GOT = ("גאט", "גאטט")
_YIDDISH_NAMES = (
    *(g + e for g in _YIDDISH_GOT for e in ("", "ס", "עס", "ש", "ם", "ן", "עניו")),
    "באשעפער",
    "באשעפר",
    "בשעפער",
    "בשעפר",
    *(stem + e for stem in ("אייבערשט", "אויבערשט") for e in ("ער", "ן", "נס", "ענס")),
)
#: Lord (``האַר``, ``האַרר``, ``הער``) is a name only in "Lord of the world(s)" and "Lord over
#: all lords"; alone it is any master.
_YIDDISH_LORD = ("האר", "הארר", "הער")
_YIDDISH_LORD_OF = (
    ("פון", "אלע", "וועלטן"),
    ("פון", "אלע", "וועלטען"),
    ("פון", "די", "וועלטן"),
    ("פון", "די", "וועלטען"),
    ("פון", "דער", "וועלט"),
    ("פון", "דר", "וועלט"),
    ("איבער", "אלע", "הארן"),
    ("איבער", "אלע", "הערן"),
    ("איבר", "אלע", "הערן"),
)
#: G-d: Got with a hyphen, maqaf or apostrophe for its vowel (``ג-ט``). Without one, ``גט``
#: is a bill of divorce.
_YIDDISH_GOT_SUBSTITUTE = re.compile(
    rf"(?<![{LETTER}{LIGATURES}{MARK}])ג[{MARK}]*[-\u2011\u05be'\u05f3\u2019]ט[{MARK}]*"
    rf"(?![{LETTER}{LIGATURES}{MARK}])"
)
#: The ligatures, as the letters they join.
_YIDDISH_LIGATURE_LETTERS = {"װ": "וו", "ױ": "וי", "ײ": "יי", "ײַ": "יי"}
_YIDDISH_WORD = re.compile(rf"[{LETTER}{LIGATURES}][{LETTER}{LIGATURES}{MARK}]*")
#: The indefinite article and its negative: ``אַ גאָט`` is "a god", ``קײן גאָט`` "no god". The
#: article is ``אַ`` with patah, or ``א`` unpointed; ``אָ גאָט`` (qamats) is "O God", and ``אָן``
#: is "without" (``אַן`` stands only before a vowel).
_YIDDISH_ARTICLE = frozenset({"א", "קיין"})
#: A hyphen or maqaf after Got joins it to a word: ``גאָט־פֿאָרכטיק`` "God-fearing".
_YIDDISH_COMPOUND_AFTER = re.compile(rf"^[{HYPHEN}\u05be][{LETTER}{LIGATURES}]")


def _yiddish_skeleton(word: str) -> str:
    letters = "".join(c for c in word if re.match(f"[{LETTER}{LIGATURES}]", c))
    return "".join(_YIDDISH_LIGATURE_LETTERS.get(c, c) for c in letters)


def _is_article(word: str) -> bool:
    return _yiddish_skeleton(word) in _YIDDISH_ARTICLE and QAMATS not in word


def _yiddish_excepted(words: list[str], i: int, exceptions: list[Pattern]) -> bool:
    """Whether an exception in Hebrew letters stars word ``i`` alone (skeletons)."""
    for pattern in exceptions:
        start = i - pattern.first
        if pattern.first != pattern.last or start < 0:
            continue
        if tuple(words[start : start + len(pattern.words)]) == pattern.words:
            return True
    return False


def yiddish_spans(
    text: str, *, before: str = "", exceptions: Iterable[str | Pattern] = ()
) -> list[Span]:
    """Yiddish names of God in a string in Hebrew letters. ``before`` is the text before it,
    for the article; ``exceptions`` are phrases in which the starred word is not a name
    (``*גאט* פון די פעלקער``), written with the letters a ligature joins."""
    matches = list(_YIDDISH_WORD.finditer(text))
    before_words = _YIDDISH_WORD.findall(before)[-4:]
    if not re.search(rf"[{LETTER}{LIGATURES}{MARK}]\s*$", before) or (
        matches and text[: matches[0].start()].strip()
    ):
        before_words = []
    words = [m.group() for m in matches]
    skeletons = [_yiddish_skeleton(w) for w in before_words + words]
    offset = len(before_words)
    patterns = [
        e
        for e in _compile(exceptions)
        if any(re.search(f"[{LETTER}]", w) for w in e.words)
    ]
    spans = []
    for i, m in enumerate(matches):
        s = skeletons[offset + i]
        if _yiddish_excepted(skeletons, offset + i, patterns):
            continue
        if s in _YIDDISH_NAMES:
            if s.startswith(_YIDDISH_GOT):
                if _YIDDISH_COMPOUND_AFTER.match(text[m.end() :]):
                    continue
                if i:
                    joined = text[matches[i - 1].end() : m.start()].isspace()
                    previous = words[i - 1] if joined else ""
                else:
                    previous = before_words[-1] if before_words else ""
                if previous and _is_article(previous):
                    continue
            spans.append(Span(m.start(), m.end()))
        elif s in _YIDDISH_LORD:
            following = tuple(skeletons[offset + i + 1 : offset + i + 4])
            if following in _YIDDISH_LORD_OF:
                spans.append(Span(m.start(), m.end()))
    spans += [
        Span(m.start(), m.end(), CIRCUMLOCUTION)
        for m in _YIDDISH_GOT_SUBSTITUTE.finditer(text)
    ]
    return sorted(spans, key=lambda s: s.start)


#: Yiddish in Latin letters: Got (and the German-style Gott) with its endings, Gotenyu, the
#: Most High and the Creator; not after the article ("a Got", "keyn Got").
_YIDDISH_LATIN = re.compile(
    r"(?<!\b[Aa] )(?<!\b[Kk]eyn )(?<!\b[Kk]ein )"
    r"(?:\bGott?(?:es|s|n|enyu|eniu)?\b|\b[Ee]ybershte(?:r|n|ns)\b|\bBashefer\b)"
)


def yiddish_latin_spans(text: str) -> list[Span]:
    return [
        Span(m.start(), m.end())
        for m in _YIDDISH_LATIN.finditer(text)
        if not _ENGLISH_COMPOUND_AFTER.match(text[m.end() :])
    ]


def _script(lang: str) -> str:
    """The script subtag of a language tag, lowercased ("" when it names none)."""
    for part in lang.lower().split("-")[1:]:
        if len(part) == 4 and part.isalpha():
            return part
    return ""


def _is_yiddish_in_hebrew_letters(lang: str) -> bool:
    lang = lang.lower()
    return lang.split("-")[0] == "yi" and _script(lang) in ("", "hebr")


def _matches_hebrew(lang: str) -> bool:
    """Whether a string in this language is matched against Hebrew names: Hebrew, Aramaic
    and every other language except those written in Hebrew letters that are not Hebrew,
    where only Yiddish is, for the Hebrew it quotes (``רִבּוֹנוֹ שֶׁל עוֹלָם``, ``ה׳``)."""
    lang = lang.lower()
    return not lang.startswith(
        NON_HEBREW_LANGUAGES_IN_HEBREW_SCRIPT
    ) or _is_yiddish_in_hebrew_letters(lang)


def _yiddish_spelling(string: str, span: Span) -> bool:
    """Whether a Hebrew name found in Yiddish is Yiddish spelling instead: unpointed ``יי``
    after a letter (``בּיי`` "at"), which in Hebrew is ``לַייָ`` unpointed."""
    name = string[span.start : span.end]
    return (
        skeleton(name) in ("יי", "ייי")
        and not any(c in VOWELS for c in name)
        and span.start > 0
        and re.match(f"[{LETTER}{LIGATURES}{MARK}]", string[span.start - 1]) is not None
    )


# ── Trees ────────────────────────────────────────────────────────────────────


def _language(element) -> str:
    for e in [element, *element.iterancestors()]:
        lang = e.get(XML_LANG)
        if lang:
            return lang
    return ""


def _skipped(element) -> bool:
    return any(
        isinstance(e.tag, str) and e.tag in SKIPPED_ELEMENTS
        for e in [element, *element.iterancestors()]
    )


@dataclass
class Slot:
    """A text or tail string of an element, with the language it is in."""

    element: object
    attribute: str  # "text" or "tail"
    lang: str


#: Where names are looked for: the text, and the notes and instructions in the standOff.
SCANNED_ELEMENTS = (f"{{{TEI_NS}}}text", f"{{{TEI_NS}}}standOff")
#: Inside a scanned element, never looked at: condition and setting declarations.
DECLARATION_ELEMENTS = frozenset(
    {
        f"{{{TEI_NS}}}fs",
        f"{{{TEI_NS}}}fLib",
        f"{{{TEI_NS}}}fvLib",
        f"{{{J_NS}}}condition",
        f"{{{J_NS}}}declare",
    }
)


def _slots(root, *, include_marked: bool = False) -> Iterator[Slot]:
    """Every text and tail string in the outermost ``tei:text`` and ``tei:standOff``
    elements (or in ``root`` itself if it has neither) that the marker may look at."""
    scopes = [
        t
        for t in root.iter(*SCANNED_ELEMENTS)
        if not any(a.tag in SCANNED_ELEMENTS for a in t.iterancestors())
    ] or [root]

    def skipped(element) -> bool:
        return (
            _context_skipped(element) if include_marked else _skipped(element)
        ) or any(
            e.tag in DECLARATION_ELEMENTS for e in [element, *element.iterancestors()]
        )

    for scope in scopes:
        for element in scope.iter():
            parent = element.getparent()
            if not isinstance(element.tag, str):
                # Comments and processing instructions: only their tail is text.
                if element.tail and parent is not None and not skipped(parent):
                    yield Slot(element, "tail", _language(parent))
                continue
            if element.text and not skipped(element):
                yield Slot(element, "text", _language(element))
            if element is not scope and element.tail:
                if parent is not None and not skipped(parent):
                    yield Slot(element, "tail", _language(parent))


# ── What is next to a string ─────────────────────────────────────────────────

_TRANSPARENT = frozenset(
    {
        f"{{{TEI_NS}}}pb",
        f"{{{TEI_NS}}}cb",
        f"{{{TEI_NS}}}anchor",
        f"{{{TEI_NS}}}milestone",
    }
)
#: Inline elements a word can continue into: ``לַ<hi>ייָ</hi>``.
_CONTINUING = frozenset(
    {DIVINE_NAME, f"{{{TEI_NS}}}hi", f"{{{TEI_NS}}}c", f"{{{TEI_NS}}}g"}
)
_HEBREW_CHARACTER = re.compile(rf"[{LETTER}{MARK}]")


def _transparent(node) -> bool:
    """Elements and nodes that a word runs across: a page break, an anchor, a comment."""
    if not isinstance(node.tag, str):
        return True
    if node.tag == f"{{{TEI_NS}}}lb":
        return node.get("break") == "no"
    return node.tag in _TRANSPARENT


def _text_before(node) -> str:
    """The text just before ``node`` in its parent: the preceding sibling's tail, or the
    parent's text, looking past transparent siblings with no tail and into continuing
    ones."""
    previous = node.getprevious()
    while previous is not None:
        if previous.tail:
            return previous.tail
        if _transparent(previous):
            previous = previous.getprevious()
            continue
        if isinstance(previous.tag, str) and previous.tag in _CONTINUING:
            return "".join(previous.itertext())
        return ""
    parent = node.getparent()
    return (parent.text or "") if parent is not None else ""


def _text_after_start(element) -> str:
    """The text at the start of an element's content, before or inside its first child."""
    for child in element:
        if _transparent(child):
            if child.tail:
                return child.tail
            continue
        if isinstance(child.tag, str) and child.tag in _CONTINUING:
            return "".join(child.itertext())
        return ""
    return ""


def _text_after(node) -> str:
    """The text just after ``node`` (after its tail) in its parent."""
    following = node.getnext()
    while following is not None:
        if _transparent(following):
            if following.tail:
                return following.tail
            following = following.getnext()
            continue
        if isinstance(following.tag, str) and following.tag in _CONTINUING:
            return "".join(following.itertext())
        return ""
    parent = node.getparent()
    if parent is not None and parent.tag in _CONTINUING:
        return parent.tail or ""
    return ""


def _left(slot: Slot) -> str:
    """The text that a string continues, if a word can run across from it."""
    element = slot.element
    if slot.attribute == "text":
        return _text_before(element) if element.tag in _CONTINUING else ""
    if _transparent(element):
        return _text_before(element)
    if element.tag in _CONTINUING:
        return "".join(element.itertext())
    return ""


def _right(slot: Slot) -> str:
    """The text that continues a string, if a word can run across into it."""
    element = slot.element
    if slot.attribute == "text":
        if len(element):
            return _text_after_start(element)
        return (element.tail or "") if element.tag in _CONTINUING else ""
    return _text_after(element)


def _ends_with_name(node) -> bool:
    """Whether an element's content ends with a ``j:divineName``."""
    if not isinstance(node.tag, str):
        return False
    if node.tag == DIVINE_NAME:
        return True
    children = list(node)
    if not children or (children[-1].tail or "").strip():
        return False
    return _ends_with_name(children[-1])


def _previous_is_name(slot: Slot) -> bool:
    """Whether the name nearest before a string is a ``j:divineName``, with only spaces
    between (for Tzevaot after a name: ``יְיָ <lb/>צְבָאוֹת``)."""
    if slot.attribute == "text":
        return False
    node = slot.element
    while node is not None:
        if _ends_with_name(node):
            return True
        if not _transparent(node) and node.tag != f"{{{TEI_NS}}}lb":
            return False
        node = node.getprevious()
        if node is not None and not _only_separators(node.tail or ""):
            return False
    return False


def _element_text(node) -> str:
    return "".join(node.itertext()) if isinstance(node.tag, str) else ""


def _inline(node) -> bool:
    return _transparent(node) or node.tag in _CONTINUING


def _context_before(slot: Slot) -> str:
    """The text before a string in the inline nodes next to it, a name already marked
    included: context for exceptions (``לֵ<j:divineName>אלֹהֵי</j:divineName> הָאֱלֹהִים``).
    Never across a block (a paragraph or a line)."""
    element = slot.element
    if slot.attribute == "text":
        return _text_before(element) if _inline(element) else ""
    if not _inline(element):
        return ""
    return _text_before(element) + " " + _element_text(element)


def _context_after(slot: Slot) -> str:
    """The text after a string in the inline nodes next to it."""
    if slot.attribute == "text":
        following = slot.element[0] if len(slot.element) else None
    else:
        following = slot.element.getnext()
    if following is None or not _inline(following):
        return ""
    return _element_text(following) + " " + (following.tail or "")


_LINE = f"{{{TEI_NS}}}l"


#: Elements in a line that are no part of its running text: a note, a citation.
_NOT_RUNNING = frozenset({f"{{{TEI_NS}}}note", f"{{{TEI_NS}}}bibl"})


def _running(node) -> bool:
    return isinstance(node.tag, str) and node.tag not in _NOT_RUNNING


def _line_of(slot: Slot):
    """The verse line (``tei:l``) whose running text the string is in: not a note's, or a
    citation's, in it."""
    holder = slot.element if slot.attribute == "text" else slot.element.getparent()
    for element in [holder, *holder.iterancestors()]:
        if element.tag == _LINE:
            return element
        if not _running(element):
            return None
    return None


def _running_text(element) -> str:
    out = [element.text or ""]
    for child in element:
        if _running(child):
            out.append(_running_text(child))
        out.append(child.tail or "")
    return "".join(out)


def _line_text(line) -> str:
    """A line's running text: a citation or a note in it is no part of the verse."""
    return _running_text(line)


def _adjacent_line(line, step: str):
    """The line before or after ``line`` in its stanza, past milestones and anchors."""
    sibling = getattr(line, step)()
    while sibling is not None and sibling.tag != _LINE:
        if not _transparent(sibling) and isinstance(sibling.tag, str):
            return None
        sibling = getattr(sibling, step)()
    return sibling


def _line_before(slot: Slot) -> str:
    """The line before, when the string begins its line: a verse set in short lines
    (``בְּקֶרֶב אֱלֹהִים`` / ``יִשְׁפֹּט``) is one run of words for an exception."""
    line = _line_of(slot)
    if line is None or _text_before_in(line, slot).strip():
        return ""
    previous = _adjacent_line(line, "getprevious")
    return _line_text(previous) if previous is not None else ""


def _line_after(slot: Slot) -> str:
    """The line after, when the string ends its line."""
    line = _line_of(slot)
    if line is None or _text_after_in(line, slot).strip():
        return ""
    following = _adjacent_line(line, "getnext")
    return _line_text(following) if following is not None else ""


def _split_line(line, slot: Slot) -> tuple[str, str]:
    """The line's text before and after the slot's string."""
    before: list[str] = []
    after: list[str] = []
    out = before

    def walk(element) -> None:
        nonlocal out
        if element is slot.element and slot.attribute == "text":
            out = after
        else:
            out.append(element.text or "")
        for child in element:
            if _running(child):
                walk(child)
            if child is slot.element and slot.attribute == "tail":
                out = after
            else:
                out.append(child.tail or "")

    walk(line)
    return "".join(before), "".join(after)


def _text_before_in(line, slot: Slot) -> str:
    return _split_line(line, slot)[0]


def _text_after_in(line, slot: Slot) -> str:
    return _split_line(line, slot)[1]


def _joins(left: str, right: str) -> bool:
    """Whether a Hebrew word runs from the end of ``left`` into the start of ``right``:
    letters and points on both sides, or an acronym's gershayim between letters
    (``בא״`` + ``י``)."""
    if not left or not right:
        return False
    if _HEBREW_CHARACTER.match(left[-1]) and _HEBREW_CHARACTER.match(right[0]):
        return True
    if left[-1] in GERSHAYIM:
        return bool(
            len(left) > 1
            and _HEBREW_CHARACTER.match(left[-2])
            and _acronym_continues(left[-1], right)
        )
    if right[0] in GERSHAYIM:
        return bool(
            len(right) > 1
            and _HEBREW_CHARACTER.match(left[-1])
            and _acronym_continues(right[0], right[1:])
        )
    return False


def _acronym_continues(gershayim: str, after: str) -> bool:
    """Whether ``after`` continues an acronym past ``gershayim``: a letter, and for a
    straight double quote only one letter (see :data:`_ACRONYM`)."""
    if gershayim == "\u05f4":
        return bool(_LETTER.match(after))
    return re.match(rf"[{LETTER}][{MARK}]*(?![{LETTER}{MARK}])", after) is not None


def _part_of_word(mark) -> bool:
    """Whether a mark holds only part of a Hebrew word: a letter of an acronym
    (``בא״<j:divineName>י</j:divineName>``), or letters that the word goes on after
    (``וְ<j:divineName>יַי</j:divineName>ִן``, "and wine"). A prefix letter before a mark is
    the guide's form, not part of the name's word."""
    text = "".join(mark.itertext())
    # Only the text right against the mark: across an element (a page break, another
    # mark) a missing space is a slip of the source, not one word.
    previous = mark.getprevious()
    parent = mark.getparent()
    if previous is not None:
        before = previous.tail or ""
    else:
        before = (parent.text or "") if parent is not None else ""
    after = mark.tail or ""
    if text and not _HEBREW_CHARACTER.search(text):
        # An English name in a compound ("God-fearing").
        return _english_compound(text, after)
    return bool(
        text
        and (
            (before and before[-1] in GERSHAYIM and _joins(before, text))
            or _joins(text, after)
        )
    )


def _abbreviation_of_other_word(slot: Slot) -> bool:
    """Whether a string is in a ``tei:abbr`` whose ``tei:expan`` is not a name:
    ``<choice><abbr>ד׳</abbr><expan>ארבעה</expan></choice>`` is the number four."""
    abbr = f"{{{TEI_NS}}}abbr"
    node = slot.element if slot.attribute == "text" else slot.element.getparent()
    for element in [node, *node.iterancestors()]:
        if element.tag != abbr:
            continue
        choice = element.getparent()
        expansions = [] if choice is None else choice.findall(f"{{{TEI_NS}}}expan")
        if not expansions:
            return False
        text = " ".join(_element_text(e) for e in expansions)
        return not (hebrew_spans(text) or english_spans(text))
    return False


def spans_for(slot: Slot, string: str, exceptions=()) -> list[Span]:
    spans: list[Span] = []
    lang = slot.lang.lower()
    if _matches_hebrew(lang):
        if _abbreviation_of_other_word(slot):
            return []
        spans += hebrew_spans(
            string,
            previous_is_name=_previous_is_name(slot),
            exceptions=exceptions,
            before=_line_before(slot) + " " + _context_before(slot),
            after=_context_after(slot) + " " + _line_after(slot),
        )
        # A word that runs into the next or the previous element is not marked.
        joined_left = _joins(_left(slot), string)
        joined_right = _joins(string, _right(slot))
        words = hebrew_words(string)
        if words:
            first, last = words[0], words[-1]
            spans = [
                span
                for span in spans
                if not (joined_left and first.start == 0 and span.start < first.end)
                and not (
                    joined_right and last.end == len(string) and span.end > last.start
                )
            ]
    if _is_yiddish_in_hebrew_letters(lang):
        spans = [s for s in spans if not _yiddish_spelling(string, s)]
        spans += [
            span
            for span in yiddish_spans(
                string,
                before=_context_before(slot),
                exceptions=_default_exceptions() + _compile(exceptions),
            )
            if not (_joins(_left(slot), string) and span.start == 0)
            and not (_joins(string, _right(slot)) and span.end == len(string))
        ]
    elif lang.startswith("yi") and _script(lang) == "latn":
        spans += [
            span
            for span in yiddish_latin_spans(string)
            if not _english_excepted(
                string, span, _default_exceptions() + _compile(exceptions)
            )
        ]
    if lang.startswith("en"):
        spans += [
            span
            for span in english_spans(
                string, before=_context_before(slot), after=_context_after(slot)
            )
            if not _english_excepted(
                string, span, _default_exceptions() + _compile(exceptions)
            )
        ]
    spans.sort(key=lambda s: s.start)
    kept: list[Span] = []
    for span in spans:
        if not kept or span.start >= kept[-1].end:
            kept.append(span)
    return kept


def _wrap(slot: Slot, spans: list[Span]) -> None:
    string = getattr(slot.element, slot.attribute)
    pieces = []
    end = 0
    for span in spans:
        pieces.append((string[end : span.start], span))
        end = span.end
    rest = string[end:]
    setattr(slot.element, slot.attribute, pieces[0][0] if pieces else string)
    previous = None
    for index, (_, span) in enumerate(pieces):
        mark = etree.Element(DIVINE_NAME, nsmap={"j": J_NS})
        if span.type:
            mark.set("type", span.type)
        mark.text = string[span.start : span.end]
        mark.tail = pieces[index + 1][0] if index + 1 < len(pieces) else rest
        if previous is not None:
            previous.addnext(mark)
        elif slot.attribute == "text":
            slot.element.insert(0, mark)
        else:
            slot.element.addnext(mark)
        previous = mark


def _mark_corrections(mark) -> tuple[int, str | None]:
    """What a mark that exists needs: how many characters of prefix to move out of it
    (``<j:divineName>וֵאלֹהֵי</j:divineName>``), and the @type it lacks (a ``ד׳`` marked
    without ``type="circumlocution"``). Only a mark that holds one word, and nothing but
    text, is looked at."""
    if len(mark) or not mark.text or mark.text != mark.text.strip():
        return 0, None
    if not _matches_hebrew(_language(mark)):
        return 0, None
    text = mark.text
    words = hebrew_words(text)
    typ = None
    prefix_end = 0
    if len(words) == 1 and (words[0].start, words[0].end) == (0, len(text)):
        found = _name_in_word(words[0], True)
        if found is None:
            return 0, None
        letters, typ = found
        if letters:
            prefix_end = words[0].letter_offsets()[letters]
    elif not words:
        spans = english_spans(text)
        if len(spans) == 1 and (spans[0].start, spans[0].end) == (0, len(text)):
            typ = spans[0].type
    if mark.get("type"):
        typ = None
    return prefix_end, typ


def normalize_marks(root) -> int:
    """Bring existing marks to the guide's form: a prefix letter outside the mark, a
    substitute spelling typed ``circumlocution``, and no mark on part of a word (it is
    unwrapped). Returns the number of marks changed."""
    partial = [m for m in root.iter(DIVINE_NAME) if _part_of_word(m)]
    for mark in partial:
        mark.tag = "_unwrap_"
    if partial:
        etree.strip_tags(root, "_unwrap_")
    changed = len(partial)
    for mark in list(root.iter(DIVINE_NAME)):
        prefix_end, typ = _mark_corrections(mark)
        if prefix_end:
            prefix, mark.text = mark.text[:prefix_end], mark.text[prefix_end:]
            previous = mark.getprevious()
            if previous is not None:
                previous.tail = (previous.tail or "") + prefix
            else:
                parent = mark.getparent()
                parent.text = (parent.text or "") + prefix
        if typ:
            mark.set("type", typ)
        changed += bool(prefix_end or typ)
    return changed


def _context_skipped(element) -> bool:
    return any(
        isinstance(e.tag, str)
        and e.tag in (SKIPPED_ELEMENTS | DECLARATION_ELEMENTS) - {DIVINE_NAME}
        for e in [element, *element.iterancestors()]
    )


#: Exceptions that hold in one verse of Scripture, by the verse's path in the ``bible:``
#: namespace (``exodus/21/6``).
VERSE_EXCEPTIONS_PATH = Path(__file__).with_name("divine_names_verses.yaml")
BIBLE_PREFIX = "urn:x-opensiddur:text:bible:"
MILESTONE = f"{{{TEI_NS}}}milestone"


@cache
def verse_exceptions(path: Path = VERSE_EXCEPTIONS_PATH) -> dict[str, list[Pattern]]:
    """The reviewed exceptions of each verse, by its ``bible:`` URN.

    The file maps a verse path to a list of entries, each a ``pattern`` and the ``reason``.
    The starred word is not a name there, unless the entry has a ``type``
    (``interpretation``): then it is marked with that type."""
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return {
        BIBLE_PREFIX + str(verse): [
            Pattern.parse(entry["pattern"], entry.get("type")) for entry in entries
        ]
        for verse, entries in data.items()
    }


def _verses(root) -> dict[tuple[object, str], str]:
    """The verse each text and tail string of ``root`` is in: in the text, the ``corresp`` of
    the last ``tei:milestone[@unit="verse"]`` before it; in a note of the standOff, the verse
    of the anchor its ``@target`` names (none, for a note that names no anchor)."""
    found: dict[tuple[object, str], str] = {}
    at_anchor: dict[str, str] = {}
    current = ""

    def walk(element) -> None:
        nonlocal current
        if element.tag == MILESTONE and element.get("unit") == "verse":
            current = element.get("corresp") or ""
        if isinstance(element.tag, str) and element.get(XML_ID):
            at_anchor[element.get(XML_ID)] = current
        found[(element, "text")] = current
        for child in element:  # comments and processing instructions too
            walk(child)
        found[(element, "tail")] = current

    texts = [t for t in root.iter(f"{{{TEI_NS}}}text")] or [root]
    for text in texts[:1]:
        walk(text)
    for stand_off in root.iter(f"{{{TEI_NS}}}standOff"):
        for note in stand_off:
            target = (note.get("target") or "").split()
            current = at_anchor.get(target[0].lstrip("#"), "") if target else ""
            walk(note)
    return found


EDITION_EXCEPTIONS_PATH = Path(__file__).with_name("divine_names_editions.yaml")


@cache
def edition_exceptions(
    path: Path = EDITION_EXCEPTIONS_PATH,
) -> dict[str, list[Pattern]]:
    """Reviewed readings of translated editions, separate from Scripture decisions."""
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return {
        project: [
            Pattern.parse(entry["pattern"], entry.get("type")) for entry in entries
        ]
        for project, entries in data.items()
    }


def _document_project(root) -> str | None:
    document = root.getroottree().getroot()
    if project := document.get(f"{{{PROCESSING_NS}}}project"):
        return project
    publication = document.find(
        f"{{{TEI_NS}}}teiHeader/{{{TEI_NS}}}fileDesc/{{{TEI_NS}}}publicationStmt"
    )
    if publication is not None:
        for identity in publication.findall(f"{{{TEI_NS}}}idno[@type='urn']"):
            value = "".join(identity.itertext()).strip()
            if "@" in value:
                return value.rsplit("@", 1)[1]
    return None


def _project_for_field(root, project=None):
    """Resolve edition ownership identically for vocabulary and bounded contexts."""
    default = _document_project(root)

    def resolve(node, attribute):
        if project is not None:
            return project
        owner = node if attribute == "text" else node.getparent()
        return next(
            (
                ancestor.get(f"{{{PROCESSING_NS}}}project")
                for ancestor in [owner, *owner.iterancestors()]
                if ancestor.get(f"{{{PROCESSING_NS}}}project")
            ),
            default,
        )

    return resolve


def _scoped(
    root,
    exceptions,
    by_verse: Mapping[str, list[Pattern]] | None,
    project: str | None = None,
    *,
    include_marked: bool = False,
) -> Iterator[tuple[Slot, list[Pattern]]]:
    """Every slot of ``root`` with the exceptions that hold in it: ``exceptions`` and
    those of its verse."""
    by_verse = by_verse or {}
    verses = _verses(root) if by_verse else {}
    by_edition = edition_exceptions()
    resolve_project = _project_for_field(root, project)
    for slot in list(_slots(root, include_marked=include_marked)):
        nearest = resolve_project(slot.element, slot.attribute)
        verse = verses.get((slot.element, slot.attribute), "")
        yield slot, exceptions + by_edition.get(nearest, []) + by_verse.get(verse, [])


def _explicit_context_exclusions(root, exceptions, by_verse, project):
    """Keep explicit negatives authoritative across inline name-context matches.

    Ranges use the unchanged block text, so wrapping names and moving tails does
    not invalidate them. Each range keeps its own slot's edition/verse scope;
    exceptions in a neighboring verse or nested note cannot leak into the match.
    Default vocabulary exceptions remain available to contextual disambiguation.
    """
    from bisect import bisect_left

    from .divine_name_contexts import BLOCKS, block_view

    scoped = {
        (slot.element, slot.attribute): [
            pattern for pattern in patterns if not pattern.type
        ]
        for slot, patterns in _scoped(
            root, exceptions, by_verse, project, include_marked=True
        )
    }
    excluded = {}
    for block in root.iter():
        if block.tag not in BLOCKS:
            continue
        view, positions, fields, _ranges = block_view(block)
        if not positions:
            continue
        patterns = {}
        for node, attr, lo, hi in fields:
            at = bisect_left(positions, lo)
            if at == len(positions) or positions[at] >= hi:
                continue
            for pattern in scoped.get((node, attr), ()):
                key = (pattern.words, pattern.first, pattern.last)
                patterns.setdefault(key, (pattern, []))[1].append((lo, hi))
        words = _hyphens_split(hebrew_words(view)) if patterns else []
        for pattern, active_fields in patterns.values():
            ranges = []
            if any(re.search(f"[{LETTER}]", word) for word in pattern.words):
                for start in range(len(words) - len(pattern.words) + 1):
                    if _matches_at(pattern, words, start):
                        ranges.append(
                            (
                                words[start + pattern.first].start,
                                words[start + pattern.last].end,
                            )
                        )
            else:
                parts = [re.escape(word) for word in pattern.words]
                inside = r"\s+".join(parts[pattern.first : pattern.last + 1])
                regex = r"\s+".join(
                    [*parts[: pattern.first], f"({inside})", *parts[pattern.last + 1 :]]
                )
                ranges.extend(
                    match.span(1) for match in re.finditer(rf"\b{regex}\b", view)
                )
            for a, b in ranges:
                for lo, hi in active_fields:
                    first = max(a, bisect_left(positions, lo))
                    last = min(b, bisect_left(positions, hi))
                    if first < last:
                        excluded.setdefault(block, []).append(
                            (positions[first], positions[last - 1] + 1)
                        )
    return excluded


def mark_divine_names(
    root,
    *,
    exceptions: Iterable[str | Pattern] = (),
    verse_exceptions: Mapping[str, list[Pattern]] | None = None,
    project: str | None = None,
) -> int:
    """Wrap every unmarked name in ``root``'s text and standOff in ``j:divineName``.

    Existing marks are kept, brought to the guide's form first (:func:`normalize_marks`).
    A word split across elements is not marked. ``verse_exceptions`` holds the exceptions
    of single verses, by ``bible:`` URN: an edition of Scripture passes the reviewed list,
    :func:`verse_exceptions`. Translated-edition readings follow publication metadata
    or an explicit ``project`` for detached fragments. Returns the number of marks added."""
    exceptions = _compile(exceptions)
    normalize_marks(root)
    from .divine_name_contexts import mark_context_names

    excluded = _explicit_context_exclusions(root, exceptions, verse_exceptions, project)
    added = 0
    # Collect first: wrapping adds elements, and the tails of new marks are already done.
    for slot, scoped in list(_scoped(root, exceptions, verse_exceptions, project)):
        string = getattr(slot.element, slot.attribute)
        spans = spans_for(slot, string, scoped)
        if spans:
            _wrap(slot, spans)
            added += len(spans)
    # General whole-name vocabulary wins over a shorter reviewed contextual core.
    # Contexts can enlarge a whole mark but may never narrow it.
    added += mark_context_names(
        root,
        skipped=_context_skipped,
        language=_language,
        excluded=excluded,
        project_for_field=_project_for_field(root, project),
    )
    return added


def mark_divine_names_in_text(xml: str, **kwargs) -> str:
    """:func:`mark_divine_names` for a serialized document; unchanged, byte for byte,
    when it has nothing to mark."""
    from opensiddur.importer.util.block_milestones import transform_text

    def transform(root) -> bool:
        changed = normalize_marks(root)
        return bool(mark_divine_names(root, **kwargs) or changed)

    return transform_text(xml, transform)


def mark_divine_names_in_file(path: Path, **kwargs) -> bool:
    """:func:`mark_divine_names_in_text` on a file, in place; whether it changed."""
    text = path.read_text(encoding="utf-8")
    marked = mark_divine_names_in_text(text, **kwargs)
    if marked == text:
        return False
    path.write_text(marked, encoding="utf-8")
    return True


@dataclass(frozen=True)
class Finding:
    #: "unmarked", "pronoun", "prefix-inside", "untyped", "part-of-word" (a mark to
    #: unwrap), "excepted" (a mark on a word an exception says is no name: one left from
    #: before the exception) or "ligature" (a Yiddish ligature in Hebrew or Aramaic text)
    kind: str
    text: str
    context: str
    line: int | None
    type: str | None = None


#: The elements whose text is one run of words, for the context of a mark.
_BLOCKS = frozenset(
    f"{{{TEI_NS}}}{name}" for name in ("p", "lg", "ab", "head", "note", "item")
)


def _block_context(mark) -> tuple[str, str]:
    """The text before and after ``mark`` in its paragraph or stanza: an exception may
    reach across lines (``בְּקֶרֶב אֱלֹהִים`` / ``יִשְׁפֹּט``)."""
    block = next((a for a in mark.iterancestors() if a.tag in _BLOCKS), None)
    if block is None:
        block = mark.getparent()
    before: list[str] = []
    after: list[str] = []
    out = before

    def walk(element) -> None:
        nonlocal out
        if element is mark:
            out = after
            return
        if isinstance(element.tag, str):
            out.append(element.text or "")
            for child in element:
                walk(child)
                out.append(" " + (child.tail or ""))

    walk(block)
    return "".join(before), "".join(after)


def _excepted(mark, exceptions: list[Pattern]) -> bool:
    """Whether an exception (the defaults or ``exceptions``) says the marked word is no
    name: one is near it (:func:`_excepted_nearby`), and the marker, given the text with
    the mark taken away, does not mark it."""
    if len(mark) or not _excepted_nearby(mark, exceptions):
        return False
    steps = []
    node = mark
    while node.getparent() is not None:
        steps.append(node.getparent().index(node))
        node = node.getparent()
    twin = deepcopy(node)
    for step in reversed(steps):
        twin = twin[step]
    parent, previous = twin.getparent(), twin.getprevious()
    text = twin.text or ""
    if previous is not None:
        element, attribute = previous, "tail"
    else:
        element, attribute = parent, "text"
    start = len(getattr(element, attribute) or "")
    setattr(
        element,
        attribute,
        (getattr(element, attribute) or "") + text + (twin.tail or ""),
    )
    parent.remove(twin)
    string = getattr(element, attribute)
    spans = spans_for(Slot(element, attribute, _language(parent)), string, exceptions)
    return not any(s.start < start + len(text) and s.end > start for s in spans)


def _excepted_nearby(mark, exceptions: list[Pattern]) -> bool:
    """Whether an exception matches the marked word in the words of its whole paragraph or
    stanza: a quick test, more generous than the marker's own context."""
    text = "".join(mark.itertext())
    before, after = _block_context(mark)
    patterns = _default_exceptions() + [e for e in exceptions if not e.type]
    words = _hyphens_split(hebrew_words(text))
    if words:
        # A reviewed contextual mark need not belong to the general bare-name
        # vocabulary. Explicit negative patterns must audit those marks too.
        if len(words) != 1:
            return False
        before_words = _hyphens_split(hebrew_words(before))[-4:]
        context = before_words + words + _hyphens_split(hebrew_words(after))[:4]
        i = len(before_words)
        return any(_matches_at(e, context, i - e.first) for e in patterns)
    whole = " ".join(before.split()[-4:])
    whole = (whole + " " if whole else "") + text
    span = Span(len(whole) - len(text), len(whole))
    return _english_excepted(whole + " " + " ".join(after.split()[:4]), span, patterns)


def check(
    root,
    *,
    exceptions: Iterable[str | Pattern] = (),
    verse_exceptions: Mapping[str, list[Pattern]] | None = None,
    project: str | None = None,
) -> list[Finding]:
    """The names :func:`mark_divine_names` would mark, marks that hold a pronoun, marks
    :func:`normalize_marks` would change, and Yiddish ligatures in Hebrew and Aramaic
    text."""
    exceptions = _compile(exceptions)
    from .divine_name_contexts import context_matches

    excluded = _explicit_context_exclusions(root, exceptions, verse_exceptions, project)
    findings = []
    for block, a, b, typ in context_matches(
        root,
        skipped=_context_skipped,
        language=_language,
        excluded=excluded,
        project_for_field=_project_for_field(root, project),
    ):
        text = "".join(block.itertext())
        findings.append(
            Finding(
                "unmarked",
                text[a:b],
                text[max(0, a - 30) : b + 30],
                block.sourceline,
                typ,
            )
        )
    for slot, scoped in _scoped(root, exceptions, verse_exceptions, project):
        string = getattr(slot.element, slot.attribute)
        if slot.lang.lower().split("-")[0] in LIGATURE_FREE_LANGUAGES:
            for m in re.finditer(f"[{LIGATURES}]", string):
                context = string[max(0, m.start() - 30) : m.end() + 30].strip()
                findings.append(
                    Finding(
                        "ligature",
                        m.group(),
                        " ".join(context.split()),
                        slot.element.sourceline,
                    )
                )
        for span in spans_for(slot, string, scoped):
            context = string[max(0, span.start - 30) : span.end + 30].strip()
            findings.append(
                Finding(
                    "unmarked",
                    string[span.start : span.end],
                    " ".join(context.split()),
                    slot.element.sourceline,
                    span.type,
                )
            )
    for mark in root.iter(DIVINE_NAME):
        text = "".join(mark.itertext()).strip()
        if text.lower() in PRONOUNS:
            findings.append(Finding("pronoun", text, text, mark.sourceline))
            continue
        if _part_of_word(mark):
            context = _text_before(mark)[-30:] + text + (mark.tail or "")[:30]
            findings.append(
                Finding(
                    "part-of-word", text, " ".join(context.split()), mark.sourceline
                )
            )
            continue
        if _excepted(mark, exceptions):
            findings.append(Finding("excepted", text, text, mark.sourceline))
            continue
        prefix_end, typ = _mark_corrections(mark)
        if prefix_end:
            findings.append(Finding("prefix-inside", text, text, mark.sourceline))
        if typ:
            findings.append(Finding("untyped", text, text, mark.sourceline, typ))
    return findings


def unwrap_pronouns(root) -> int:
    """Remove ``j:divineName`` from marks that hold only a pronoun, keeping the text."""
    marks = [
        m
        for m in root.iter(DIVINE_NAME)
        if "".join(m.itertext()).strip().lower() in PRONOUNS
    ]
    for mark in marks:
        mark.tag = "_unwrap_"
    etree.strip_tags(root, "_unwrap_")
    return len(marks)


def _files(paths: Iterable[Path]) -> Iterator[Path]:
    for path in paths:
        if path.is_dir():
            yield from sorted(p for p in path.rglob("*.xml"))
        else:
            yield path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "paths", nargs="+", type=Path, help="project directories or files"
    )
    parser.add_argument(
        "--summary", action="store_true", help="only count findings per file"
    )
    parser.add_argument(
        "--scripture",
        action="store_true",
        help="apply the reviewed decisions for single verses (divine_names_verses.yaml), "
        "as the Tanakh importers do",
    )
    parser.add_argument(
        "--write",
        action="store_true",
        help="mark the names in place instead of listing them, for files no importer "
        "can regenerate (a file with nothing to change is left byte for byte)",
    )
    parser.add_argument(
        "--scripture-projects",
        action="append",
        default=[],
        metavar="PATTERN",
        help="apply the verse decisions, as --scripture does, only to files in a directory "
        "whose name matches this glob (repeatable), e.g. 'tanakh-*'",
    )
    parser.add_argument(
        "--github-annotations",
        action="store_true",
        help="also emit a ::error workflow command for each finding",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        help="root that --github-annotations file paths are made relative to",
    )
    args = parser.parse_args(argv)
    by_verse = verse_exceptions() if args.scripture or args.scripture_projects else None

    def exceptions_for(path: Path) -> dict[str, list[Pattern]] | None:
        if args.scripture or by_verse is None:
            return by_verse
        # The directories from the one named on the command line down to the file, or
        # the file's own directory: never the ones above them (a checkout's own folder).
        for root in args.paths:
            if root.is_dir() and path.is_relative_to(root):
                parts = (root.name, *path.relative_to(root).parent.parts)
                break
        else:
            parts = (path.parent.name,)
        if any(
            fnmatch.fnmatchcase(part, pattern)
            for part in parts
            for pattern in args.scripture_projects
        ):
            return by_verse
        return None

    if args.write:
        changed = 0
        for path in _files(args.paths):
            changed += mark_divine_names_in_file(
                path, verse_exceptions=exceptions_for(path)
            )
        print(f"{changed} files changed", file=sys.stderr)
        return 0
    total = 0
    for path in _files(args.paths):
        findings = check(
            etree.parse(str(path)).getroot(), verse_exceptions=exceptions_for(path)
        )
        total += len(findings)
        if args.github_annotations:
            shown = path
            if args.repo_root is not None:
                try:
                    shown = path.resolve().relative_to(args.repo_root.resolve())
                except ValueError:
                    pass
            for f in findings:
                label = f.kind + (f" ({f.type})" if f.type else "")
                message = f"{label}: {f.text}"
                for char, escaped in (("%", "%25"), ("\r", "%0D"), ("\n", "%0A")):
                    message = message.replace(char, escaped)
                print(f"::error file={shown},line={f.line}::{message}")
        if not findings:
            continue
        if args.summary:
            counts = Counter(f.kind for f in findings)
            print(
                f"{path}: " + ", ".join(f"{n} {k}" for k, n in sorted(counts.items()))
            )
            continue
        for f in findings:
            label = f.kind + (f" ({f.type})" if f.type else "")
            print(f"{path}:{f.line}: {label}: {f.text}\t{f.context}")
    print(f"{total} findings", file=sys.stderr)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
