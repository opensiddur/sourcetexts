"""Edition-qualified annotations stay with the selected text's edition."""

import tempfile
import unittest
from pathlib import Path

from lxml import etree

from opensiddur.exporter.cache import XMLCache
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.linear import LinearData
from opensiddur.exporter.refdb import ReferenceDatabase

T = "{http://www.tei-c.org/ns/1.0}"
URN = "urn:x-opensiddur:text:siddur:synthetic/annotation_part"


class TestQualifiedAnnotations(unittest.TestCase):
    def test_qualified_note_reaches_only_its_edition_and_stays_with_words(self):
        for kind in ("milestone", "div"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as temporary:
                directory = Path(temporary)
                with ReferenceDatabase(directory / "private.sqlite") as database:
                    for project, words in [
                        ("edition_a", "FIRST"),
                        ("edition_b", "SECOND"),
                    ]:
                        root = etree.Element(
                            T + "TEI",
                            attrib={"{http://www.w3.org/XML/1998/namespace}lang": "en"},
                        )
                        body = etree.SubElement(
                            etree.SubElement(root, T + "text"), T + "body"
                        )
                        if kind == "div":
                            body = etree.SubElement(body, T + "div", corresp=URN)
                        paragraph = etree.SubElement(body, T + "p")
                        if kind == "milestone":
                            etree.SubElement(
                                paragraph,
                                T + "milestone",
                                unit="prayer-part",
                                corresp=URN,
                            ).tail = words
                            etree.SubElement(
                                paragraph, T + "milestone", unit="prayer-part"
                            )
                        else:
                            paragraph.text = words
                        path = directory / project / "index.xml"
                        path.parent.mkdir()
                        path.write_bytes(etree.tostring(root))
                        database.index_file(path, project, path.name)
                    notes = etree.Element(
                        T + "TEI",
                        attrib={"{http://www.w3.org/XML/1998/namespace}lang": "en"},
                    )
                    standoff = etree.SubElement(notes, T + "standOff", type="notes")
                    for target, text in [
                        (URN + "@edition_a", "QUALIFIED"),
                        (URN, "BARE"),
                    ]:
                        etree.SubElement(
                            standoff, T + "note", type="commentary", target=target
                        ).text = text
                    path = directory / "commentary" / "index.xml"
                    path.parent.mkdir()
                    path.write_bytes(etree.tostring(notes))
                    database.index_file(path, path.parent.name, path.name)
                    for project, expected in [
                        ("edition_a", ["QUALIFIED", "BARE"]),
                        ("edition_b", ["BARE"]),
                    ]:
                        with self.subTest(project=project):
                            state = LinearData(
                                xml_cache=XMLCache(directory),
                                project_priority=[project],
                                annotation_projects=["commentary"],
                            )
                            result = ExternalCompilerProcessor(
                                project,
                                "index.xml",
                                linear_data=state,
                                reference_database=database,
                            ).process()
                            out = etree.Element("output")
                            out.extend(result)
                            found = out.xpath(
                                ".//tei:text//tei:note[@type='commentary']",
                                namespaces={"tei": T[1:-1]},
                            )
                            self.assertEqual(
                                ["".join(n.itertext()) for n in found], expected
                            )
                            for note in found:
                                paragraph = next(note.iterancestors(T + "p"))
                                self.assertIn(
                                    "FIRST" if project == "edition_a" else "SECOND",
                                    "".join(paragraph.itertext()),
                                )
                    state = LinearData(
                        xml_cache=XMLCache(directory),
                        project_priority=["edition_a"],
                        annotation_projects=[],
                    )
                    result = ExternalCompilerProcessor(
                        "edition_a",
                        "index.xml",
                        linear_data=state,
                        reference_database=database,
                    ).process()
                    out = etree.Element("output")
                    out.extend(result)
                    self.assertFalse(
                        out.xpath(".//tei:text//tei:note", namespaces={"tei": T[1:-1]})
                    )
