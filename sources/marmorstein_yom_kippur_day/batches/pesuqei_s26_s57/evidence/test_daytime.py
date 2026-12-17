"""The daytime witness owns its title, credits and physical scan provenance."""

import unittest

from opensiddur.importer.marmorstein_yom_kippur_day import (
    IDENTIFIER,
    PROJECTS,
    ROOT_URN,
)
from opensiddur.importer.marmorstein_yom_kippur_day.build import opening_document
from opensiddur.importer.scan.authoring import TEI

N = {"tei": TEI}


class TestDaytimeFrontMatter(unittest.TestCase):
    def test_each_language_retains_the_physical_volume_frontmatter(self):
        pages = [
            {
                "scan_page": 3,
                "kind": "title",
                "language": "en",
                "lines": ["Synthetic title", "Synthetic credit", "Synthetic imprint"],
            }
        ]
        layouts = {"3": {"main": [0], "bylines": [[1]], "imprint": [2]}}
        for lang in ("he", "en"):
            with self.subTest(lang=lang):
                root = opening_document(lang, pages, layouts)
                self.assertEqual(
                    ROOT_URN + "@" + PROJECTS[lang],
                    root.find(
                        "tei:teiHeader/tei:fileDesc/tei:publicationStmt/tei:idno", N
                    ).text,
                )
                marker = root.find("tei:text/tei:front/tei:pb", N)
                self.assertIn(IDENTIFIER + "/page/n2", marker.get("facs"))
                self.assertIsNone(marker.get("n"))
                title = root.find("tei:text/tei:front/tei:titlePage", N)
                self.assertEqual(
                    "en", title.get("{http://www.w3.org/XML/1998/namespace}lang")
                )
                self.assertEqual(
                    ["Synthetic title", "Synthetic credit", "Synthetic imprint"],
                    ["".join(n.itertext()) for n in title],
                )

    def test_layout_cannot_drop_a_printed_line(self):
        pages = [
            {
                "scan_page": 2,
                "kind": "title",
                "language": "he",
                "lines": ["Title", "Credit", "Imprint"],
            }
        ]
        with self.assertRaisesRegex(ValueError, "cover each printed line once"):
            opening_document(
                "he", pages, {"2": {"main": [0], "bylines": [], "imprint": [2]}}
            )


class TestDaytimeMorningWitnesses(unittest.TestCase):
    def _unit(self, segments):
        return {
            "stem": "synthetic_excerpt",
            "urn": "urn:x-opensiddur:text:prayer:synthetic_excerpt",
            "title": {"he": "Synthetic"},
            "languages": {"he": segments},
        }

    def test_partial_chapters_have_distinct_scopes_without_printed_numbers(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.morning import (
            literal_witness,
        )

        segments = [
            {
                "paragraph": 1,
                "source_reference": f"urn:x-opensiddur:text:bible:psalms/1/{verse}",
                "source": f"urn:x-opensiddur:text:bible:psalms/1/{verse}",
                "fragments": [{"scan": "s8", "printed_page": "2", "text": text}],
            }
            for verse, text in [(1, "מלה"), (2, "מלים")]
        ]
        root = literal_witness(self._unit(segments), "he")
        chapters = root.xpath(
            '//tei:milestone[@unit="chapter"][@corresp]', namespaces=N
        )
        self.assertTrue(chapters)
        self.assertEqual(len(chapters), len({n.get("corresp") for n in chapters}))
        self.assertTrue(all(n.get("corresp").startswith(ROOT_URN) for n in chapters))
        self.assertTrue(
            all(
                n.get("source") == "urn:x-opensiddur:text:bible:psalms/1"
                for n in chapters
            )
        )
        self.assertFalse(
            root.xpath(
                '//tei:milestone[@unit="chapter" or @unit="verse"][@n]', namespaces=N
            )
        )

    def test_half_verse_semantics_survive_number_suppression(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.morning import (
            literal_witness,
        )

        verse = "urn:x-opensiddur:text:bible:psalms/55/15"
        unit = self._unit(
            [
                {
                    "paragraph": 1,
                    "source_reference": verse,
                    "source": verse,
                    "source_reference_part": {
                        "unit": "half-verse",
                        "n": "b",
                        "corresp": verse + "/b",
                    },
                    "fragments": [{"scan": "s8", "printed_page": "2", "text": "מלה"}],
                }
            ]
        )
        root = literal_witness(unit, "he")
        markers = root.xpath(
            '//tei:milestone[@unit="half-verse"][@corresp]', namespaces=N
        )
        self.assertEqual(["b"], [n.get("n") for n in markers])

    def test_complete_paragraph_ranges_have_a_caller_boundary(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.morning import (
            service_document,
        )

        keys = ("yigdal", "eizehu_meqoman", "middot")
        units = {
            key: {
                "stem": key,
                "urn": "urn:x-opensiddur:text:prayer:" + key,
                "languages": {"he": []},
            }
            for key in keys
        }
        plan = {
            "documentary_order": [{"key": key} for key in keys],
            "local_instructions": [],
        }
        _, preface = service_document(plan, units, "he", {})
        ns = {**N, "j": "http://jewishliturgy.org/ns/jlptei/2"}
        paragraphs = preface.xpath("//tei:p[j:transclude]", namespaces=ns)
        self.assertEqual(len(paragraphs), 2)
        self.assertEqual(
            [p[0].get("target").split("@")[0].rsplit(":", 1)[-1] for p in paragraphs],
            ["eizehu_meqoman", "middot"],
        )


class TestDaytimePesuqei(unittest.TestCase):
    def test_rehoming_changes_only_edition_urns(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.pesuqei import (
            edition_contexts,
        )

        canonical = "urn:x-opensiddur:text:bible:psalms/1"
        arrangement = "urn:x-opensiddur:text:siddur:rosh_hashanah/day_two/repeat"
        printed = "Printed words rosh_hashanah/day_two/repeat"
        result = edition_contexts(
            {"urn": arrangement, "source": canonical, "text": printed}
        )
        self.assertEqual(ROOT_URN + "/repeat", result["urn"])
        self.assertEqual(canonical, result["source"])
        self.assertEqual(printed, result["text"])

    def test_documentary_omission_and_range_keep_caller_paragraph(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.pesuqei import (
            service_document,
        )

        chapter = "urn:x-opensiddur:text:bible:psalms/1"
        recipe = {
            "units": [
                {"stem": "excerpt", "urn": chapter, "languages": {"he": [], "en": []}},
                {
                    "stem": "repeat",
                    "urn": ROOT_URN + "/repeat",
                    "languages": {"he": []},
                },
            ],
            "order": [
                {
                    "key": "excerpt",
                    "ranges": [
                        {"target": chapter + "/1", "witnesses": ["he", "en"]},
                        {"target": chapter + "/2", "witnesses": ["he"]},
                        {"target": chapter + "/3", "witnesses": ["he", "en"]},
                    ],
                },
                {"key": "repeat", "hebrew_only_repeat": True},
            ],
        }
        ns = {"tei": TEI, "j": "http://jewishliturgy.org/ns/jlptei/2"}
        en = service_document(recipe, "en")
        calls = en.xpath("//j:transclude/@target", namespaces=ns)
        self.assertEqual(
            [chapter + "/1@" + PROJECTS["en"], chapter + "/3@" + PROJECTS["en"]], calls
        )
        self.assertEqual(2, len(en.xpath("//tei:p/j:transclude", namespaces=ns)))
        he = service_document(recipe, "he")
        self.assertEqual(4, len(he.xpath("//j:transclude", namespaces=ns)))
        recipe["units"][1]["languages"]["en"] = []
        with self.assertRaisesRegex(ValueError, "cannot invent English"):
            service_document(recipe, "he")

    def test_context_chapters_end_before_unrelated_bounded_quote(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.pesuqei import (
            source_witness,
        )

        source = "urn:x-opensiddur:text:bible:psalms/1/1"
        unit = {
            "stem": "example",
            "urn": ROOT_URN + "/example",
            "title": {"he": "Example"},
            "languages": {
                "he": [
                    {
                        "paragraph": 1,
                        "corresp": ROOT_URN + "/example/1",
                        "reference_unit": "verse",
                        "source": source,
                        "fragments": [{"scan": "s26", "text": "מלה"}],
                    },
                    {
                        "paragraph": 1,
                        "source": "urn:x-opensiddur:text:bible:psalms/2/1",
                        "fragments": [{"scan": "s26", "text": "אחרת"}],
                    },
                ]
            },
        }
        root = source_witness(unit, "he")
        chapters = root.xpath('//tei:milestone[@unit="chapter"]', namespaces=N)
        self.assertEqual(2, len(chapters))
        self.assertEqual(
            "urn:x-opensiddur:text:bible:psalms/1", chapters[0].get("source")
        )
        self.assertTrue(chapters[0].get("corresp").startswith(ROOT_URN))
        self.assertIsNone(chapters[1].get("corresp"))
        self.assertIsNone(chapters[1].get("source"))

    def test_instruction_retained_even_without_prayer_counterpart(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.pesuqei import (
            service_document,
        )

        recipe = {
            "units": [
                {
                    "stem": "example",
                    "urn": ROOT_URN + "/example",
                    "languages": {"he": []},
                }
            ],
            "order": [
                {
                    "key": "example",
                    "instructions": [
                        {
                            "witnesses": ["en"],
                            "language": "en",
                            "facs": "https://example.org/scan",
                            "text": "Printed instruction.",
                        }
                    ],
                }
            ],
        }
        root = service_document(recipe, "en")
        self.assertEqual(
            ["Printed instruction."], root.xpath("//tei:note/text()", namespaces=N)
        )
        self.assertFalse(root.xpath('//*[local-name()="transclude"]'))

    def test_continuation_stays_under_actual_shacharit_heading_once(self):
        from lxml import etree

        from opensiddur.importer.marmorstein_yom_kippur_day.pesuqei import (
            SERVICE_URN,
            append_sequence,
        )

        root = etree.fromstring(
            (
                '<div xmlns="'
                + TEI
                + '"><div xml:id="morning_blessings"><head>Morning Prayer</head></div></div>'
            ).encode()
        )
        result = append_sequence(root, "en")
        parent = result.find("tei:div", N)
        self.assertEqual("Morning Prayer", parent.find("tei:head", N).text)
        self.assertEqual(SERVICE_URN + "@" + PROJECTS["en"], parent[-1].get("target"))
        with self.assertRaisesRegex(ValueError, "already appended"):
            append_sequence(result, "en")
        self.assertEqual(1, len(root.find("tei:div", N)))

    def test_unapproved_or_stale_source_writes_no_project_files(self):
        import hashlib
        import json
        import tempfile
        from pathlib import Path

        from opensiddur.importer.marmorstein_yom_kippur_day import BOOK
        from opensiddur.importer.marmorstein_yom_kippur_day.pesuqei import BATCH, main

        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            batch = directory / BOOK / BATCH
            batch.mkdir(parents=True)
            resolved = b"{}\n"
            digest = hashlib.sha256(resolved).hexdigest()
            (batch / "resolved.json").write_bytes(resolved)
            output = directory / "project"
            cases = [
                ("stale", "approved_source_only", digest),
                (digest, "pending", digest),
                (digest, "approved_source_only", "stale"),
            ]
            for recipe_hash, status, approved_hash in cases:
                with self.subTest(
                    recipe_hash=recipe_hash, status=status, approved_hash=approved_hash
                ):
                    (batch / "encoding_recipe.json").write_text(
                        json.dumps({"resolved_sha256": recipe_hash})
                    )
                    (batch / "source_approval.json").write_text(
                        json.dumps(
                            {"status": status, "working_readings_sha256": approved_hash}
                        )
                    )
                    with self.assertRaisesRegex(
                        ValueError, "approval is missing or stale"
                    ):
                        main(
                            [
                                "--source-root",
                                str(directory),
                                "--project-directory",
                                str(output),
                            ]
                        )
                    self.assertFalse(output.exists())
            (batch / "source_approval.json").unlink()
            with self.assertRaises(FileNotFoundError):
                main(
                    [
                        "--source-root",
                        str(directory),
                        "--project-directory",
                        str(output),
                    ]
                )
            self.assertFalse(output.exists())

    def test_single_poetry_range_keeps_line_without_wrapping_other_calls(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.pesuqei import service_document

        chapter = "urn:x-opensiddur:text:bible:psalms/1"
        recipe = {"units": [{"stem": "poem", "urn": chapter,
                            "poetry": {"he": True, "en": True},
                            "languages": {"he": [], "en": []}}],
                  "order": [{"key": "poem", "ranges": [
                      {"target": chapter + "/1", "witnesses": ["he", "en"], "poetry_wrapper": ["he"]},
                      {"target": chapter + "/2", "witnesses": ["he", "en"]}]}]}
        ns = {"tei": TEI, "j": "http://jewishliturgy.org/ns/jlptei/2"}
        he = service_document(recipe, "he")
        self.assertEqual([chapter + "/1@" + PROJECTS["he"]], he.xpath('//tei:div/tei:lg/tei:l/j:transclude/@target', namespaces=ns))
        self.assertEqual([chapter + "/2@" + PROJECTS["he"]], he.xpath('//tei:div/j:transclude/@target', namespaces=ns))
        self.assertFalse(he.xpath('//tei:p', namespaces=ns))
        en = service_document(recipe, "en")
        self.assertEqual(2, len(en.xpath('//tei:div/j:transclude', namespaces=ns)))
        self.assertFalse(en.xpath('//tei:lg|//tei:p', namespaces=ns))

    def test_printed_repeat_has_its_own_chapter_and_verse_scope(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.pesuqei import source_witness

        unit = {"stem": "psalm_150_repeat", "urn": ROOT_URN + "/repeat", "map_root": True,
                "title": {"he": "Example"}, "languages": {"he": [{"paragraph": 1,
                    "source": "urn:x-opensiddur:text:bible:psalms/150/6",
                    "fragments": [{"scan": "s52", "text": "מלה"}]}]}}
        root = source_witness(unit, "he")
        chapter = root.xpath('//tei:milestone[@unit="chapter"][@corresp]', namespaces=N)[0]
        verse = root.xpath('//tei:milestone[@unit="verse"][@corresp]', namespaces=N)[0]
        self.assertEqual(ROOT_URN + "/repeat/quote/psalms/150", chapter.get("corresp"))
        self.assertEqual("urn:x-opensiddur:text:bible:psalms/150", chapter.get("source"))
        self.assertEqual(ROOT_URN + "/repeat/quote/psalms/150/6", verse.get("corresp"))
        self.assertTrue(root.xpath('//tei:seg[@source="urn:x-opensiddur:text:bible:psalms/150/6"]', namespaces=N))
