"""Name annotation must not change a source metadata selector's target."""

import unittest

from lxml import etree

from opensiddur.importer.scan.amendments import amend_identity_sources
from opensiddur.importer.scan.selectors import SourceSelectors

T = "http://www.tei-c.org/ns/1.0"
J = "http://jewishliturgy.org/ns/jlptei/2"


class SourceSelectorTests(unittest.TestCase):
    def document(self, marked):
        inner = '<seg source="urn:x-opensiddur:text:prayer:example">First</seg>'
        if marked:
            inner = "<j:divineName>" + inner + "</j:divineName>"
        return etree.fromstring(
            f'<TEI xmlns="{T}" xmlns:j="{J}"><text><body><p>{inner} <seg source="urn:x-opensiddur:text:prayer:other">Second</seg></p></body></text></TEI>'
        )

    def test_wrapping_and_unwrapping_names_does_not_shift_same_tag_siblings(self):
        before = self.document(False)
        original = before.find(f".//{{{T}}}seg")
        binding = {
            "xpath": SourceSelectors(before).path_for(original),
            "source": original.get("source"),
        }
        for marked in (False, True):
            root = self.document(marked)
            name_count = len(root.findall(f".//{{{J}}}divineName"))
            selected = SourceSelectors(root).select(binding)
            self.assertEqual(selected.text, "First")
            self.assertEqual(
                amend_identity_sources(
                    [("a", root)], [{"path": "a", "bindings": [binding]}]
                ),
                1,
            )
            self.assertIsNone(selected.get("source"))
            self.assertEqual(
                root.findall(f".//{{{T}}}seg")[1].get("source"),
                "urn:x-opensiddur:text:prayer:other",
            )
            self.assertEqual(len(root.findall(f".//{{{J}}}divineName")), name_count)

    def test_projection_preserves_original_text_tails_comments_and_children(self):
        root = etree.fromstring(
            f'<TEI xmlns="{T}" xmlns:j="{J}"><text><body><p>A<j:divineName>B<seg>C</seg>D<!--comment--></j:divineName>E<seg>F</seg>G</p></body></text></TEI>'
        )
        original = etree.tostring(root)
        selectors = SourceSelectors(root)
        self.assertEqual("".join(selectors.view.itertext()), "".join(root.itertext()))
        for node in root.findall(f".//{{{T}}}seg"):
            self.assertIs(selectors.select({"xpath": selectors.path_for(node)}), node)
        self.assertEqual(etree.tostring(root), original)

    def test_name_wrapper_foreign_node_ambiguous_or_missing_selector_reject(self):
        root = self.document(True)
        selectors = SourceSelectors(root)
        for node in [root.find(f".//{{{J}}}divineName"), etree.Element("outside")]:
            with self.assertRaises(ValueError):
                selectors.path_for(node)
        for path in [
            "/tei:TEI/tei:text/tei:body//tei:seg",
            "/tei:TEI/tei:text/tei:missing",
            "/tei:TEI/tei:text/tei:body/tei:p/j:divineName",
            True,
        ]:
            with self.subTest(path=path), self.assertRaises(ValueError):
                selectors.select({"xpath": path})
