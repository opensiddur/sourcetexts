"""Regional compositions must not gate their independently reusable source words."""

import json
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest import mock

from lxml import etree

from opensiddur.exporter.cache import XMLCache
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.linear import ConditionalSettingEntry, LinearData, Undefined
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.settings import load_default_settings
from opensiddur.exporter.urn import UrnResolver
from opensiddur.importer.marmorstein_yom_kippur_day import PROJECTS, ROOT_URN
from opensiddur.importer.marmorstein_yom_kippur_day.continuation import (
    service_document,
    validate_amended_batch_isolation,
    validate_batch_isolation,
)
from opensiddur.importer.marmorstein_yom_kippur_day.repetition import source_witness
from opensiddur.importer.marmorstein_yom_kippur_day.selichot_opening import (
    SERVICE_STEM,
    SERVICE_URN,
    align_documentary_condition_captions,
    append_canonical_wrappers,
    append_verse_projections,
    attach_documentary_captions,
    attach_editorial_source_notes,
    attach_performance_labels,
    attribute_source_suffixes,
    bind_source_phrases,
    join_documentary_quotations,
    lift_service_roles,
    mark_source_acrostics,
    relocate_documentary_notes,
    separate_documentary_reprises,
    wrap_documentary_cycles,
)

T = "{http://www.tei-c.org/ns/1.0}"
J = "{http://jewishliturgy.org/ns/jlptei/2}"


class TestCanonicalCompositions(unittest.TestCase):
    def test_regional_selection_does_not_suppress_a_direct_insert(self):
        root = ROOT_URN + "/synthetic_composition"
        compound = "urn:x-opensiddur:text:prayer:synthetic_compound"
        insert = "urn:x-opensiddur:text:prayer:synthetic_insert"
        words = ("פתיחה", "צפון", "דרום", "סיום")
        unit = {
            "stem": "example_source",
            "urn": root,
            "title": {"he": "Example"},
            "languages": {
                "he": [
                    {
                        "paragraph": i,
                        "corresp": root + "/" + str(i),
                        "reference_unit": "prayer-part",
                        "fragments": [
                            {"scan": "s1", "printed_page": "1", "text": word}
                        ],
                    }
                    for i, word in enumerate(words, 1)
                ]
            },
            "reference_groups": {"he": [{"corresp": insert, "members": [root + "/3"]}]},
        }
        order = []
        for i in range(1, 5):
            item = {
                "key": unit["stem"],
                "witnesses": ["he"],
                "prose_range": True,
                "ranges": [
                    {
                        "target": root + "/" + str(i),
                        "witnesses": ["he"],
                        "parts": [
                            {
                                "target": root + "/" + str(i),
                                "witnesses": ["he"],
                                "role": "urn:x-opensiddur:instruction:role/reader",
                            }
                        ],
                    }
                ],
            }
            if i in (2, 3):
                item["conditions"] = [
                    {
                        "type": "opensiddur:rite",
                        "features": {"frankfurt_am_main": i == 3},
                    }
                ]
            item["instructions"] = [
                {
                    "text": "Place only",
                    "witnesses": ["he"],
                    "language": "en",
                    "type": "instruction",
                }
            ]
            item["instructions_after"] = deepcopy(item["instructions"])
            item["instructions_after"][0]["text"] = "Place only after"
            order.append(item)
        order[2]["condition_labels"] = [
            {
                "text": "Regional variant",
                "witnesses": ["he"],
                "language": "en",
                "type": "instruction",
            }
        ]
        recipe = {
            "units": [unit],
            "order": order,
            "canonical_wrappers": [
                {
                    "stem": "example_composition",
                    "urn": compound,
                    "source_key": unit["stem"],
                    "title": unit["title"],
                }
            ],
        }
        original = deepcopy(recipe)
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            source = directory / PROJECTS["he"] / "example_source.xml"
            documents = append_canonical_wrappers(
                [(source, source_witness(unit, "he"))], recipe, directory
            )
            wrapper = documents[-1][1]
            self.assertNotIn("Place only", "".join(wrapper.itertext()))
            self.assertIn("Regional variant", "".join(wrapper.itertext()))
            self.assertFalse(wrapper.xpath("//*[@ana]"))
            self.assertEqual(recipe, original)
            with ReferenceDatabase(directory / "refs.sqlite") as database:
                for path, tree in documents:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(etree.tostring(tree, encoding="UTF-8"))
                    database.index_file(path, PROJECTS["he"], path.name)
                resolver = UrnResolver(database)
                for regional in (False, True):
                    for identity in (compound, insert):
                        with self.subTest(regional=regional, identity=identity):
                            [mapping] = resolver.resolve(
                                identity + "@" + PROJECTS["he"]
                            )
                            state = LinearData(
                                xml_cache=XMLCache(directory),
                                project_priority=[PROJECTS["he"]],
                                annotation_projects=[],
                            )
                            state.conditional_settings.append(
                                ConditionalSettingEntry(
                                    declare_id="test",
                                    fs_type="opensiddur:rite",
                                    feature_name="frankfurt_am_main",
                                    value=regional,
                                    source="init",
                                )
                            )
                            result = ExternalCompilerProcessor(
                                PROJECTS["he"],
                                mapping.file_name,
                                mapping.element_path,
                                mapping.end_element_path or mapping.element_path,
                                include_tail_after_end=mapping.end_includes_tail,
                                linear_data=state,
                                reference_database=database,
                            ).process()
                            text = " ".join("".join(node.itertext()) for node in result)
                            if identity == insert:
                                self.assertIn("דרום", text)
                                self.assertNotIn("צפון", text)
                            else:
                                self.assertIn("פתיחה", text)
                                self.assertIn("סיום", text)
                                self.assertIn("דרום" if regional else "צפון", text)
                                self.assertNotIn("צפון" if regional else "דרום", text)
                            self.assertEqual(len(state.conditional_settings), 1)

    def test_later_batches_cannot_overwrite_prior_composition_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            previous, current = root / "prior", root / "current"
            previous.mkdir()
            current.mkdir()
            (previous / "encoding_recipe.json").write_text(
                json.dumps(
                    {
                        "units": [],
                        "canonical_wrappers": [{"stem": "example_composition"}],
                    }
                ),
                encoding="utf-8",
            )
            for kind in ("units", "canonical_wrappers"):
                recipe = {
                    "units": [],
                    "canonical_wrappers": [],
                    kind: [{"stem": "example_composition"}],
                }
                with (
                    self.subTest(kind=kind),
                    self.assertRaisesRegex(ValueError, "another batch"),
                ):
                    validate_batch_isolation(recipe, current, root / "project", {})


class TestDocumentaryCaptions(unittest.TestCase):
    def test_caption_anchor_keeps_its_place_outside_prayer_words(self):
        root = etree.fromstring(
            '<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body><div>'
            '<note type="explanation" xml:lang="he" facs="https://example.org/n1">Caption</note>'
            '<note type="description">Reader</note><p>Prayer</p>'
            "</div></body></text></TEI>"
        )
        directory = Path("/synthetic")
        path = directory / "edition-he/service.xml"
        spec = {
            "file": "edition-he/service.xml",
            "id": "source_caption_1",
            "language": "he",
            "facs": "https://example.org/n1",
            "text": "Caption",
        }
        documents = [(path, root)]
        relocate_documentary_notes(documents, {"source_annotations": [spec]}, directory)
        notes = root.find(T + "standOff")
        self.assertEqual(notes[0].get("target"), "#source_caption_1")
        self.assertEqual(notes[0].get("type"), "commentary")
        div = root.find(T + "text/" + T + "body/" + T + "div")
        self.assertEqual(div[0].tag, T + "anchor")
        self.assertEqual("".join(div.itertext()), "ReaderPrayer")
        self.assertEqual("".join(notes.itertext()), "Caption")
        with self.assertRaisesRegex(ValueError, "one exact"):
            relocate_documentary_notes(
                documents, {"source_annotations": [spec]}, directory
            )


class TestDocumentaryCycle(unittest.TestCase):
    def test_cycle_wraps_only_contiguous_displayed_parts(self):
        directory = Path("/synthetic")
        section_id = SERVICE_URN + "/section"
        cycle_id = SERVICE_URN + "/reprises/example"
        order = []
        for key in ["one", "two"]:
            order.append(
                {
                    "key": key,
                    "ranges": [
                        {
                            "parts": [
                                {
                                    "target": "urn:x-opensiddur:text:prayer:" + key,
                                    "witnesses": ["he", "en"],
                                }
                            ]
                        }
                    ],
                }
            )
        recipe = {
            "order": order,
            "documentary_cycles": [
                {"corresp": cycle_id, "section": section_id, "keys": ["one", "two"]}
            ],
        }
        documents = []
        for project in PROJECTS.values():
            root = etree.Element(T + "TEI")
            section = etree.SubElement(
                etree.SubElement(root, T + "text"), T + "div", corresp=section_id
            )
            for key in ["before", "one", "two", "after"]:
                caller = etree.SubElement(section, T + "div")
                etree.SubElement(
                    caller,
                    J + "transclude",
                    target="urn:x-opensiddur:text:prayer:" + key + "@" + project,
                )
            documents.append((directory / project / (SERVICE_STEM + ".xml"), root))
        wrap_documentary_cycles(documents, recipe, directory)
        for _, root in documents:
            [cycle] = root.xpath("//*[@corresp=$identity]", identity=cycle_id)
            self.assertEqual(len(cycle), 2)
            self.assertEqual(len(cycle.getparent()), 3)
            self.assertEqual(
                [
                    n.get("target").split("@", 1)[0].rsplit(":", 1)[-1]
                    for n in cycle.iter(J + "transclude")
                ],
                ["one", "two"],
            )
        with self.assertRaises(ValueError):
            wrap_documentary_cycles(documents, recipe, directory)


class TestContinuousQuotation(unittest.TestCase):
    def test_verse_scope_and_source_pages_survive_the_join(self):
        root = etree.fromstring(
            '<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body><p>'
            '<seg type="prayer" source="urn:prayer">Intro '
            '<seg type="quotation" source="urn:verse">'
            '<milestone unit="chapter" corresp="urn:chapter"/>'
            '<milestone unit="verse" corresp="urn:verse:first"/>first'
            '<milestone unit="verse"/><milestone unit="chapter"/></seg></seg> '
            '<pb facs="https://example.org/n2"/>'
            '<seg type="prayer" source="urn:prayer">'
            '<seg type="quotation" source="urn:verse">'
            '<milestone unit="chapter" corresp="urn:chapter:second"/>'
            '<pb facs="https://example.org/n2"/>'
            '<milestone unit="verse" corresp="urn:verse:second"/>second'
            '<milestone unit="verse"/><milestone unit="chapter"/></seg></seg>'
            "</p></body></text></TEI>"
        )
        directory = Path("/synthetic")
        documents = [(directory / "edition-he/source.xml", root)]
        recipe = {
            "continuous_quotations": [
                {"file": "edition-he/source.xml", "source": "urn:verse"}
            ]
        }
        join_documentary_quotations(documents, recipe, directory)
        [quote] = root.xpath("//*[local-name()='seg' and @type='quotation']")
        self.assertEqual(" ".join("".join(quote.itertext()).split()), "first second")
        self.assertEqual(len(quote.findall(T + "pb")), 2)
        self.assertEqual(
            [m.get("unit") for m in quote.findall(T + "milestone")],
            ["chapter", "verse", "verse", "chapter"],
        )
        self.assertFalse(root.xpath("//*[@corresp='urn:verse:second']"))
        with self.assertRaisesRegex(ValueError, "two exact"):
            join_documentary_quotations(documents, recipe, directory)


class TestBoundedSourcePhrase(unittest.TestCase):
    def test_existing_phrase_stops_before_following_words(self):
        root = etree.fromstring(
            '<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body><p><pb facs="https://example.org/phrase"/>Intro. Following.</p></body></text></TEI>'
        )
        directory = Path("/synthetic")
        documents = [(directory / "edition-he/source.xml", root)]
        recipe = {
            "source_phrase_spans": [
                {
                    "file": "edition-he/source.xml",
                    "text": "Intro.",
                    "corresp": "urn:existing:phrase",
                }
            ]
        }
        bind_source_phrases(documents, recipe, directory)
        p = root.find(T + "text/" + T + "body/" + T + "p")
        self.assertEqual("".join(p.itertext()), "Intro. Following.")
        self.assertEqual(p[1].get("corresp"), "urn:existing:phrase")
        self.assertEqual(p[1].tag, T + "seg")
        self.assertEqual(p[1][0].tail, "Intro.")
        self.assertEqual(p[1][0].get("facs"), "https://example.org/phrase")
        self.assertEqual(p[1].tail, " Following.")
        self.assertEqual(len(p), 2)
        with self.assertRaisesRegex(ValueError, "already"):
            bind_source_phrases(documents, recipe, directory)


class TestEditorialMarkSpacing(unittest.TestCase):
    def test_anchor_does_not_leave_a_gap_before_split_punctuation(self):
        root = etree.fromstring(
            '<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body><p><seg>Word</seg> <seg>. Next</seg></p></body></text></TEI>'
        )
        directory = Path("/synthetic")
        recipe = {
            "editorial_notes": [
                {
                    "file": "edition-he/source.xml",
                    "id": "mark",
                    "before": "Word",
                    "text": "Source mark.",
                    "resp": "urn:contributor",
                }
            ]
        }
        attach_editorial_source_notes(
            [(directory / "edition-he/source.xml", root)], recipe, directory
        )
        self.assertEqual("".join(root.find(T + "text").itertext()), "Word. Next")
        self.assertEqual(root.find(T + "standOff")[0].get("resp"), "urn:contributor")


class TestUntranslatedRoleAlignment(unittest.TestCase):
    def test_untranslated_invocation_does_not_displace_paired_role_rows(self):
        prefix = ROOT_URN + "/synthetic_preface"
        poem = ROOT_URN + "/synthetic_poem"

        def source(stem, urn, content):
            return {
                "stem": stem,
                "urn": urn,
                "title": {lang: stem for lang in content},
                "languages": {
                    lang: [
                        {
                            "paragraph": i,
                            "corresp": urn + "/" + str(i),
                            "reference_unit": "prayer-part",
                            "fragments": [
                                {"scan": "s1", "printed_page": "1", "text": word}
                            ],
                        }
                        for i, word in enumerate(words, 1)
                    ]
                    for lang, words in content.items()
                },
            }

        units = [
            source("preface", prefix, {"he": ["אבות"]}),
            source("poem", poem, {"he": ["ראשון", "שני"], "en": ["first", "second"]}),
        ]
        order = []
        for unit, witnesses in [(units[0], ["he"]), (units[1], ["he", "en"])]:
            ranges = []
            for i in range(1, len(unit["languages"]["he"]) + 1):
                target = unit["urn"] + "/" + str(i)
                part = {"target": target, "witnesses": witnesses}
                if unit["stem"] == "poem":
                    part["role"] = "urn:x-opensiddur:instruction:role/reader"
                ranges.append(
                    {
                        "target": target,
                        "witnesses": witnesses,
                        "alignment_corresp": ROOT_URN
                        + "/synthetic_alignment/"
                        + unit["stem"]
                        + "/"
                        + str(i),
                        "parts": [part],
                    }
                )
            order.append(
                {
                    "key": unit["stem"],
                    "witnesses": witnesses,
                    "ranges": ranges,
                    "align_parts": True,
                    "prose_range": True,
                }
            )
        recipe = {
            "title": {"he": "Synthetic", "en": "Synthetic"},
            "units": units,
            "order": order,
        }
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            documents = []
            for unit in units:
                for lang in unit["languages"]:
                    documents.append(
                        (
                            directory / PROJECTS[lang] / (unit["stem"] + ".xml"),
                            source_witness(unit, lang),
                        )
                    )
            for lang in PROJECTS:
                documents.append(
                    (
                        directory / PROJECTS[lang] / (SERVICE_STEM + ".xml"),
                        service_document(recipe, lang, service_urn=SERVICE_URN),
                    )
                )
            lift_service_roles(documents, directory)
            with ReferenceDatabase(directory / "references.sqlite") as database:
                for path, root in documents:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(etree.tostring(root, encoding="UTF-8"))
                    database.index_file(path, path.parent.name, path.name)
                state = LinearData(
                    xml_cache=XMLCache(directory),
                    project_priority=[PROJECTS["he"]],
                    annotation_projects=[],
                    parallel_projects=[PROJECTS["en"]],
                )
                compiled = ExternalCompilerProcessor(
                    PROJECTS["he"],
                    SERVICE_STEM + ".xml",
                    linear_data=state,
                    reference_database=database,
                ).process()
                ns = {"p": "http://jewishliturgy.org/ns/processing"}
                rows = [
                    row
                    for root in compiled
                    for row in root.xpath(".//p:parallel", namespaces=ns)
                ]
                for hebrew, english in [("ראשון", "first"), ("שני", "second")]:
                    self.assertTrue(
                        any(
                            hebrew in "".join(row[0].itertext())
                            and english in "".join(row[1].itertext())
                            for row in rows
                        )
                    )
                self.assertTrue(
                    any(
                        "אבות" in "".join(row[0].itertext())
                        and not "".join(row[1].itertext()).strip()
                        for row in rows
                    )
                )


class TestPerformanceCue(unittest.TestCase):
    def test_midpoint_label_preserves_words_and_closes_before_response(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            path = directory / PROJECTS["he"] / "example.xml"
            root = etree.fromstring(
                f'<TEI xmlns="{T[1:-1]}"><text><body><lg>'
                "<l>Reader opening. Response begins here.</l>"
                "<l>Later stanza.</l></lg></body></text></TEI>"
            )
            recipe = {
                "source_performance_labels": [
                    {
                        "id": "example",
                        "file": str(path.relative_to(directory)),
                        "before": "Response begins here.",
                        "printed": "ק׳",
                        "expansion": "קהל",
                        "language": "he",
                        "role": "urn:x-opensiddur:instruction:role/congregation",
                    }
                ]
            }
            attach_performance_labels([(path, root)], recipe, directory)
            [line] = root.findall(".//" + T + "l")[:1]
            self.assertEqual(line.text, "Reader opening. ")
            condition, note, end = list(line)
            self.assertEqual(condition.tag, J + "conditional")
            self.assertEqual(note.tag, T + "note")
            self.assertEqual(
                note.get("corresp"), recipe["source_performance_labels"][0]["role"]
            )
            self.assertEqual(note.find(T + "choice/" + T + "abbr").text, "ק׳")
            self.assertEqual(end.tag, J + "endConditional")
            self.assertEqual(end.tail.strip(), "Response begins here.")
            self.assertEqual(
                "".join(root.findall(".//" + T + "l")[1].itertext()), "Later stanza."
            )
            self.assertEqual(
                condition.find(T + "fs/" + T + "f").get("name"), "performance-rubrics"
            )
            self.assertEqual(
                end.get("target"),
                "#" + condition.get("{http://www.w3.org/XML/1998/namespace}id"),
            )

    def test_ambiguous_midpoint_fails_instead_of_attaching_twice(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            path = directory / "example.xml"
            root = etree.fromstring(f'<p xmlns="{T[1:-1]}">same same</p>')
            recipe = {
                "source_performance_labels": [
                    {
                        "id": "example",
                        "file": "example.xml",
                        "before": "same",
                    }
                ]
            }
            with self.assertRaisesRegex(ValueError, "places match"):
                attach_performance_labels([(path, root)], recipe, directory)


class TestPhraseInsideReferenceScopes(unittest.TestCase):
    def test_opening_phrase_does_not_truncate_enclosing_or_biblical_ranges(self):
        base = ROOT_URN + "/synthetic_phrase"
        stanza, part = base + "/stanza_1", base + "/1/part_1"
        phrase = "urn:x-opensiddur:text:metsudah:synthetic_intro/1"
        verse = "urn:x-opensiddur:text:bible:leviticus/26/44"
        facs = "https://example.org/page/1"
        root = etree.fromstring(
            f'<TEI xmlns="{T[1:-1]}"><text><body><div corresp="{base}"><p>'
            f'<milestone unit="stanza" corresp="{stanza}"/>'
            f'<milestone unit="prayer-part" corresp="{part}"/>'
            f'<pb ed="1965" n="1" facs="{facs}"/>Intro. '
            f'<seg type="quotation" source="{verse}"><milestone unit="chapter" corresp="{base}/chapter"/>'
            f'<milestone unit="verse" corresp="{verse}"/>Quote.'
            '<milestone unit="verse"/><milestone unit="chapter"/></seg>'
            '<milestone unit="stanza"/><milestone unit="prayer-part"/></p>'
            "<p>Unrelated.</p></div></body></text></TEI>"
        )
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            project = PROJECTS["he"]
            path = directory / project / "source.xml"
            recipe = {
                "source_phrase_spans": [
                    {
                        "file": str(path.relative_to(directory)),
                        "text": "Intro.",
                        "corresp": phrase,
                    }
                ]
            }
            bind_source_phrases([(path, root)], recipe, directory)
            path.parent.mkdir()
            path.write_bytes(etree.tostring(root, encoding="UTF-8"))
            with ReferenceDatabase(directory / "private.sqlite") as database:
                database.index_file(path, project, path.name)
                resolver = UrnResolver(database)
                for identity, expected in [
                    (stanza, "Intro. Quote."),
                    (part, "Intro. Quote."),
                    (phrase, "Intro."),
                    (verse, "Quote."),
                ]:
                    with self.subTest(identity=identity):
                        [mapping] = resolver.resolve(identity + "@" + project)
                        state = LinearData(
                            xml_cache=XMLCache(directory),
                            project_priority=[project],
                            annotation_projects=[],
                        )
                        result = ExternalCompilerProcessor(
                            project,
                            mapping.file_name,
                            mapping.element_path,
                            mapping.end_element_path or mapping.element_path,
                            include_tail_after_end=mapping.end_includes_tail,
                            linear_data=state,
                            reference_database=database,
                        ).process()
                        compiled = etree.Element("output")
                        compiled.extend(result)
                        text = "".join(compiled.itertext())
                        self.assertEqual(" ".join(text.split()), expected)
                        self.assertNotIn("Unrelated", text)
                        if identity in (stanza, part, phrase):
                            self.assertTrue(
                                any(
                                    node.xpath(
                                        "descendant-or-self::tei:pb[@facs=$facs]",
                                        namespaces={"tei": T[1:-1]},
                                        facs=facs,
                                    )
                                    for node in result
                                )
                            )


class TestExactInlineSourceSemantics(unittest.TestCase):
    def test_acrostic_offset_distinguishes_repeated_words_across_divine_name(self):
        text = "עננו יי עננו"
        root = etree.fromstring(
            f'<p xmlns="{T[1:-1]}" xmlns:j="{J[1:-1]}">עננו <j:divineName>יי</j:divineName> עננו</p>'
        )
        directory = Path("/synthetic")
        path = directory / "source.xml"
        spec = {
            "id": "initial",
            "file": "source.xml",
            "text": "ע",
            "offset": text.rindex("עננו"),
            "fragment_text": text,
            "xpath": "/tei:p",
        }
        mark_source_acrostics([(path, root)], {"source_acrostics": [spec]}, directory)
        self.assertEqual("".join(root.itertext()), text)
        self.assertEqual(root[-1].get("type"), "acrostic")
        self.assertEqual(root[-1].text, "ע")
        self.assertEqual(root[-1].tail, "ננו")
        self.assertEqual(root.find(J + "divineName").text, "יי")
        wrong = {**spec, "fragment_text": "different"}
        with self.assertRaisesRegex(ValueError, "changed"):
            mark_source_acrostics(
                [(path, root)], {"source_acrostics": [wrong]}, directory
            )

    def test_borrowed_closing_phrase_keeps_name_and_excludes_previous_words(self):
        text = "Prefix. אל מלך יושב"
        root = etree.fromstring(
            f'<seg xmlns="{T[1:-1]}" xmlns:j="{J[1:-1]}">Prefix. <j:divineName>אל</j:divineName> מלך יושב</seg>'
        )
        directory = Path("/synthetic")
        spec = {
            "file": "source.xml",
            "xpath": "/tei:seg",
            "fragment_text": text,
            "text": "אל מלך יושב",
            "source": "urn:x-opensiddur:text:prayer:el_melekh_yoshev",
        }
        attribute_source_suffixes(
            [(directory / "source.xml", root)],
            {"source_attributions": [spec]},
            directory,
        )
        self.assertEqual("".join(root.itertext()), text)
        self.assertEqual(root.text, "Prefix. ")
        [quote] = list(root)
        self.assertEqual(quote.get("source"), spec["source"])
        self.assertEqual("".join(quote.itertext()), spec["text"])
        self.assertEqual(quote[0].tag, J + "divineName")


class TestCanonicalVerseProjection(unittest.TestCase):
    def test_complete_verse_and_existing_parts_survive_performance_boundaries(self):
        verse = "urn:x-opensiddur:text:bible:exodus/34/6"
        nextverse = "urn:x-opensiddur:text:bible:exodus/34/7"
        context = ROOT_URN + "/synthetic_projection"
        spec = {
            "stem": "projection",
            "source_key": "source",
            "verse": verse,
            "context": context,
            "second_half_starts": {"he": "rest", "en": "rest"},
        }
        sub = {
            "source_key": "source",
            "verse": nextverse,
            "last_part_starts": {"he": "Clean", "en": "Clean"},
        }
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            documents = []
            for lang, project in PROJECTS.items():
                root = etree.fromstring(
                    f'<TEI xmlns="{T[1:-1]}" xmlns:j="{J[1:-1]}" xml:lang="{lang}">'
                    "<teiHeader><fileDesc><publicationStmt><idno>source</idno></publicationStmt></fileDesc></teiHeader>"
                    f'<text><body><div><p><milestone unit="stanza" corresp="{context}/first"/>'
                    f'<seg type="quotation" source="{verse}"><pb ed="1965" n="1" facs="https://example.org/1"/>First. </seg></p>'
                    f'<p><milestone unit="prayer-part" corresp="{context}/second"/>'
                    f'<seg type="quotation" source="{verse}"><pb ed="1965" n="1" facs="https://example.org/1"/>'
                    "<j:divineName>Name</j:divineName> Name mercy rest.</seg>"
                    f'<seg type="quotation" source="{nextverse}">Keep Clean.</seg></p>'
                    "<p>Unrelated.</p></div></body></text></TEI>"
                )
                documents.append((directory / project / "source.xml", root))
            rendered = append_verse_projections(
                documents,
                {
                    "canonical_verse_projections": [spec],
                    "canonical_subverse_printings": [sub],
                },
                directory,
            )
            self.assertEqual(len(rendered), 4)
            with ReferenceDatabase(directory / "private.sqlite") as database:
                for path, root in rendered:
                    path.parent.mkdir(exist_ok=True)
                    path.write_bytes(etree.tostring(root, encoding="UTF-8"))
                    database.index_file(path, path.parent.name, path.name)
                resolver = UrnResolver(database)
                for lang, project in PROJECTS.items():
                    for identity, expected in [
                        (verse, "First. Name Name mercy rest."),
                        (verse + "/a", "First. Name Name mercy"),
                        (verse + "/b", "rest."),
                        (verse + "/adonai_adonai", "Name Name mercy"),
                        (nextverse + "/notzer_chesed", "Keep"),
                        (nextverse + "/venakeh", "Clean."),
                    ]:
                        with self.subTest(lang=lang, identity=identity):
                            [mapping] = resolver.resolve(identity + "@" + project)
                            state = LinearData(
                                xml_cache=XMLCache(directory),
                                project_priority=[project],
                                annotation_projects=[],
                            )
                            result = ExternalCompilerProcessor(
                                project,
                                mapping.file_name,
                                mapping.element_path,
                                mapping.end_element_path or mapping.element_path,
                                include_tail_after_end=mapping.end_includes_tail,
                                linear_data=state,
                                reference_database=database,
                            ).process()
                            compiled = etree.Element("output")
                            compiled.extend(result)
                            text = " ".join("".join(compiled.itertext()).split())
                            self.assertEqual(text, expected)
                            self.assertNotIn("Unrelated", text)
                            self.assertTrue(
                                compiled.xpath(
                                    ".//tei:pb[@facs='https://example.org/1']",
                                    namespaces={"tei": T[1:-1]},
                                )
                            )
                            if identity.startswith(verse):
                                self.assertNotIn("Keep", text)
                            self.assertFalse(
                                compiled.xpath(
                                    ".//j:divineName/tei:milestone",
                                    namespaces={"j": J[1:-1], "tei": T[1:-1]},
                                )
                            )


class TestPrintedRoleTravelsWithWords(unittest.TestCase):
    def test_local_source_label_pairs_inline_and_does_not_leak_to_bible_reuse(self):
        base = ROOT_URN + "/synthetic_local_role"
        part = base + "/1"
        verse = "urn:x-opensiddur:text:bible:psalms/1/1"
        unit = {
            "stem": "source",
            "urn": base,
            "title": {"he": "Source", "en": "Source"},
            "languages": {},
        }
        for lang, text in [("he", "שלום"), ("en", "Peace")]:
            unit["languages"][lang] = [
                {
                    "paragraph": 1,
                    "corresp": part,
                    "fragments": [
                        {
                            "text": text,
                            "scan": "s1",
                            "printed_page": "1",
                            "quotations": [
                                {
                                    "text": text,
                                    "source_reference": verse,
                                    "source_reference_corresp": verse,
                                    "chapter_corresp": base + "/chapter",
                                    "inline_scope": True,
                                }
                            ],
                        }
                    ],
                }
            ]
        recipe = {
            "title": unit["title"],
            "units": [unit],
            "order": [
                {
                    "key": "source",
                    "witnesses": ["he", "en"],
                    "prose_range": True,
                    "align_parts": True,
                    "declarations": [
                        {
                            "type": "opensiddur:paratext",
                            "features": {"performance-rubrics": True},
                        }
                    ],
                    "ranges": [
                        {
                            "target": part,
                            "witnesses": ["he", "en"],
                            "alignment_corresp": base + "/alignment",
                            "parts": [
                                {
                                    "target": part,
                                    "witnesses": ["he", "en"],
                                    "role": "urn:x-opensiddur:instruction:role/reader",
                                }
                            ],
                        }
                    ],
                }
            ],
            "source_performance_labels": [
                {
                    "id": "initial_reader",
                    "file": PROJECTS["he"] + "/source.xml",
                    "language": "he",
                    "at_part_start": part,
                    "printed": "ח׳",
                    "expansion": "חזן",
                    "role": "urn:x-opensiddur:instruction:role/reader",
                }
            ],
        }
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            documents = [
                (directory / PROJECTS[lang] / "source.xml", source_witness(unit, lang))
                for lang in PROJECTS
            ]
            documents += [
                (
                    directory / PROJECTS[lang] / (SERVICE_STEM + ".xml"),
                    service_document(recipe, lang, service_urn=SERVICE_URN),
                )
                for lang in PROJECTS
            ]
            documents = append_canonical_wrappers(documents, recipe, directory)
            with ReferenceDatabase(directory / "private.sqlite") as database:
                for path, root in documents:
                    path.parent.mkdir(exist_ok=True)
                    path.write_bytes(etree.tostring(root, encoding="UTF-8"))
                    database.index_file(path, path.parent.name, path.name)
                resolver = UrnResolver(database)
                for enabled in (None, True):
                    for identity in (part, verse):
                        with self.subTest(enabled=enabled, identity=identity):
                            [mapping] = resolver.resolve(
                                identity + "@" + PROJECTS["he"]
                            )
                            state = LinearData(
                                xml_cache=XMLCache(directory),
                                project_priority=[PROJECTS["he"]],
                                annotation_projects=[],
                            )
                            load_default_settings(
                                PROJECTS["he"], mapping.file_name, state, directory
                            )
                            if enabled:
                                state.conditional_settings.append(
                                    ConditionalSettingEntry(
                                        declare_id="test",
                                        fs_type="opensiddur:paratext",
                                        feature_name="performance-rubrics",
                                        value=True,
                                        source="init",
                                    )
                                )
                            result = ExternalCompilerProcessor(
                                PROJECTS["he"],
                                mapping.file_name,
                                mapping.element_path,
                                mapping.end_element_path or mapping.element_path,
                                include_tail_after_end=mapping.end_includes_tail,
                                linear_data=state,
                                reference_database=database,
                            ).process()
                            out = etree.Element("output")
                            out.extend(result)
                            text = "".join(out.itertext())
                            self.assertIn("שלום", text)
                            self.assertEqual(
                                "ח" in text, bool(enabled and identity == part)
                            )
                state = LinearData(
                    xml_cache=XMLCache(directory),
                    project_priority=[PROJECTS["he"]],
                    parallel_projects=[PROJECTS["en"]],
                    annotation_projects=[],
                )
                result = ExternalCompilerProcessor(
                    PROJECTS["he"],
                    SERVICE_STEM + ".xml",
                    linear_data=state,
                    reference_database=database,
                ).process()
                out = etree.Element("output")
                out.extend(result)
                ns = {"p": "http://jewishliturgy.org/ns/processing"}
                leafrows = [
                    r
                    for r in out.xpath(".//p:parallel", namespaces=ns)
                    if not r.xpath(".//p:parallel", namespaces=ns)
                ]
                self.assertTrue(
                    any(
                        "ח" in "".join(r[0].itertext())
                        and "שלום" in "".join(r[0].itertext())
                        and "Peace" in "".join(r[1].itertext())
                        for r in leafrows
                    )
                )
                self.assertFalse(
                    any(
                        "ח" in "".join(r[0].itertext())
                        and "שלום" not in "".join(r[0].itertext())
                        for r in leafrows
                    )
                )


class TestAmendedProviderIsolation(unittest.TestCase):
    def test_new_amended_provider_cannot_duplicate_an_earlier_different_file(self):
        for identity, collection in [
            ("urn:x-opensiddur:text:bible:exodus/34/6", "canonical_verse_projections"),
            ("urn:x-opensiddur:text:prayer:synthetic_compound", "canonical_wrappers"),
            ("urn:x-opensiddur:text:metsudah:synthetic_intro/1", "units"),
        ]:
            with (
                self.subTest(identity=identity),
                tempfile.TemporaryDirectory() as temporary,
            ):
                directory = Path(temporary)
                batch = directory / "sources/batches/current"
                batch.mkdir(parents=True)
                projects = directory / "project"
                project = projects / PROJECTS["he"]
                project.mkdir(parents=True)
                old = project / "earlier.xml"
                old.write_text(
                    f'<TEI xmlns="{T[1:-1]}"><text><body><div corresp="{identity}">Old</div></body></text></TEI>'
                )
                root = etree.fromstring(
                    f'<TEI xmlns="{T[1:-1]}"><text><body><div corresp="{identity}">New</div></body></text></TEI>'
                )
                recipe = {"units": []}
                recipe[collection] = [{"stem": "provider"}]
                with mock.patch(
                    "opensiddur.importer.marmorstein_yom_kippur_day.repetition_before_selichot.verified_initial_printings",
                    return_value=set(),
                ):
                    with self.assertRaisesRegex(
                        ValueError, "Canonical source identity already exists"
                    ):
                        validate_amended_batch_isolation(
                            recipe, batch, projects, [(project / "provider.xml", root)]
                        )

    def test_amended_files_cannot_supply_the_same_identity_twice(self):
        for identity in [
            "urn:x-opensiddur:text:bible:exodus/34/6",
            "urn:x-opensiddur:text:prayer:synthetic_compound",
            "urn:x-opensiddur:text:metsudah:synthetic_intro/1",
        ]:
            with (
                self.subTest(identity=identity),
                tempfile.TemporaryDirectory() as temporary,
            ):
                directory = Path(temporary)
                batch = directory / "sources/batches/current"
                batch.mkdir(parents=True)
                projects = directory / "project"
                project = projects / PROJECTS["he"]
                project.mkdir(parents=True)
                recipe = {"units": [{"stem": "first"}, {"stem": "second"}]}
                documents = [
                    (
                        project / (stem + ".xml"),
                        etree.fromstring(
                            f'<TEI xmlns="{T[1:-1]}"><text><body><div corresp="{identity}">Words</div></body></text></TEI>'
                        ),
                    )
                    for stem in ("first", "second")
                ]
                with self.assertRaisesRegex(ValueError, "multiple batch providers"):
                    validate_amended_batch_isolation(recipe, batch, projects, documents)


class TestDocumentaryRepriseBoundary(unittest.TestCase):
    def test_closing_cue_keeps_condition_and_does_not_join_next_poem(self):
        root = etree.fromstring(
            f'<TEI xmlns="{T[1:-1]}" xmlns:j="{J[1:-1]}"><text><body><div>'
            '<j:conditional xml:id="shabbat"/><div><p>First poem.</p>'
            f'<note type="instruction"><ref target="{SERVICE_URN}/reprises/first@edition">Repeat.</ref></note>'
            '</div><j:endConditional target="#shabbat"/>'
            '<div><p>Other poem.</p><note type="description">Inline role</note></div>'
            "</div></body></text></TEI>"
        )
        directory = Path("/synthetic")
        documents = [(directory / "edition" / (SERVICE_STEM + ".xml"), root)]
        separate_documentary_reprises(documents, directory)
        [cue] = root.xpath(
            "//tei:note[@type='instruction']", namespaces={"tei": T[1:-1]}
        )
        self.assertEqual(cue.getparent().tag, T + "p")
        self.assertEqual(cue.getparent().getprevious().text, "First poem.")
        self.assertIsNone(cue.getparent().getnext())
        self.assertEqual(
            cue.getparent().getparent().getnext().tag, J + "endConditional"
        )
        [role] = root.xpath(
            "//tei:note[@type='description']", namespaces={"tei": T[1:-1]}
        )
        self.assertEqual(role.getparent().tag, T + "div")
        self.assertEqual(
            " ".join(root.itertext()), "First poem. Repeat. Other poem. Inline role"
        )


class TestCaptionCalloutRow(unittest.TestCase):
    def test_caption_targets_the_qualified_source_range_without_an_empty_anchor(self):
        root = etree.fromstring(
            f'<TEI xmlns="{T[1:-1]}" xmlns:j="{J[1:-1]}">'
            '<standOff type="notes"><note type="commentary" target="#caption">Caption</note></standOff>'
            '<text><body><div><anchor xml:id="caption"/>'
            '<p><milestone unit="prayer-part" corresp="urn:row"/>'
            '<j:transclude target="urn:words@edition"/></p></div></body></text></TEI>'
        )
        directory = Path("/synthetic")
        recipe = {
            "source_annotations": [{"file": "edition/service.xml", "id": "caption"}]
        }
        attach_documentary_captions(
            [(directory / "edition/service.xml", root)], recipe, directory
        )
        self.assertFalse(root.xpath("//*[@xml:id='caption']"))
        [note] = root.xpath("//tei:note", namespaces={"tei": T[1:-1]})
        self.assertEqual(note.get("target"), "urn:words@edition")
        self.assertEqual(note.text, "Caption")
        [call] = root.xpath("//j:transclude", namespaces={"j": J[1:-1]})
        self.assertEqual(call.getprevious().get("corresp"), "urn:row")
        self.assertEqual(call.get("target"), "urn:words@edition")


class TestConditionCaptionAlignment(unittest.TestCase):
    def test_caption_pairs_and_its_scope_survives_wrapper_in_all_three_states(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            documents = []
            recipe = {
                "order": [
                    {"condition_labels": [{"witnesses": ["he"]}, {"witnesses": ["en"]}]}
                ]
            }
            for lang, project in PROJECTS.items():
                root = etree.fromstring(
                    f'<TEI xmlns="{T[1:-1]}" xmlns:j="{J[1:-1]}" xml:lang="{lang}"><text><body><div corresp="{SERVICE_URN}">'
                    '<j:conditional xml:id="daytime_selichot_opening_0">'
                    f'<note type="instruction" xml:lang="{lang}">{"בשבת" if lang == "he" else "On Sabbath."}</note>'
                    '<fs type="opensiddur:holiday-aggregate"><f name="shabbat"><binary value="true"/></f></fs>'
                    "</j:conditional>"
                    f'<div corresp="{SERVICE_URN}/words"><p>{"בפנים" if lang == "he" else "INSIDE"}</p></div>'
                    '<j:endConditional target="#daytime_selichot_opening_0"/>'
                    f'<div corresp="{SERVICE_URN}/after"><p>{"אחרי" if lang == "he" else "AFTER"}</p></div>'
                    "</div></body></text></TEI>"
                )
                documents.append((directory / project / (SERVICE_STEM + ".xml"), root))
            align_documentary_condition_captions(documents, recipe, directory)
            with ReferenceDatabase(directory / "private.sqlite") as database:
                for path, root in documents:
                    path.parent.mkdir()
                    path.write_bytes(etree.tostring(root))
                    database.index_file(path, path.parent.name, path.name)
                for value in [True, False, None]:
                    with self.subTest(setting=value):
                        state = load_default_settings(
                            PROJECTS["he"],
                            SERVICE_STEM + ".xml",
                            linear_data=LinearData(xml_cache=XMLCache(directory)),
                            project_directory=directory,
                        )
                        state.parallel_projects = [PROJECTS["en"]]
                        state.project_priority = list(PROJECTS.values())
                        state.annotation_projects = []
                        state.conditional_settings.append(
                            ConditionalSettingEntry(
                                declare_id="fixture",
                                fs_type="opensiddur:holiday-aggregate",
                                feature_name="shabbat",
                                value=Undefined if value is None else value,
                                source="init",
                            )
                        )
                        result = ExternalCompilerProcessor(
                            PROJECTS["he"],
                            SERVICE_STEM + ".xml",
                            linear_data=state,
                            reference_database=database,
                        ).process()
                        out = etree.Element("output")
                        out.extend(result)
                        text = "".join(out.itertext())
                        self.assertEqual("INSIDE" in text, value is not False)
                        self.assertEqual("בפנים" in text, value is not False)
                        self.assertIn("AFTER", text)
                        self.assertIn("אחרי", text)
                        rows = out.xpath(
                            ".//p:parallel[.//j:conditional/tei:note]",
                            namespaces={
                                "p": "http://jewishliturgy.org/ns/processing",
                                "j": J[1:-1],
                                "tei": T[1:-1],
                            },
                        )
                        if value is None:
                            self.assertEqual(len(rows), 1)
                            self.assertEqual(
                                len(
                                    rows[0].xpath(
                                        ".//j:conditional/tei:note",
                                        namespaces={"j": J[1:-1], "tei": T[1:-1]},
                                    )
                                ),
                                2,
                            )
                        else:
                            self.assertFalse(rows)
                            self.assertNotIn("On Sabbath.", text)
