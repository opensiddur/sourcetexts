"""Later Selichot cannot truncate or overwrite the accepted Musaf continuation."""

import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from lxml import etree

from opensiddur.importer.marmorstein_yom_kippur_day import BOOK, PROJECTS, build
from opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation import (
    PREVIOUS_URN as OPENING_URN,
)
from opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation import (
    append_to_opening,
)
from opensiddur.importer.marmorstein_yom_kippur_day.musaf_selichot import (
    BATCH,
    PREVIOUS_STEM,
    PREVIOUS_URN,
    SERVICE_STEM,
    SERVICE_URN,
    append_to_continuation,
    preserve_approved_selichot,
    service_document,
    tighten_variant_punctuation,
    validate_output_ownership,
)
from opensiddur.importer.marmorstein_yom_kippur_day.shacharit_close import NS, T
from opensiddur.importer.scan.authoring import normalized_xml

XML = "{http://www.w3.org/XML/1998/namespace}"


class TestMusafSelichot(unittest.TestCase):
    def provider(self, urn, lang="he"):
        root = etree.Element(T + "TEI", nsmap={"tei": T[1:-1], "j": NS["j"]})
        root.set(XML + "lang", lang)
        publication = etree.SubElement(
            etree.SubElement(etree.SubElement(root, T + "teiHeader"), T + "fileDesc"),
            T + "publicationStmt",
        )
        etree.SubElement(publication, T + "idno", type="urn").text = (
            urn + "@" + PROJECTS[lang]
        )
        section = etree.SubElement(
            etree.SubElement(etree.SubElement(root, T + "text"), T + "body"),
            T + "div",
            corresp=urn,
        )
        etree.SubElement(section, T + "p").text = "Earlier recitation"
        return root

    def test_fresh_and_loaded_predecessors_append_identical_bytes(self):
        for append, identity in [
            (append_to_opening, OPENING_URN),
            (append_to_continuation, PREVIOUS_URN),
        ]:
            for lang in PROJECTS:
                fresh = self.provider(identity, lang)
                paragraph = fresh.find(T + "text/" + T + "body/" + T + "div/" + T + "p")
                paragraph.text = "יְרוּשָׁלָֽ͏ִם\u00a0·"
                original = etree.tostring(fresh)
                loaded = etree.fromstring(normalized_xml(fresh).encode("utf-8"))
                direct = append(fresh, lang)
                reparsed = append(loaded, lang)
                self.assertEqual(normalized_xml(direct), normalized_xml(reparsed))
                self.assertEqual(original, etree.tostring(fresh))
                self.assertEqual(
                    paragraph.text,
                    direct.find(T + "text/" + T + "body/" + T + "div/" + T + "p").text,
                )
                self.assertEqual(
                    normalized_xml(direct), normalized_xml(append(direct, lang))
                )
                self.assertEqual(1, len(direct.xpath("//j:transclude", namespaces=NS)))

    def test_append_preserves_prior_scopes_and_words_in_both_languages(self):
        for lang in PROJECTS:
            prior = self.provider(PREVIOUS_URN, lang)
            section = prior.find(T + "text/" + T + "body/" + T + "div")
            etree.SubElement(
                section, "{" + NS["j"] + "}endConditional", target="#prior"
            )
            before = etree.tostring(prior)
            result = append_to_continuation(prior, lang)
            self.assertEqual(before, etree.tostring(prior))
            actual = result.find(T + "text/" + T + "body/" + T + "div")
            self.assertEqual("Earlier recitation", actual[0].text)
            self.assertEqual("#prior", actual[-2].get("target"))
            self.assertEqual(
                SERVICE_URN + "@" + PROJECTS[lang], actual[-1].get("target")
            )
            self.assertEqual(
                etree.tostring(result),
                etree.tostring(append_to_continuation(result, lang)),
            )

    def test_wrong_publication_or_language_is_not_an_appendable_service(self):
        for changed in ["language", "publication", "root"]:
            root = self.provider(PREVIOUS_URN)
            if changed == "language":
                root.set(XML + "lang", "en")
            elif changed == "publication":
                root.find(".//" + T + "idno").text = SERVICE_URN + "@" + PROJECTS["he"]
            else:
                root.find(T + "text/" + T + "body/" + T + "div").set(
                    "corresp", SERVICE_URN
                )
            with (
                self.subTest(changed=changed),
                self.assertRaisesRegex(ValueError, "identity or language"),
            ):
                append_to_continuation(root, "he")

    def test_duplicate_nested_nonfinal_and_inline_entries_are_rejected(self):
        for changed in ["duplicate", "nested", "nonfinal", "inline"]:
            root = append_to_continuation(self.provider(PREVIOUS_URN), "he")
            section = root.find(T + "text/" + T + "body/" + T + "div")
            call = section[-1]
            if changed == "duplicate":
                section.append(deepcopy(call))
            elif changed == "nested":
                etree.SubElement(section, T + "div").append(call)
            elif changed == "nonfinal":
                etree.SubElement(section, T + "p").text = "Unrelated later words"
            else:
                call.set("type", "inline")
            with (
                self.subTest(changed=changed),
                self.assertRaisesRegex(ValueError, "once at the end"),
            ):
                append_to_continuation(root, "he")

    def test_unaccepted_receipt_is_checked_before_any_earlier_build(self):
        with tempfile.TemporaryDirectory() as temporary:
            sources, projects = Path(temporary) / "sources", Path(temporary) / "project"
            directory = sources / BOOK / BATCH
            directory.mkdir(parents=True)
            (directory / "encoding_recipe.json").write_text("{}", encoding="utf-8")
            with (
                patch.object(build, "_build") as earlier,
                self.assertRaises(FileNotFoundError),
            ):
                build.main(
                    [
                        "--source-root",
                        str(sources),
                        "--project-directory",
                        str(projects),
                    ]
                )
            earlier.assert_not_called()

    def test_orphan_approved_later_recipe_cannot_start_earlier_writes(self):
        with tempfile.TemporaryDirectory() as temporary:
            sources, projects = Path(temporary) / "sources", Path(temporary) / "project"
            directory = sources / BOOK / BATCH
            directory.mkdir(parents=True)
            (directory / "encoding_recipe.json").write_text("{}", encoding="utf-8")
            with (
                patch(
                    "opensiddur.importer.marmorstein_yom_kippur_day.continuation.approved_recipe",
                    return_value={},
                ),
                patch.object(build, "_build") as earlier,
            ):
                with self.assertRaisesRegex(ValueError, "approved continuation recipe"):
                    build.main(
                        [
                            "--source-root",
                            str(sources),
                            "--project-directory",
                            str(projects),
                        ]
                    )
            earlier.assert_not_called()

    def test_standalone_rebuild_preserves_only_a_reviewed_matching_later_provider(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            directory = base / "project" / PROJECTS["he"]
            directory.mkdir(parents=True)
            original = self.provider(PREVIOUS_URN)
            (directory / (PREVIOUS_STEM + ".xml")).write_bytes(
                etree.tostring(append_to_continuation(original, "he"))
            )
            provider = directory / (SERVICE_STEM + ".xml")
            with patch(
                "opensiddur.importer.marmorstein_yom_kippur_day.musaf_selichot.approved_recipe"
            ) as approval:
                with self.assertRaisesRegex(ValueError, "provider is missing"):
                    preserve_approved_selichot(
                        original, "he", base / "source", base / "project"
                    )
                approval.assert_called_once_with(base / "source" / BOOK / BATCH)
            provider.write_bytes(etree.tostring(self.provider(SERVICE_URN, "en")))
            with (
                patch(
                    "opensiddur.importer.marmorstein_yom_kippur_day.musaf_selichot.approved_recipe"
                ),
                self.assertRaisesRegex(ValueError, "identity or language"),
            ):
                preserve_approved_selichot(
                    original, "he", base / "source", base / "project"
                )
            provider.write_bytes(etree.tostring(self.provider(SERVICE_URN)))
            with patch(
                "opensiddur.importer.marmorstein_yom_kippur_day.musaf_selichot.approved_recipe"
            ):
                result = preserve_approved_selichot(
                    original, "he", base / "source", base / "project"
                )
            self.assertEqual(
                etree.tostring(append_to_continuation(original, "he")),
                etree.tostring(result),
            )

    def test_no_later_entry_does_not_require_an_approval_or_read_new_sources(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            root = self.provider(PREVIOUS_URN)
            with patch(
                "opensiddur.importer.marmorstein_yom_kippur_day.musaf_selichot.approved_recipe"
            ) as approval:
                self.assertIs(root, preserve_approved_selichot(root, "he", base, base))
            approval.assert_not_called()

    def test_structural_output_cannot_overwrite_foreign_or_earlier_source_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary) / PROJECTS["he"]
            base.mkdir()
            destination = base / (SERVICE_STEM + ".xml")
            candidate = self.provider(SERVICE_URN)
            for actual in [
                self.provider(PREVIOUS_URN),
                self.provider(SERVICE_URN, "en"),
            ]:
                destination.write_bytes(etree.tostring(actual))
                with self.assertRaisesRegex(ValueError, "identity or language"):
                    validate_output_ownership([(destination, candidate)])
            destination.write_bytes(etree.tostring(candidate))
            validate_output_ownership([(destination, candidate)])
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                validate_output_ownership(
                    [(destination, candidate), (destination, candidate)]
                )


class TestMusafSelichotWitnessScopes(unittest.TestCase):
    def test_absent_translation_does_not_emit_empty_regional_scopes(self):
        root = SERVICE_URN + "/synthetic"
        units = []
        order = []
        for key, witnesses in [("paired", ["he", "en"]), ("hebrew", ["he"])]:
            identity = root + "/" + key
            units.append(
                {
                    "stem": key,
                    "urn": identity,
                    "languages": {lang: [{}] for lang in witnesses},
                }
            )
            order.append(
                {
                    "key": key,
                    "witnesses": witnesses,
                    "conditions": [
                        {
                            "type": "opensiddur:rite",
                            "features": {"frankfurt_am_main": True},
                        }
                    ],
                    "condition_labels": [
                        {
                            "text": "Regional order",
                            "language": "en",
                            "witnesses": witnesses,
                        }
                    ],
                    "ranges": [
                        {
                            "target": identity,
                            "witnesses": witnesses,
                            "parts": [{"target": identity, "witnesses": witnesses}],
                        }
                    ],
                }
            )
        recipe = {"title": {"he": "סדר", "en": "Order"}, "units": units, "order": order}
        original = deepcopy(recipe)
        for lang, expected in [("he", 2), ("en", 1)]:
            result = service_document(recipe, lang)
            self.assertEqual(
                expected, len(result.xpath("//j:conditional", namespaces=NS))
            )
            self.assertEqual(
                expected, len(result.xpath("//j:transclude", namespaces=NS))
            )
            self.assertEqual(
                expected, len(result.xpath("//j:endConditional", namespaces=NS))
            )
            if lang == "en":
                self.assertFalse(
                    result.xpath(
                        "//j:transclude[contains(@target, '/hebrew')]", namespaces=NS
                    )
                )
        self.assertEqual(original, recipe)

    def test_unspecified_witness_list_preserves_shared_source_call(self):
        identity = SERVICE_URN + "/synthetic/shared"
        recipe = {
            "title": {"he": "סדר", "en": "Order"},
            "units": [
                {
                    "stem": "shared",
                    "urn": identity,
                    "languages": {"he": [{}], "en": [{}]},
                }
            ],
            "order": [
                {
                    "key": "shared",
                    "ranges": [
                        {
                            "target": identity,
                            "witnesses": ["he", "en"],
                            "parts": [{"target": identity, "witnesses": ["he", "en"]}],
                        }
                    ],
                }
            ],
        }
        for lang in PROJECTS:
            result = service_document(recipe, lang)
            calls = result.xpath("//j:transclude/@target", namespaces=NS)
            self.assertEqual([identity + "@" + PROJECTS[lang]], calls)

    def test_missing_item_witnesses_uses_monolingual_range_and_keeps_end_direction(
        self,
    ):
        identity = SERVICE_URN + "/synthetic/monolingual"
        recipe = {
            "title": {"he": "סדר", "en": "Order"},
            "units": [
                {
                    "stem": "local",
                    "urn": identity,
                    "languages": {"he": [{}], "en": [{}]},
                }
            ],
            "order": [
                {
                    "key": "local",
                    "conditions": [
                        {
                            "type": "opensiddur:rite",
                            "features": {"frankfurt_am_main": True},
                        }
                    ],
                    "ranges": [
                        {
                            "target": identity,
                            "witnesses": ["he"],
                            "parts": [{"target": identity, "witnesses": ["he"]}],
                            "instructions_after": [
                                {
                                    "text": "Continue here",
                                    "language": "en",
                                    "witnesses": ["he"],
                                }
                            ],
                        }
                    ],
                }
            ],
        }
        he = service_document(recipe, "he")
        en = service_document(recipe, "en")
        self.assertEqual(1, len(he.xpath("//j:conditional", namespaces=NS)))
        self.assertEqual(
            ["Continue here"], he.xpath("//tei:note/text()", namespaces=NS)
        )
        self.assertFalse(
            en.xpath("//j:conditional | //tei:note | //j:transclude", namespaces=NS)
        )
        children = list(he.xpath("//tei:note", namespaces=NS)[0].getparent())
        self.assertGreater(
            children.index(he.xpath("//tei:note", namespaces=NS)[0]),
            children.index(he.xpath("//j:transclude", namespaces=NS)[0]),
        )

    def test_bilingual_words_keep_gate_with_one_language_condition_caption(self):
        identity = SERVICE_URN + "/synthetic/bilingual"
        recipe = {
            "title": {"he": "סדר", "en": "Order"},
            "units": [
                {
                    "stem": "paired",
                    "urn": identity,
                    "languages": {"he": [{}], "en": [{}]},
                }
            ],
            "order": [
                {
                    "key": "paired",
                    "witnesses": ["he", "en"],
                    "conditions": [
                        {
                            "type": "opensiddur:rite",
                            "features": {"frankfurt_am_main": True},
                        }
                    ],
                    "condition_labels": [
                        {
                            "text": "Regional caption",
                            "language": "en",
                            "witnesses": ["he"],
                        }
                    ],
                    "ranges": [
                        {
                            "target": identity,
                            "witnesses": ["he", "en"],
                            "parts": [{"target": identity, "witnesses": ["he", "en"]}],
                        }
                    ],
                }
            ],
        }
        for lang in PROJECTS:
            root = service_document(recipe, lang)
            self.assertEqual(1, len(root.xpath("//j:conditional", namespaces=NS)))
            self.assertEqual(1, len(root.xpath("//j:transclude", namespaces=NS)))
            self.assertEqual(
                1 if lang == "he" else 0,
                len(root.xpath("//j:conditional/tei:note", namespaces=NS)),
            )


class TestVariantPunctuation(unittest.TestCase):
    def fixture(self, following):
        return etree.fromstring(
            (
                f'<tei:TEI xmlns:tei="{T[1:-1]}"><tei:standOff><tei:note target="#v">'
                '<tei:seg type="variant">נ״א אחרת</tei:seg></tei:note></tei:standOff>'
                '<tei:text><tei:body><tei:p><tei:seg source="urn:example:source">'
                'מלה<tei:anchor xml:id="v"/> </tei:seg> '
                '<tei:milestone unit="prayer-part" corresp="urn:example:part"/>'
                '<tei:pb facs="https://example.org/scan"/>'
                f"{following}</tei:p></tei:body></tei:text></tei:TEI>"
            ).encode()
        )

    def test_variant_separator_across_source_boundaries(self):
        root = self.fixture('<tei:seg source="urn:example:source">:</tei:seg> אחר')
        attrs = [dict(n.attrib) for n in root.iter()]
        result = tighten_variant_punctuation(root)
        paragraph = result.find(".//" + T + "p")
        self.assertEqual("".join(paragraph.itertext()), "מלה: אחר")
        self.assertEqual([dict(n.attrib) for n in result.iter()], attrs)
        self.assertEqual(result.find(".//" + T + "note").xpath("string()"), "נ״א אחרת")

    def test_variant_does_not_join_words_or_cross_paragraphs(self):
        for following in ["<tei:seg>מלה</tei:seg>", "</tei:p><tei:p>:"]:
            with self.subTest(following=following):
                root = self.fixture(following)
                before = etree.tostring(root)
                self.assertEqual(
                    etree.tostring(tighten_variant_punctuation(root)), before
                )

    def test_unrelated_source_punctuation_retains_its_spacing(self):
        root = self.fixture("<tei:seg>:</tei:seg> אחר")
        root.find(".//" + T + "seg").set("type", "citation")
        before = etree.tostring(root)
        self.assertEqual(etree.tostring(tighten_variant_punctuation(root)), before)

    def test_variant_does_not_leave_an_enclosing_choice(self):
        root = self.fixture("<tei:seg>:</tei:seg> אחר")
        paragraph = root.find(".//" + T + "p")
        source = paragraph[0]
        choice = etree.Element(T + "choice")
        original = etree.SubElement(choice, T + "orig")
        paragraph.replace(source, choice)
        original.append(source)
        before = etree.tostring(root)
        self.assertEqual(etree.tostring(tighten_variant_punctuation(root)), before)
