"""Continuation stays inside Musaf; invalid later receipts cannot truncate it."""

import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from lxml import etree

from opensiddur.importer.marmorstein_yom_kippur_day import BOOK, PROJECTS, build
from opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation import (
    BATCH,
    PREVIOUS_STEM,
    PREVIOUS_URN,
    SERVICE_STEM,
    SERVICE_URN,
    append_to_opening,
    check_service_provider,
    preserve_approved_continuation,
)
from opensiddur.importer.marmorstein_yom_kippur_day.shacharit_close import NS, T


class TestMusafContinuation(unittest.TestCase):
    def opening(self):
        root = etree.Element(T + "TEI", nsmap={"tei": T[1:-1], "j": NS["j"]})
        root.set("{http://www.w3.org/XML/1998/namespace}lang", "he")
        header = etree.SubElement(root, T + "teiHeader")
        publication = etree.SubElement(
            etree.SubElement(header, T + "fileDesc"), T + "publicationStmt"
        )
        etree.SubElement(publication, T + "idno", type="urn").text = (
            PREVIOUS_URN + "@" + PROJECTS["he"]
        )
        body = etree.SubElement(etree.SubElement(root, T + "text"), T + "body")
        section = etree.SubElement(body, T + "div", corresp=PREVIOUS_URN)
        etree.SubElement(section, T + "div").text = "Earlier words"
        return root

    def test_append_is_nested_idempotent_and_preserves_input(self):
        original = self.opening()
        before = etree.tostring(original)
        result = append_to_opening(original, "he")
        self.assertEqual(before, etree.tostring(original))
        section = result.find(T + "text/" + T + "body/" + T + "div")
        self.assertEqual("Earlier words", section[0].text)
        self.assertEqual(SERVICE_URN + "@" + PROJECTS["he"], section[-1].get("target"))
        self.assertEqual(1, len(result.xpath("//j:transclude", namespaces=NS)))
        self.assertEqual(
            etree.tostring(result), etree.tostring(append_to_opening(result, "he"))
        )

    def test_wrong_language_root_or_nonfinal_call_is_rejected(self):
        root = self.opening()
        with self.assertRaisesRegex(ValueError, "matching language"):
            append_to_opening(root, "en")
        bad = deepcopy(root)
        bad.find(T + "text/" + T + "body/" + T + "div").set("corresp", SERVICE_URN)
        with self.assertRaisesRegex(ValueError, "opening service"):
            append_to_opening(bad, "he")
        bad = append_to_opening(root, "he")
        section = bad.find(T + "text/" + T + "body/" + T + "div")
        etree.SubElement(section, T + "div").text = "Later words"
        with self.assertRaisesRegex(ValueError, "once at the end"):
            append_to_opening(bad, "he")

    def test_later_receipt_is_preflighted_before_regenerating_earlier_services(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            sources = root / "sources"
            project = root / "project"
            for batch in ["batches/musaf_opening_s324_s379", BATCH]:
                directory = sources / BOOK / batch
                directory.mkdir(parents=True)
                (directory / "encoding_recipe.json").write_text("{}")
            project.mkdir()
            existing = project / "existing.xml"
            existing.write_bytes(b"accepted source")

            def receipt(batch):
                if batch.name == Path(BATCH).name:
                    raise ValueError("Stale later receipt")
                return {}

            with (
                patch(
                    "opensiddur.importer.marmorstein_yom_kippur_day.continuation.approved_recipe",
                    side_effect=receipt,
                ),
                patch.object(build, "_build") as stage,
                self.assertRaisesRegex(ValueError, "Stale later receipt"),
            ):
                build.main(
                    ["--source-root", str(sources), "--project-directory", str(project)]
                )
            stage.assert_not_called()
            self.assertEqual(b"accepted source", existing.read_bytes())

    def test_standalone_opening_rebuild_keeps_only_a_reviewed_existing_continuation(
        self,
    ):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "project"
            directory = project / PROJECTS["he"]
            directory.mkdir(parents=True)
            prior = self.opening()
            etree.ElementTree(append_to_opening(prior, "he")).write(
                str(directory / (PREVIOUS_STEM + ".xml"))
            )
            provider = self.opening()
            provider.find(T + "text/" + T + "body/" + T + "div").set(
                "corresp", SERVICE_URN
            )
            provider.find(
                T + "teiHeader/" + T + "fileDesc/" + T + "publicationStmt/" + T + "idno"
            ).text = SERVICE_URN + "@" + PROJECTS["he"]
            destination = directory / (SERVICE_STEM + ".xml")
            etree.ElementTree(provider).write(str(destination))
            before = etree.tostring(prior)
            with patch(
                "opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation.approved_recipe",
                return_value={},
            ) as receipt:
                preserved = preserve_approved_continuation(
                    prior, "he", Path(temporary) / "sources", project
                )
            self.assertEqual(before, etree.tostring(prior))
            self.assertEqual(
                [SERVICE_URN + "@" + PROJECTS["he"]],
                preserved.xpath("//j:transclude/@target", namespaces=NS),
            )
            receipt.assert_called_once()
            destination.unlink()
            with (
                patch(
                    "opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation.approved_recipe",
                    return_value={},
                ),
                self.assertRaisesRegex(ValueError, "provider is missing"),
            ):
                preserve_approved_continuation(
                    prior, "he", Path(temporary) / "sources", project
                )

    def test_orphan_continuation_recipe_never_runs_unstaged(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / BOOK / BATCH
            source.mkdir(parents=True)
            (source / "encoding_recipe.json").write_text("{}")
            with (
                patch.object(build, "_build") as stage,
                self.assertRaisesRegex(ValueError, "approved opening recipe"),
            ):
                build.main(
                    [
                        "--source-root",
                        temporary,
                        "--project-directory",
                        str(Path(temporary) / "project"),
                    ]
                )
            stage.assert_not_called()

    def test_provider_identity_is_bound_to_language_and_service(self):
        valid = self.opening()
        check_service_provider(valid, "he", PREVIOUS_URN)
        for kind in ["publication", "project", "language", "scope"]:
            with self.subTest(kind=kind):
                root = deepcopy(valid)
                idno = root.find(
                    T
                    + "teiHeader/"
                    + T
                    + "fileDesc/"
                    + T
                    + "publicationStmt/"
                    + T
                    + "idno"
                )
                if kind == "publication":
                    idno.text = SERVICE_URN + "@" + PROJECTS["he"]
                elif kind == "project":
                    idno.text = PREVIOUS_URN + "@" + PROJECTS["en"]
                elif kind == "language":
                    root.set("{http://www.w3.org/XML/1998/namespace}lang", "en")
                else:
                    root.find(T + "text/" + T + "body/" + T + "div").set(
                        "corresp", SERVICE_URN
                    )
                with self.assertRaisesRegex(ValueError, "wrong identity or language"):
                    check_service_provider(root, "he", PREVIOUS_URN)

    def test_owned_apparatus_transclusions_allow_rebuild_but_body_calls_do_not(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation import (
            validate_output_ownership,
        )

        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / PROJECTS["he"] / "literal_source.xml"
            path.parent.mkdir()
            proposed = self.opening()
            existing = deepcopy(proposed)
            notes = etree.Element(T + "standOff", type="notes")
            note = etree.SubElement(notes, T + "note")
            etree.SubElement(
                note,
                "{" + NS["j"] + "}transclude",
                target="urn:x-opensiddur:text:prayer:synthetic_variant",
            )
            existing.find(T + "teiHeader").addnext(notes)
            path.write_bytes(etree.tostring(existing))
            validate_output_ownership([(path, proposed)])
            existing.find(T + "text/" + T + "body/" + T + "div").append(
                deepcopy(note[0])
            )
            path.write_bytes(etree.tostring(existing))
            with self.assertRaisesRegex(ValueError, "structural service"):
                validate_output_ownership([(path, proposed)])
            existing.find(T + "text/" + T + "body/" + T + "div")[-1].getparent().remove(
                existing.find(T + "text/" + T + "body/" + T + "div")[-1]
            )
            existing.find(
                ".//" + T + "idno"
            ).text = "urn:x-opensiddur:text:prayer:someone_else"
            path.write_bytes(etree.tostring(existing))
            with self.assertRaisesRegex(ValueError, "another source"):
                validate_output_ownership([(path, proposed)])

    def test_first_build_does_not_invent_a_continuation_link(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            directory = project / PROJECTS["he"]
            directory.mkdir()
            original = self.opening()
            etree.ElementTree(original).write(str(directory / (PREVIOUS_STEM + ".xml")))
            with patch(
                "opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation.approved_recipe"
            ) as receipt:
                result = preserve_approved_continuation(
                    original, "he", project / "sources", project
                )
            receipt.assert_not_called()
            self.assertIs(original, result)
            self.assertEqual([], result.xpath("//j:transclude", namespaces=NS))


class TestReviewedAnnotations(unittest.TestCase):
    def fixture(self):
        root = etree.fromstring(
            (
                '<tei:TEI xmlns:tei="http://www.tei-c.org/ns/1.0" '
                'xmlns:j="http://jewishliturgy.org/ns/jlptei/2">'
                "<tei:text><tei:body><tei:div><tei:p>"
                '<tei:seg type="quotation" source="urn:x-opensiddur:text:bible:psalms/69/7">'
                "<j:divineName>יי</j:divineName> אֲדֹנָי אֱלֹהִים"
                "</tei:seg> אֲדֹנָי</tei:p></tei:div></tei:body></tei:text></tei:TEI>"
            ).encode()
        )
        unit = {
            "languages": {"he": []},
            "additional_divine_names": {
                "he": [
                    {
                        "printed": "אֲדֹנָי",
                        "source_reference": "urn:x-opensiddur:text:bible:psalms/69/7",
                    }
                ]
            },
        }
        return root, unit

    def test_explicit_name_is_scoped_and_preserves_neighboring_tail(self):
        from opensiddur.importer.marmorstein_yom_kippur_day import (
            musaf_continuation as module,
        )

        root, unit = self.fixture()
        before = "".join(root.itertext())
        with patch.object(module, "render_source_witness", return_value=root):
            result = module.source_witness(unit, "he")
        self.assertEqual(before, "".join(result.itertext()))
        self.assertEqual(
            ["יי", "אֲדֹנָי"], result.xpath("//j:divineName/text()", namespaces=NS)
        )
        self.assertEqual(
            1,
            len(
                result.xpath(
                    "//tei:p/tei:seg/j:divineName[text()='אֲדֹנָי']", namespaces=NS
                )
            ),
        )

    def test_ambiguous_absent_or_empty_explicit_name_is_rejected(self):
        from opensiddur.importer.marmorstein_yom_kippur_day import (
            musaf_continuation as module,
        )

        for mode in ["ambiguous", "absent", "empty"]:
            with self.subTest(mode=mode):
                root, unit = self.fixture()
                quote = root.xpath("//tei:seg", namespaces=NS)[0]
                if mode == "ambiguous":
                    quote[-1].tail += " אֲדֹנָי"
                elif mode == "absent":
                    quote[-1].tail = " another word"
                else:
                    unit["additional_divine_names"]["he"][0]["printed"] = ""
                with (
                    patch.object(module, "render_source_witness", return_value=root),
                    self.assertRaises(ValueError),
                ):
                    module.source_witness(unit, "he")

    def test_unmarked_translation_counterpart_keeps_its_selector(self):
        from opensiddur.importer.marmorstein_yom_kippur_day import (
            musaf_continuation as module,
        )

        root, unit = self.fixture()
        flags = [
            "urn:x-opensiddur:condition:synthetic/a",
            "urn:x-opensiddur:condition:synthetic/b",
        ]
        for flag in flags:
            marker = etree.SubElement(
                root.find(T + "text/" + T + "body/" + T + "div"),
                "{" + NS["j"] + "}conditional",
                type="marked",
            )
            fs = etree.SubElement(marker, T + "fs", type="opensiddur:variant")
            etree.SubElement(fs, T + "f", name=flag)
        unit["unmarked_optional_conditions"] = {"he": [flags[0]]}
        before = "".join(root.itertext())
        with patch.object(module, "render_source_witness", return_value=root):
            result = module.source_witness(unit, "he")
        markers = result.xpath("//j:conditional", namespaces=NS)
        self.assertIsNone(markers[0].get("type"))
        self.assertEqual("marked", markers[1].get("type"))
        self.assertEqual(
            flags, result.xpath("//j:conditional/tei:fs/tei:f/@name", namespaces=NS)
        )
        self.assertEqual(before, "".join(result.itertext()))

    def test_editorial_title_credit_is_explicit(self):
        from opensiddur.importer.marmorstein_yom_kippur_day import (
            musaf_continuation as module,
        )

        root = etree.fromstring(
            b'<tei:TEI xmlns:tei="http://www.tei-c.org/ns/1.0"><tei:teiHeader><tei:fileDesc><tei:titleStmt><tei:title>Editorial title</tei:title></tei:titleStmt></tei:fileDesc></tei:teiHeader></tei:TEI>'
        )
        resp = "urn:x-opensiddur:contributor:opensiddur.org/codex"
        with patch.object(module, "render_service", return_value=root):
            result = module.service_document({"title_resp": resp, "order": []}, "en")
        self.assertEqual(resp, result.find(".//" + T + "title").get("resp"))

    def test_printed_heading_owns_the_source_page_boundary(self):
        from opensiddur.importer.marmorstein_yom_kippur_day import (
            musaf_continuation as module,
        )

        root = etree.fromstring(
            b'<tei:TEI xmlns:tei="http://www.tei-c.org/ns/1.0"><tei:text><tei:body><tei:div><tei:div corresp="urn:x-opensiddur:text:siddur:test_heading"><tei:head>Printed heading</tei:head><tei:div><tei:p>Words</tei:p></tei:div></tei:div></tei:div></tei:body></tei:text></tei:TEI>'
        )
        item = {
            "group": "urn:x-opensiddur:text:siddur:test_heading",
            "heading": {"he": "Printed heading"},
            "source_heading_evidence": {
                "he": {"scan": "s10", "printed_page": "3"},
            },
        }
        with patch.object(module, "render_service", return_value=root):
            result = module.service_document({"order": [item]}, "he")
        head = result.find(".//" + T + "head")
        self.assertEqual(
            "https://archive.org/download/mahzor-lyom-kipur-jenny-marmorstein-1965/page/n9.jpg",
            head.get("facs"),
        )
        self.assertEqual(T + "pb", head.getprevious().tag)
        self.assertEqual("3", head.getprevious().get("n"))


class TestIndependentDocumentaryRows(unittest.TestCase):
    def fixture(self):
        context = "urn:x-opensiddur:text:siddur:synthetic"
        root = etree.fromstring(
            b'<tei:TEI xmlns:tei="http://www.tei-c.org/ns/1.0" xmlns:j="http://jewishliturgy.org/ns/jlptei/2" xml:lang="en"><tei:teiHeader><tei:fileDesc><tei:publicationStmt><tei:idno type="urn">original</tei:idno></tei:publicationStmt></tei:fileDesc></tei:teiHeader><tei:standOff type="notes"><tei:note target="#note_a"><tei:p>Source note</tei:p></tei:note></tei:standOff><tei:text><tei:body><tei:div corresp="urn:x-opensiddur:text:siddur:synthetic"><tei:p><tei:milestone unit="prayer-part" corresp="urn:x-opensiddur:text:siddur:synthetic/call"/><tei:pb facs="https://example.test/page/n9.jpg"/><tei:seg source="urn:x-opensiddur:text:poem:synthetic">Call <tei:seg type="quotation" source="urn:x-opensiddur:text:bible:psalms/1/1"><tei:milestone unit="chapter" corresp="urn:x-opensiddur:text:siddur:synthetic/chapter"/><tei:milestone unit="verse" corresp="urn:x-opensiddur:text:siddur:synthetic/verse"/>quoted <j:divineName>Name</j:divineName><tei:milestone unit="verse"/><tei:milestone unit="chapter"/></tei:seg><tei:anchor xml:id="note_a"/> follows. </tei:seg><tei:milestone unit="prayer-part" corresp="urn:x-opensiddur:text:siddur:synthetic/response"/><tei:pb facs="https://example.test/page/n10.jpg"/><tei:seg source="urn:x-opensiddur:text:poem:synthetic">Response.</tei:seg><tei:milestone unit="prayer-part"/></tei:p></tei:div></tei:body></tei:text></tei:TEI>'
        )
        segments = [
            {"corresp": context + "/call", "paragraph": 1, "documentary_row": 1},
            {"corresp": context + "/response", "paragraph": 1, "documentary_row": 2},
        ]
        recipe = {
            "units": [{"stem": "poem", "urn": context, "languages": {"en": segments}}],
            "order": [],
        }
        for part in segments:
            recipe["order"].append(
                {
                    "key": "poem",
                    "witnesses": ["en"],
                    "ranges": [
                        {
                            "target": part["corresp"],
                            "witnesses": ["en"],
                            "parts": [{"target": part["corresp"], "witnesses": ["en"]}],
                        }
                    ],
                }
            )
        return root, recipe

    def test_prose_source_can_have_independent_documentary_verse_rows(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation import (
            documentary_rows,
            documentary_views,
        )

        root, recipe = self.fixture()
        recipe["units"][0]["documentary_poetry"] = {"en": True}
        original = etree.tostring(root)
        prepared, sources = documentary_views(recipe, {("en", "poem"): root})
        self.assertEqual(original, etree.tostring(root))
        self.assertEqual(1, len(root.xpath("//tei:text//tei:p", namespaces=NS)))
        self.assertFalse(root.xpath("//tei:text//tei:l", namespaces=NS))
        view = sources[("en", "poem")]
        self.assertEqual(2, len(view.xpath("//tei:text//tei:l", namespaces=NS)))
        self.assertEqual(
            "".join(root.find(T + "text").itertext()),
            "".join(view.find(T + "text").itertext()),
        )
        _, rows, _, records = documentary_rows(
            prepared,
            sources,
            Path("unused"),
            service_urn="urn:x-opensiddur:text:siddur:synthetic",
        )
        rendered = rows[("en", "poem_service_rows")]
        self.assertEqual(2, len(records))
        self.assertEqual(
            2, len(rendered.xpath("//tei:text//tei:lg/tei:l", namespaces=NS))
        )
        self.assertEqual(
            ["https://example.test/page/n9.jpg", "https://example.test/page/n10.jpg"],
            rendered.xpath("//tei:pb/@facs", namespaces=NS),
        )
        self.assertEqual(
            1,
            len(
                rendered.xpath(
                    "//tei:seg[@type='quotation']/j:divineName", namespaces=NS
                )
            ),
        )
        self.assertEqual(
            "#documentary_row_note_a",
            rendered.find(T + "standOff/" + T + "note").get("target"),
        )

    def test_documentary_poetry_rejects_foreign_or_nonboolean_flags(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation import (
            documentary_views,
        )

        for flags in [{"he": True}, {"en": "true"}, {"en": 1}]:
            root, recipe = self.fixture()
            recipe["units"][0]["documentary_poetry"] = flags
            with self.assertRaisesRegex(ValueError, "boolean source-witness"):
                documentary_views(recipe, {("en", "poem"): root})

    def test_views_preserve_pure_paragraphs_quotes_and_note_targets(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation import (
            documentary_rows,
            documentary_views,
        )

        root, recipe = self.fixture()
        original = etree.tostring(root)
        prepared, sources = documentary_views(recipe, {("en", "poem"): root})
        self.assertEqual(original, etree.tostring(root))
        self.assertEqual(
            [1, 1], [p["paragraph"] for p in recipe["units"][0]["languages"]["en"]]
        )
        self.assertEqual(
            [1, 2], [p["paragraph"] for p in prepared["units"][0]["languages"]["en"]]
        )
        self.assertEqual(
            2,
            len(
                sources[("en", "poem")].xpath(
                    "//tei:p[tei:milestone[@unit='prayer-part']]", namespaces=NS
                )
            ),
        )
        _, rows, _, records = documentary_rows(
            prepared,
            sources,
            Path("unused"),
            service_urn="urn:x-opensiddur:text:siddur:synthetic",
        )
        view = rows[("en", "poem_service_rows")]
        self.assertEqual(2, len(records))
        self.assertEqual(
            1,
            len(view.xpath("//tei:seg[@type='quotation']/j:divineName", namespaces=NS)),
        )
        self.assertEqual(
            "#documentary_row_note_a",
            view.find(T + "standOff/" + T + "note").get("target"),
        )
        self.assertEqual(1, len(view.xpath("//*[@xml:id='documentary_row_note_a']")))
        self.assertEqual(
            ["https://example.test/page/n9.jpg", "https://example.test/page/n10.jpg"],
            view.xpath("//tei:pb/@facs", namespaces=NS),
        )

    def test_partial_row_metadata_and_outer_source_scopes_are_rejected(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation import (
            documentary_views,
        )

        for mode in ["missing_row", "invalid_row", "outer_scope"]:
            with self.subTest(mode=mode):
                root, recipe = self.fixture()
                part = recipe["units"][0]["languages"]["en"][1]
                if mode == "missing_row":
                    part.pop("documentary_row")
                elif mode == "invalid_row":
                    part["documentary_row"] = 0
                else:
                    marker = etree.Element("{" + NS["j"] + "}declare")
                    root.find(T + "text/" + T + "body/" + T + "div").insert(0, marker)
                with self.assertRaises(ValueError):
                    documentary_views(recipe, {("en", "poem"): root})

    def test_leading_semantic_children_are_not_silently_discarded(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation import (
            documentary_views,
        )

        for tag in ["anchor", "pb", "seg"]:
            with self.subTest(tag=tag):
                root, recipe = self.fixture()
                paragraph = root.find(T + "text/" + T + "body/" + T + "div/" + T + "p")
                child = etree.Element(T + tag)
                if tag == "anchor":
                    child.set(
                        "{http://www.w3.org/XML/1998/namespace}id", "leading_note"
                    )
                    root.find(T + "standOff/" + T + "note").set(
                        "target", "#leading_note"
                    )
                elif tag == "pb":
                    child.set("facs", "https://example.test/page/n8.jpg")
                else:
                    child.text = "Unassigned source words"
                paragraph.insert(0, child)
                original = etree.tostring(root)
                with self.assertRaisesRegex(ValueError, "before the first part"):
                    documentary_views(recipe, {("en", "poem"): root})
                self.assertEqual(original, etree.tostring(root))

    def test_gap_nodes_and_stanza_closers_survive_the_view(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation import (
            documentary_views,
        )

        root, recipe = self.fixture()
        paragraph = root.find(T + "text/" + T + "body/" + T + "div/" + T + "p")
        response = paragraph.xpath(
            "tei:milestone[contains(@corresp, '/response')]", namespaces=NS
        )[0]
        response.addprevious(etree.Element(T + "milestone", unit="prayer-part"))
        gap = etree.Element(T + "pb", facs="https://example.test/page/n9b.jpg")
        gap.tail = "Continued source text. "
        response.addprevious(gap)
        paragraph.append(etree.Element(T + "milestone", unit="stanza"))
        opener = etree.Element(
            T + "milestone",
            unit="stanza",
            corresp="urn:x-opensiddur:text:poem:synthetic/stanza",
        )
        paragraph.insert(0, opener)
        before = "".join(root.itertext())
        _, views = documentary_views(recipe, {("en", "poem"): root})
        view = views[("en", "poem")]
        self.assertEqual(before, "".join(view.itertext()))
        self.assertEqual(
            1,
            len(
                view.xpath(
                    "//tei:pb[@facs='https://example.test/page/n9b.jpg']", namespaces=NS
                )
            ),
        )
        self.assertEqual(
            2, len(view.xpath("//tei:milestone[@unit='stanza']", namespaces=NS))
        )

    def test_structural_rows_omit_stanza_scopes_but_pure_work_retains_them(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation import (
            documentary_rows,
            documentary_views,
        )

        root, recipe = self.fixture()
        paragraph = root.find(T + "text/" + T + "body/" + T + "div/" + T + "p")
        paragraph.insert(
            0,
            etree.Element(
                T + "milestone",
                unit="stanza",
                corresp="urn:x-opensiddur:text:poem:synthetic/stanza",
            ),
        )
        paragraph.append(etree.Element(T + "milestone", unit="stanza"))
        prepared, sources = documentary_views(recipe, {("en", "poem"): root})
        _, derived, _, _ = documentary_rows(
            prepared,
            sources,
            Path("unused"),
            service_urn="urn:x-opensiddur:text:siddur:synthetic",
        )
        self.assertEqual(
            2, len(root.xpath("//tei:milestone[@unit='stanza']", namespaces=NS))
        )
        self.assertEqual(
            [],
            derived[("en", "poem_service_rows")].xpath(
                "//tei:milestone[@unit='stanza']", namespaces=NS
            ),
        )
        self.assertEqual(
            "".join(root.find(T + "text").itertext()),
            "".join(derived[("en", "poem_service_rows")].find(T + "text").itertext()),
        )

    def test_merging_incompatible_row_container_attributes_is_rejected(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation import (
            documentary_views,
        )

        root, recipe = self.fixture()
        paragraph = root.find(T + "text/" + T + "body/" + T + "div/" + T + "p")
        response = paragraph.xpath(
            "tei:milestone[contains(@corresp, '/response')]", namespaces=NS
        )[0]
        second = etree.Element(T + "p", type="open-1")
        for child in list(paragraph)[paragraph.index(response) :]:
            second.append(child)
        paragraph.addnext(second)
        recipe["units"][0]["languages"]["en"][1]["documentary_row"] = 1
        with self.assertRaisesRegex(ValueError, "matching structure"):
            documentary_views(recipe, {("en", "poem"): root})

    def test_wrong_language_local_instruction_is_rejected_before_rendering(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation import (
            documentary_views,
        )

        for field in ["instructions", "instructions_after"]:
            with self.subTest(field=field):
                root, recipe = self.fixture()
                part = recipe["order"][0]["ranges"][0]["parts"][0]
                part[field] = [
                    {
                        "text": "Printed Hebrew rubric",
                        "language": "he",
                        "witnesses": ["he"],
                    }
                ]
                original = etree.tostring(root)
                with self.assertRaisesRegex(ValueError, "no matching part witness"):
                    documentary_views(recipe, {("en", "poem"): root})
                self.assertEqual(original, etree.tostring(root))

    def test_a_nonresponsive_unit_is_not_repacked(self):
        from opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation import (
            documentary_views,
        )

        root, recipe = self.fixture()
        for part in recipe["units"][0]["languages"]["en"]:
            part.pop("documentary_row")
        _, sources = documentary_views(recipe, {("en", "poem"): root})
        self.assertIs(root, sources[("en", "poem")])


class TestContinuationEntryPoint(unittest.TestCase):
    def test_synthetic_approved_batch_writes_rows_and_preserves_earlier_files(self):
        import hashlib
        import json

        from opensiddur.importer.marmorstein_yom_kippur_day import (
            musaf_continuation as module,
        )
        from opensiddur.tests.importer.test_marmorstein_yom_kippur_day_musaf_opening import (
            MusafFixtures,
        )

        with tempfile.TemporaryDirectory() as temporary:
            source, old_batch, projects = MusafFixtures().fixture(Path(temporary))
            batch = source / BOOK / BATCH
            old_batch.rename(batch)
            recipe = json.loads((batch / "resolved.json").read_text())
            for parts in recipe["units"][0]["languages"].values():
                parts[0]["documentary_row"] = 1
            raw = json.dumps(recipe, ensure_ascii=False).encode()
            digest = hashlib.sha256(raw).hexdigest()
            (batch / "resolved.json").write_bytes(raw)
            (batch / "encoding_recipe.json").write_text(
                json.dumps(dict(recipe, resolved_sha256=digest))
            )
            (batch / "source_approval.json").write_text(
                json.dumps(
                    {
                        "status": "approved_source_only",
                        "working_readings_sha256": digest,
                    }
                )
            )
            before = {}
            for lang, project in PROJECTS.items():
                directory = projects / project
                opening = TestMusafContinuation().opening()
                opening.set("{http://www.w3.org/XML/1998/namespace}lang", lang)
                opening.find(".//" + T + "idno").text = PREVIOUS_URN + "@" + project
                path = directory / (PREVIOUS_STEM + ".xml")
                path.write_bytes(etree.tostring(opening))
                before[lang] = (directory / "index.xml").read_bytes()
            args = ["--source-root", str(source), "--project-directory", str(projects)]
            # Separate schema tests validate renderer output; this test exercises
            # the approval, isolation, ownership and complete staged write path.
            with patch.object(module, "validate", return_value=(True, [])):
                self.assertEqual(0, module.main(args))
                first = MusafFixtures().snapshot(projects)
                self.assertEqual(0, module.main(args))
                self.assertEqual(first, MusafFixtures().snapshot(projects))
            for lang, project in PROJECTS.items():
                directory = projects / project
                self.assertEqual(before[lang], (directory / "index.xml").read_bytes())
                self.assertEqual(b"keep", (directory / "unrelated.txt").read_bytes())
                service = etree.parse(str(directory / (SERVICE_STEM + ".xml")))
                self.assertEqual(1, len(service.xpath("//j:transclude", namespaces=NS)))
                row = directory / "musaf_example_service_rows.xml"
                self.assertTrue(row.exists())
                opening = etree.parse(str(directory / (PREVIOUS_STEM + ".xml")))
                self.assertEqual(
                    [SERVICE_URN + "@" + project],
                    opening.xpath("//j:transclude/@target", namespaces=NS),
                )
