"""Review guards and range semantics for responsive daytime source witnesses."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from lxml import etree

from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.linear import LinearData
from opensiddur.exporter.refdb import find_end_of_mapping
from opensiddur.importer.marmorstein_yom_kippur_day import BOOK, PROJECTS, ROOT_URN
from opensiddur.importer.marmorstein_yom_kippur_day.continuation import (
    BATCH,
    main,
    source_witness,
)

T = "{http://www.tei-c.org/ns/1.0}"
N = {"tei": T[1:-1]}


class TestContinuationApproval(unittest.TestCase):
    def test_matching_digest_cannot_authorize_changed_words_or_directions(self):
        resolved = {"units": [], "order": [], "corrections": []}
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            batch = root / BOOK / BATCH
            batch.mkdir(parents=True)
            raw = json.dumps(resolved).encode()
            digest = hashlib.sha256(raw).hexdigest()
            (batch / "resolved.json").write_bytes(raw)
            (batch / "source_approval.json").write_text(
                json.dumps(
                    {
                        "status": "approved_source_only",
                        "working_readings_sha256": digest,
                    }
                ),
                encoding="utf-8",
            )
            for changed in resolved:
                with self.subTest(changed=changed):
                    recipe = {
                        **resolved,
                        "resolved_sha256": digest,
                        changed: [{"text": "unreviewed"}],
                    }
                    (batch / "encoding_recipe.json").write_text(
                        json.dumps(recipe), encoding="utf-8"
                    )
                    output = root / "project"
                    with self.assertRaisesRegex(
                        ValueError, "differs from the adjudicated source"
                    ):
                        main(
                            [
                                "--source-root",
                                str(root),
                                "--project-directory",
                                str(output),
                            ]
                        )
                    self.assertFalse(output.exists())


class TestResponsiveSourceRanges(unittest.TestCase):
    def test_recurring_response_and_reader_have_independent_complete_ranges(self):
        urn = "urn:x-opensiddur:text:poem:synthetic_response"
        unit = {
            "stem": "synthetic_response",
            "urn": urn,
            "responsive": True,
            "response_source": "urn:x-opensiddur:text:prayer:synthetic_refrain",
            "title": {"he": "Example"},
            "languages": {
                "he": [
                    {
                        "corresp": urn + "/" + str(i),
                        "responsive_parts": {"reader": word, "congregation": "תגובה."},
                        "fragments": [
                            {
                                "scan": "s" + str(20 + i),
                                "printed_page": "1",
                                "text": word + " תגובה.",
                            }
                        ],
                    }
                    for i, word in enumerate(("ראשון.", "שני."), 1)
                ]
            },
        }
        source = source_witness(unit, "he")
        contexts = [
            ROOT_URN
            + "/shacharit/responsive_occurrences/synthetic_response/response_"
            + str(i)
            for i in (1, 2)
        ]
        mappings = [
            (urn + "/1", "ראשון."),
            (contexts[0], "תגובה."),
            (urn + "/2", "שני."),
            (contexts[1], "תגובה."),
        ]
        self.assertFalse(source.xpath("//tei:text//tei:note", namespaces=N))
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            directory = base / PROJECTS["he"]
            directory.mkdir()
            (directory / "poem.xml").write_bytes(
                etree.tostring(source, encoding="UTF-8")
            )
            for identity, expected in mappings:
                with self.subTest(identity=identity):
                    (marker,) = source.xpath(
                        "//tei:milestone[@corresp=$identity]",
                        identity=identity,
                        namespaces=N,
                    )
                    end, include_tail = find_end_of_mapping(marker)
                    state = LinearData()
                    state.xml_cache.base_path = base
                    processor = ExternalCompilerProcessor(
                        PROJECTS["he"],
                        "poem.xml",
                        source.getroottree().getpath(marker),
                        end,
                        include_tail_after_end=include_tail,
                        linear_data=state,
                        reference_database=MagicMock(),
                    )
                    result = processor.process()
                    actual = " ".join(
                        "".join(node.itertext()).strip() for node in result
                    ).strip()
                    self.assertEqual(expected, actual)
        self.assertEqual(2, len(set(source.xpath("//tei:pb/@facs", namespaces=N))))
        self.assertEqual(2, len(set(contexts)))
