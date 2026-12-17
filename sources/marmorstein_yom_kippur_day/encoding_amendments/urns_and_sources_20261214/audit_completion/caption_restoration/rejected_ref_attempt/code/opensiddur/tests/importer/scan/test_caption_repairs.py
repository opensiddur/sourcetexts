"""Reusable instruction captions keep exact source words and mixed tails."""

import hashlib
import unittest
from copy import deepcopy

from lxml import etree as E

from opensiddur.importer.scan.amendments import (
    amend_caption_attributes,
    amend_caption_notes,
)

T = "http://www.tei-c.org/ns/1.0"
ROLE = "urn:x-opensiddur:instruction:role/"
PATH = "edition-author-1965-he/service.xml"


def digest(node):
    return hashlib.sha256(E.tostring(node, method="c14n", with_tail=False)).hexdigest()


def document(caption, tail=" prayer words"):
    return E.fromstring(
        f'<TEI xmlns="{T}" xml:lang="he"><text><body><p>{caption}{tail}</p></body></text></TEI>'.encode()
    )


def note(text="Reader", attrs=""):
    return f'<note xmlns="{T}" type="description" xml:lang="he" facs="https://example.test/scan/1" {attrs}>{text}</note>'


def repair(root, fragment, kind, **extra):
    original = root.find(f".//{{{T}}}note")
    binding = {
        "element": list(root.iter()).index(original),
        "before_node_c14n_sha256": digest(original),
        "kind": kind,
        "after_fragment_xml": fragment,
        **extra,
    }
    after = deepcopy(root)
    target = after.find(f".//{{{T}}}note")
    replacements = list(
        E.fromstring(("<fragment>" + fragment + "</fragment>").encode())
    )
    replacements[-1].tail = target.tail
    parent = target.getparent()
    position = parent.index(target)
    parent.remove(target)
    for i, node in enumerate(replacements):
        parent.insert(position + i, node)
    return {
        "path": PATH,
        "before_c14n_sha256": digest(root),
        "after_c14n_sha256": digest(after),
        "bindings": [binding],
    }, after


class CaptionRestorationTests(unittest.TestCase):
    def test_missing_role_restores_description_and_preserves_choice_and_words(self):
        root = document(
            note("<choice><abbr>קו״ח</abbr><expan>קהל וחזן</expan></choice>")
        )
        original = root.find(f".//{{{T}}}note")
        record = {
            "path": PATH,
            "before_c14n_sha256": digest(root),
            "bindings": [
                {
                    "element": list(root.iter()).index(original),
                    "attribute": "corresp",
                    "before": None,
                    "after": ROLE + "reader_and_congregation",
                }
            ],
        }
        after = deepcopy(root)
        after.find(f".//{{{T}}}note").set("corresp", ROLE + "reader_and_congregation")
        record["after_c14n_sha256"] = digest(after)
        self.assertEqual(amend_caption_attributes([(PATH, root)], [record]), 1)
        self.assertEqual(digest(root), digest(after))

    def test_missing_role_rejects_instruction_spoken_words_and_existing_values(self):
        for caption in [
            note(attrs='corresp=""'),
            note(attrs='corresp=" "'),
            note(attrs=f'corresp="{ROLE}reader"'),
            note().replace('type="description"', 'type="instruction"'),
            note().replace("<note ", "<seg ").replace("</note>", "</seg>"),
            note("<p>Reader</p>"),
            note("<note>Reader</note>"),
            note(attrs='target="#other"'),
        ]:
            with self.subTest(caption=caption):
                root = document(caption)
                selected = root.find(f".//{{{T}}}p")[0]
                record = {
                    "path": PATH,
                    "before_c14n_sha256": digest(root),
                    "after_c14n_sha256": "bad",
                    "bindings": [
                        {
                            "element": list(root.iter()).index(selected),
                            "attribute": "corresp",
                            "before": None,
                            "after": ROLE + "reader",
                        }
                    ],
                }
                before = digest(root)
                with self.assertRaises(ValueError):
                    amend_caption_attributes([(PATH, root)], [record])
                self.assertEqual(digest(root), before)

    def test_nested_caption_addition_rejects_atomically_after_another_file(self):
        good = document(note("Reader"))
        bad = document('<note type="commentary">' + note("Reader") + "</note>")
        records = []
        for path, root in [("good", good), ("bad", bad)]:
            target = root.find(f'.//{{{T}}}note[@type="description"]')
            after = deepcopy(root)
            after.find(f'.//{{{T}}}note[@type="description"]').set(
                "corresp", ROLE + "reader"
            )
            records.append(
                {
                    "path": path,
                    "before_c14n_sha256": digest(root),
                    "after_c14n_sha256": digest(after),
                    "bindings": [
                        {
                            "element": list(root.iter()).index(target),
                            "attribute": "corresp",
                            "before": None,
                            "after": ROLE + "reader",
                        }
                    ],
                }
            )
        before = [digest(good), digest(bad)]
        with self.assertRaises(ValueError):
            amend_caption_attributes([("good", good), ("bad", bad)], records)
        self.assertEqual([digest(good), digest(bad)], before)

    def test_exact_split_preserves_newline_and_outside_tail(self):
        for a, b, ra, rb in [
            ("הש״ץ מקרא.", "הקהל אומר.", "reader/prompts", "congregation"),
            ("Priests:", "Congregation:", "kohanim", "congregation"),
        ]:
            with self.subTest(a=a):
                root = document(note(a + "\n" + b), " after <seg>unchanged</seg> tail")
                fragment = (
                    note(a, f'corresp="{ROLE}{ra}"')
                    + "\n"
                    + note(b, f'corresp="{ROLE}{rb}"')
                )
                record, after = repair(root, fragment, "split_caption")
                self.assertEqual(amend_caption_notes([(PATH, root)], [record]), 1)
                self.assertEqual(digest(root), digest(after))
                self.assertEqual(root.find(f".//{{{T}}}p")[0].tail, "\n")
                self.assertEqual(root.find(f".//{{{T}}}p")[1].tail, " after ")

    def test_caller_is_separate_and_both_choice_branches_survive(self):
        choice = "<choice><abbr>חו״ק</abbr><expan>חזן וקהל</expan></choice>"
        root = document(note(choice + " *)"), " unchanged")
        target = "urn:x-opensiddur:text:siddur:yom_kippur/neilah/place@edition-author-1965-he"
        fragment = (
            note(choice, f'corresp="{ROLE}reader_and_congregation"')
            + f' <ref xmlns="{T}" target="{target}">*)</ref>'
        )
        record, after = repair(
            root, fragment, "extract_caller", reference_target=target
        )
        self.assertEqual(amend_caption_notes([(PATH, root)], [record]), 1)
        self.assertEqual(digest(root), digest(after))
        self.assertEqual(root.find(f".//{{{T}}}ref").tail, " unchanged")
        for bad in [
            fragment.replace("*)", "*"),
            fragment.replace("קהל", "אחר"),
            fragment.replace(target, target.replace("@edition", "@other")),
            fragment + " ",
        ]:
            candidate = document(note(choice + " *)"))
            record, _ = repair(
                candidate, bad, "extract_caller", reference_target=target
            )
            before = digest(candidate)
            with self.assertRaises(ValueError):
                amend_caption_notes([(PATH, candidate)], [record])
            self.assertEqual(digest(candidate), before)

    def test_malformed_same_edition_destination_rejects(self):
        choice = "<choice><abbr>חו״ק</abbr><expan>חזן וקהל</expan></choice>"
        for place in ["bad//place", "UPPER", "place#anchor"]:
            with self.subTest(place=place):
                root = document(note(choice + " *)"))
                target = (
                    "urn:x-opensiddur:text:siddur:" + place + "@edition-author-1965-he"
                )
                fragment = (
                    note(choice, f'corresp="{ROLE}reader_and_congregation"')
                    + f' <ref xmlns="{T}" target="{target}">*)</ref>'
                )
                record, _ = repair(
                    root, fragment, "extract_caller", reference_target=target
                )
                before = digest(root)
                with self.assertRaises(ValueError):
                    amend_caption_notes([(PATH, root)], [record])
                self.assertEqual(digest(root), before)

    def test_reading_correction_requires_exact_evidence_and_plain_note(self):
        root = document(note("קר״ח"))
        fragment = note("קו״ח", f'corresp="{ROLE}reader_and_congregation"')
        record, after = repair(
            root,
            fragment,
            "correct_transcription",
            allowed_reading_change={
                "before": "קר״ח",
                "after": "קו״ח",
                "evidence_sha256": "a" * 64,
            },
        )
        self.assertEqual(amend_caption_notes([(PATH, root)], [record]), 1)
        self.assertEqual(digest(root), digest(after))
        for change in [
            {},
            {"before": "קר״ח", "after": "אחר", "evidence_sha256": "a" * 64},
            {"before": "קר״ח", "after": "קו״ח", "evidence_sha256": "missing"},
        ]:
            candidate = document(note("קר״ח"))
            record, _ = repair(
                candidate,
                fragment,
                "correct_transcription",
                allowed_reading_change=change,
            )
            with self.assertRaises(ValueError):
                amend_caption_notes([(PATH, candidate)], [record])

    def test_late_failure_across_files_is_atomic(self):
        roots = [document(note("A\nB")), document(note("C\nD"))]
        records = []
        for i, root in enumerate(roots):
            a, b = root.find(f".//{{{T}}}note").text.split("\n")
            record, _ = repair(
                root,
                note(a, f'corresp="{ROLE}reader"')
                + "\n"
                + note(b, f'corresp="{ROLE}congregation"'),
                "split_caption",
            )
            record["path"] = str(i)
            records.append(record)
        before = [digest(root) for root in roots]
        for mutation in ["postimage", "ordinal", "nodehash", "duplicate", "bool"]:
            with self.subTest(mutation=mutation):
                bad = deepcopy(records)
                if mutation == "postimage":
                    bad[-1]["after_c14n_sha256"] = "stale"
                if mutation == "ordinal":
                    bad[-1]["bindings"][0]["element"] = 100
                if mutation == "bool":
                    bad[-1]["bindings"][0]["element"] = True
                if mutation == "nodehash":
                    bad[-1]["bindings"][0]["before_node_c14n_sha256"] = "stale"
                if mutation == "duplicate":
                    bad[-1]["bindings"] *= 2
                with self.assertRaises(ValueError):
                    amend_caption_notes([(str(i), r) for i, r in enumerate(roots)], bad)
                self.assertEqual([digest(root) for root in roots], before)

    def test_multiple_original_ordinals_do_not_shift_after_splitting(self):
        root = document(
            note("A\nB") + " before " + note("C\nD") + " between " + note("E\nF")
        )
        originals = list(root.iter())
        after = deepcopy(root)
        bindings = []
        for original in root.findall(f".//{{{T}}}note"):
            a, b = original.text.split("\n")
            fragment = (
                note(a, f'corresp="{ROLE}reader"')
                + "\n"
                + note(b, f'corresp="{ROLE}congregation"')
            )
            one, _ = repair(document(note(a + "\n" + b)), fragment, "split_caption")
            binding = one["bindings"][0]
            binding["element"] = originals.index(original)
            binding["before_node_c14n_sha256"] = digest(original)
            bindings.append(binding)
        for target, binding in zip(
            list(after.findall(f".//{{{T}}}note")), bindings, strict=True
        ):
            replacements = list(
                E.fromstring(
                    (
                        "<fragment>" + binding["after_fragment_xml"] + "</fragment>"
                    ).encode()
                )
            )
            replacements[-1].tail = target.tail
            parent = target.getparent()
            position = parent.index(target)
            parent.remove(target)
            for offset, node in enumerate(replacements):
                parent.insert(position + offset, node)
        record = {
            "path": PATH,
            "before_c14n_sha256": digest(root),
            "after_c14n_sha256": digest(after),
            "bindings": bindings,
        }
        self.assertEqual(amend_caption_notes([(PATH, root)], [record]), 3)
        self.assertEqual(digest(root), digest(after))
        self.assertEqual(len(root.findall(f".//{{{T}}}note")), 6)

    def test_untrusted_fragment_syntax_rejects_before_mutation(self):
        root = document(note("A\nB"))
        base = (
            note("A", f'corresp="{ROLE}reader"')
            + "\n"
            + note("B", f'corresp="{ROLE}congregation"')
        )
        record, _ = repair(root, base, "split_caption")
        for fragment in [
            "<broken>",
            "<!DOCTYPE x>",
            "<?instruction x?>",
            base + " outside",
        ]:
            with self.subTest(fragment=fragment):
                candidate = deepcopy(record)
                candidate["bindings"][0]["after_fragment_xml"] = fragment
                before = digest(root)
                with self.assertRaises(ValueError):
                    amend_caption_notes([(PATH, root)], [candidate])
                self.assertEqual(digest(root), before)

    def test_structural_malformed_and_attribute_changes_reject(self):
        root = document(note("A\nB"))
        base = (
            note("A", f'corresp="{ROLE}reader"')
            + "\n"
            + note("B", f'corresp="{ROLE}congregation"')
        )
        for fragment in [
            base.replace('type="description"', 'type="instruction"', 1),
            base.replace("https://example.test/scan/1", "https://other.test", 1),
            base.replace("\n", " "),
            base + '<p xmlns="' + T + '">words</p>',
            base.replace(
                'corresp="' + ROLE + 'reader"',
                'corresp="urn:x-opensiddur:text:prayer:wrong"',
            ),
        ]:
            with self.subTest(fragment=fragment):
                record, _ = repair(root, fragment, "split_caption")
                with self.assertRaises(ValueError):
                    amend_caption_notes([(PATH, root)], [record])
        for attr in [
            'xml:id="caption"',
            'corresp="urn:x-opensiddur:text:prayer:wrong"',
        ]:
            candidate = document(note("A\nB", attr))
            record, _ = repair(candidate, base, "split_caption")
            with self.assertRaises(ValueError):
                amend_caption_notes([(PATH, candidate)], [record])


if __name__ == "__main__":
    unittest.main()
