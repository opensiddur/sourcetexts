"""Context-sensitive God references must preserve exact documentary readings."""

import unittest

import pytest
from lxml import etree

from opensiddur.importer.util import divine_name_contexts as c
from opensiddur.importer.util.divine_names import DIVINE_NAME, check, mark_divine_names

T = "http://www.tei-c.org/ns/1.0"
J = "http://jewishliturgy.org/ns/jlptei/2"


@pytest.fixture
def contexts(monkeypatch):
    def set_rows(*rows):
        monkeypatch.setattr(c, "CONTEXT_NAMES", rows)
        c.compiled_contexts.cache_clear()

    yield set_rows
    c.compiled_contexts.cache_clear()


def paragraph(text, lang="en"):
    return etree.fromstring(
        f'<p xmlns="{T}" xmlns:j="{J}" xml:lang="{lang}">{text}</p>'
    )


def test_context_is_required_and_idempotent(contexts):
    contexts(("en", "Thou art my", "Father", "and my King.", None, True, True))
    root = paragraph("Thou art my Father and my King.")
    assert check(root)[0].text == "Father"
    assert mark_divine_names(root) == 1
    assert "".join(root.itertext()) == "Thou art my Father and my King."
    assert mark_divine_names(root) == 0
    assert not check(root)
    for text in (
        "Jacob is my Father and my King.",
        "Thou art my Father and my King. Tomorrow",
        "His Father wept.",
    ):
        assert mark_divine_names(paragraph(text)) == 0


def test_pointing_sensitive_and_prefix_outside(contexts):
    contexts(("he", "סלח לנו", c.normalized_map("יוֹצְרֵנוּ")[0], "", None, True, True))
    root = paragraph("סלח לנו יוֹצְרֵנוּ", "he")
    assert mark_divine_names(root) == 1
    assert "".join(root.find(DIVINE_NAME).itertext()) == "יוֹצְרֵנוּ"
    assert mark_divine_names(paragraph("סלח לנו יִצְרֵנוּ", "he")) == 0


def test_inline_acrostic_attributes_and_tail_preserved(contexts):
    contexts(("en", "My", "Maker", "hears.", None, True, True))
    root = paragraph('My <seg type="acrostic" n="M">M</seg>aker hears.')
    before = "".join(root.itertext())
    assert mark_divine_names(root) == 1
    mark = root.find(DIVINE_NAME)
    assert "".join(mark.itertext()) == "Maker"
    assert mark[0].get("n") == "M"
    assert "".join(root.itertext()) == before
    assert mark.tail == " hears."
    assert mark_divine_names(root) == 0


def test_whole_name_can_enclose_old_mark(contexts):
    contexts(("en", "", "Lord of Wonders", "!", None, True, True))
    root = paragraph("<j:divineName>Lord</j:divineName> of Wonders!")
    assert mark_divine_names(root) == 1
    assert len(list(root.iter(DIVINE_NAME))) == 1
    assert "".join(root[0].itertext()) == "Lord of Wonders"


@pytest.mark.parametrize("tag", ["ref", "title", "bibl", "num", "idno", "code"])
def test_metadata_not_marked(contexts, tag):
    contexts(("en", "My", "Maker", "hears.", None, True, True))
    root = paragraph(f"My <{tag}>Maker</{tag}> hears.")
    assert mark_divine_names(root) == 0


def test_substitute_type_and_foreign_language(contexts):
    contexts(("he", "אנא", "השם", "", "circumlocution", True, True))
    root = paragraph("אנא השם", "he")
    assert mark_divine_names(root) == 1
    assert root[0].get("type") == "circumlocution"
    assert mark_divine_names(paragraph("אנא השם", "yi")) == 0


def test_no_crossing_unrelated_inline_container(contexts):
    contexts(("en", "My", "Maker", "hears.", None, True, True))
    root = paragraph("My <seg>Make</seg>r hears.")
    assert mark_divine_names(root) == 1
    assert root[0][0].tag.endswith("seg")
    assert "".join(root.itertext()) == "My Maker hears."


def test_mixed_block_notes_do_not_supply_context(contexts):
    contexts(("en", "My", "Maker", "hears.", None, True, True))
    root = paragraph("My <note>editorial words</note>Maker hears.")
    assert mark_divine_names(root) == 1
    assert "".join(root.itertext()) == "My editorial wordsMaker hears."


def test_enlarging_attributed_name_refuses_before_mutation(contexts):
    contexts(("en", "", "Lord of Wonders", "!", None, True, True))
    root = paragraph(
        '<j:divineName xml:id="god-id" rend="smallcaps">Lord</j:divineName> of Wonders!'
    )
    original = etree.tostring(root)
    with pytest.raises(ValueError, match="attributes"):
        mark_divine_names(root)
    assert etree.tostring(root) == original


def test_no_unreviewed_embedded_word(contexts):
    contexts(("en", "My", "Maker", "hears.", None, True, True))
    assert mark_divine_names(paragraph("MyMaker hears.")) == 0
    contexts(("en", "Hallelu", "yah", "", None, True, True, True, False))
    root = paragraph("Halleluyah")
    assert mark_divine_names(root) == 1
    assert "".join(root[0].itertext()) == "yah"


def test_existing_text_scope_excludes_other_blocks(contexts):
    contexts(("en", "My", "Maker", "hears.", None, True, True))
    root = etree.fromstring(
        f'<TEI xmlns="{T}" xml:lang="en"><text/><extra><p>My Maker hears.</p></extra></TEI>'
    )
    assert mark_divine_names(root) == 0


def test_alternatives_are_independent_contexts(contexts):
    contexts(("en", "My", "Maker", "hears.", None, True, True))
    root = paragraph(
        "<choice><j:option>My Maker hears.</j:option><j:option>My Maker hears.</j:option></choice>"
    )
    assert mark_divine_names(root) == 2
    assert len(list(root.iter(DIVINE_NAME))) == 2
    assert mark_divine_names(root) == 0


def test_crossing_refuses_all_collected_matches_before_mutation(contexts):
    contexts(("en", "My", "Maker", "hears.", None, True, True))
    root = etree.fromstring(
        f'<text xmlns="{T}" xml:lang="en"><p>My <seg>Make</seg>r hears.</p><p>My Maker hears.</p></text>'
    )
    # Complete inline segments are retained inside the name.
    assert mark_divine_names(root) == 2
    root = etree.fromstring(
        f'<text xmlns="{T}" xml:lang="en"><p><seg>My Make</seg>r hears.</p><p>My Maker hears.</p></text>'
    )
    original = etree.tostring(root)
    with pytest.raises(ValueError, match="crosses"):
        c.mark_context_names(root, skipped=lambda n: False, language=lambda n: "en")
    assert etree.tostring(root) == original


def test_general_whole_epithet_wins_over_reviewed_short_core(contexts):
    name = "אֲדוֹן כָּל־הַנְּשָׁמוֹת"
    normalized = c.normalized_map(name)[0]
    core = c.normalized_map("אֲדוֹן")[0]
    contexts(("he", "", core, normalized[len(core) :].lstrip(), None, True, True))
    root = paragraph(name, "he")
    mark_divine_names(root)
    assert len(list(root.iter(DIVINE_NAME))) == 1
    assert "".join(root[0].itertext()) == name


def test_same_interval_conflicting_types_refused(contexts):
    row = ("en", "My", "Maker", "hears.", None, True, True)
    contexts(row, (*row[:4], "circumlocution", *row[5:]))
    root = paragraph("My Maker hears.")
    original = etree.tostring(root)
    with pytest.raises(ValueError, match="same interval"):
        c.mark_context_names(root, skipped=lambda n: False, language=lambda n: "en")
    assert etree.tostring(root) == original


def test_pointed_prefix_and_no_unreviewed_word_join(contexts):
    before = c.normalized_map("לְ")[0]
    name = "יוֹצְרֵנוּ"
    contexts(
        ("he", before, c.normalized_map(name)[0], "", None, True, True, True, False)
    )
    root = paragraph("לְ" + name, "he")
    mark_divine_names(root)
    assert root.text == "לְ"
    assert "".join(root[0].itertext()) == name
    contexts(
        (
            "he",
            c.normalized_map("סלח לנו")[0],
            c.normalized_map(name)[0],
            "",
            None,
            True,
            True,
        )
    )
    assert mark_divine_names(paragraph("סלח לנו" + name, "he")) == 0


@pytest.mark.parametrize(
    "wrapper",
    [
        "<teiHeader>{}</teiHeader>",
        "<fs>{}</fs>",
        "<fLib>{}</fLib>",
        "<fvLib>{}</fvLib>",
        "<j:condition>{}</j:condition>",
        "<j:declare>{}</j:declare>",
    ],
)
def test_declaration_contexts_are_skipped(contexts, wrapper):
    contexts(("en", "My", "Maker", "hears.", None, True, True))
    root = etree.fromstring(
        f'<text xmlns="{T}" xmlns:j="{J}" xml:lang="en">{wrapper.format("<p>My Maker hears.</p>")}</text>'
    )
    assert mark_divine_names(root) == 0


def test_crossing_nested_note_refuses_without_mutation(contexts):
    contexts(("en", "My", "Maker", "hears.", None, True, True))
    root = paragraph("My Ma<note>editorial</note>ker hears.")
    original = etree.tostring(root)
    with pytest.raises(ValueError, match="unrelated block"):
        c.mark_context_names(root, skipped=lambda n: False, language=lambda n: "en")
    assert etree.tostring(root) == original


def test_nested_block_in_enclosed_acrostic_refuses(contexts):
    contexts(("en", "My", "Maker", "hears.", None, True, True))
    root = paragraph('My <seg type="acrostic">M<note>x</note>a</seg>ker hears.')
    original = etree.tostring(root)
    with pytest.raises(ValueError, match="unrelated block"):
        c.mark_context_names(root, skipped=lambda n: False, language=lambda n: "en")
    assert etree.tostring(root) == original


def test_pointed_word_join_and_extra_point_are_excluded(contexts):
    name = c.normalized_map("יוֹצְרֵנוּ")[0]
    contexts(("he", c.normalized_map("סלח לָנוּ")[0], name, "", None, True, True))
    assert mark_divine_names(paragraph("סלח לָנוּיוֹצְרֵנוּ", "he")) == 0
    contexts(("en", "My", "Maker", "hears.", None, True, True))
    assert not list(
        c.context_matches(
            paragraph("My Maker\u0301 hears."),
            skipped=lambda n: False,
            language=lambda n: "en",
        )
    )


def test_translated_edition_decides_instead_of_a_global_verse_rule():
    project = "prayerbook_for_the_day_of_atonement-heidenheim-1965-he"
    original = "אין כמוך בֵאלֹהִים"
    root = paragraph(original, "he")
    assert mark_divine_names(root, project=project) == 0
    assert not check(root, project=project)
    assert "".join(root.itertext()) == original
    other = paragraph(original, "he")
    assert mark_divine_names(other, project="siddur-birnbaum-1949-he") == 1


def test_publication_and_parallel_owner_select_their_own_edition():
    project = "prayerbook_for_the_day_of_atonement-heidenheim-1965-he"
    root = etree.fromstring(
        f'<TEI xmlns="{T}" xmlns:p="http://jewishliturgy.org/ns/processing" xml:lang="he"><teiHeader><fileDesc><publicationStmt><idno type="urn">urn:test@{project}</idno></publicationStmt></fileDesc></teiHeader><text><body><p>אין כמוך בֵאלֹהִים</p><p:parallelItem p:project="siddur-birnbaum-1949-he"><p>אין כמוך בֵאלֹהִים</p></p:parallelItem></body></text></TEI>'
    )
    assert mark_divine_names(root) == 1
    paragraphs = list(root.iter("{" + T + "}p"))
    assert not list(paragraphs[0].iter(DIVINE_NAME))
    assert len(list(paragraphs[1].iter(DIVINE_NAME))) == 1
    assert not check(root)


class TestEditionHatovReadings(unittest.TestCase):
    def test_vocative_is_distinct_from_the_quality_of_the_name(self):
        # This edition's longer context distinguishes its two English readings:
        # the vocative All-benevolent, and "whose name is goodness".
        vocative = (
            "שִׁמְךָ בֶּאֱמֶת הָאֵל יְשׁוּעָתֵֽנוּ וְעֶזְרָתֵֽנוּ סֶֽלָה. בָּרוּךְ אַתָּה יְיָ הַטּוֹב שִׁמְךָ וּלְךָ נָאֶה לְהוֹדוֹת:"
        )
        quality = vocative.replace("שִׁמְךָ בֶּאֱמֶת", "שִׁמְךָ־בֶּאֱמֶת")
        for text, expected in ((vocative, True), (quality, False)):
            with self.subTest(vocative=expected):
                text = c.normalized_map(text)[0]
                root = paragraph(text, "he")
                mark_divine_names(root)
                marked = any(
                    c.normalized_map("".join(name.itertext()))[0]
                    == c.normalized_map("הַטּוֹב")[0]
                    for name in root.iter(DIVINE_NAME)
                )
                self.assertEqual(marked, expected)
                self.assertEqual("".join(root.itertext()), text)


class TestEditionContextNames(unittest.TestCase):
    def setUp(self):
        from unittest.mock import patch

        self.row = (
            "en",
            "A bounded",
            "Watchkeeper",
            "hears us.",
            None,
            True,
            True,
            False,
            False,
        )
        self.patch = patch.object(
            c, "EDITION_CONTEXT_NAMES", {"edition_one": (self.row,)}
        )
        self.patch.start()
        c.compiled_contexts.cache_clear()

    def tearDown(self):
        self.patch.stop()
        c.compiled_contexts.cache_clear()

    def document(self, text, project="edition_one"):
        return etree.fromstring(
            f'<TEI xmlns="{T}" xmlns:j="{J}" '
            'xmlns:p="http://jewishliturgy.org/ns/processing" xml:lang="en">'
            '<teiHeader><fileDesc><publicationStmt><idno type="urn">'
            f"urn:x-opensiddur:text:prayer:synthetic@{project}"
            "</idno></publicationStmt></fileDesc></teiHeader>"
            f"<text><body><p>{text}</p></body></text></TEI>"
        )

    def test_header_and_explicit_project_select_marking_and_audit(self):
        for project in ("edition_one", "edition_two"):
            with self.subTest(project=project):
                root = self.document("A bounded Watchkeeper hears us.", project)
                expected = 1 if project == "edition_one" else 0
                self.assertEqual(expected, len(check(root)))
                self.assertEqual(expected, mark_divine_names(root))
                self.assertEqual(0, mark_divine_names(root))
                self.assertEqual([], check(root))
                self.assertEqual(
                    "A bounded Watchkeeper hears us.",
                    "".join(root.find(f"{{{T}}}text").itertext()),
                )
        detached = paragraph("A bounded Watchkeeper hears us.")
        self.assertEqual(0, mark_divine_names(detached))
        self.assertEqual(1, mark_divine_names(detached, project="edition_one"))

    def test_nested_project_and_tail_ownership_do_not_leak(self):
        root = self.document(
            '<seg p:project="edition_two">A bounded Watchkeeper hears us.</seg>'
        )
        self.assertEqual([], check(root))
        self.assertEqual(0, mark_divine_names(root))
        root = self.document(
            'A bounded <seg p:project="edition_two">Watch</seg>keeper hears us.'
        )
        self.assertEqual(0, mark_divine_names(root))
        # An explicit fragment owner overrides inherited processing metadata,
        # just as it does for edition-specific negative vocabulary rules.
        self.assertEqual(1, mark_divine_names(root, project="edition_one"))

    def test_explicit_negative_wins_over_edition_positive(self):
        root = self.document("A bounded Watchkeeper hears us.")
        exceptions = ["A bounded *Watchkeeper* hears us"]
        self.assertEqual(0, mark_divine_names(root, exceptions=exceptions))
        self.assertEqual([], check(root, exceptions=exceptions))


class EvildoersAreNotDivineNamesTests(unittest.TestCase):
    def test_psalm_34_names_the_lord_but_not_the_evildoers(self):
        root = paragraph("פְּנֵי יְהֹוָה בְּעֹֽשֵׂי רָע לְהַכְרִית מֵאֶֽרֶץ זִכְרָם:", "he")
        self.assertNotIn("עֹֽשֵׂי", [finding.text for finding in check(root)])
        mark_divine_names(root)
        self.assertEqual(
            ["יְהֹוָה"], ["".join(mark.itertext()) for mark in root.iter(DIVINE_NAME)]
        )
        self.assertEqual([], check(root))

    def test_audit_identifies_a_legacy_mark_on_evildoers(self):
        root = paragraph(
            "פְּנֵי <j:divineName>יְהֹוָה</j:divineName> בְּ<j:divineName>עֹֽשֵׂי</j:divineName> רָע לְהַכְרִית מֵאֶֽרֶץ זִכְרָם:",
            "he",
        )
        self.assertEqual(
            [("excepted", "עֹֽשֵׂי")],
            [(finding.kind, finding.text) for finding in check(root)],
        )
