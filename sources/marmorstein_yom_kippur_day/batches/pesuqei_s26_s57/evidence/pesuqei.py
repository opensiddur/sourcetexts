"""Continue daytime Shacharit with independently adjudicated Pesuqei de-Zimrah."""

import argparse
import hashlib
import json
from copy import deepcopy
from pathlib import Path

from lxml import etree

from opensiddur.common.constants import PROJECT_DIRECTORY, SOURCETEXTS_ROOT
from opensiddur.importer.marmorstein_rosh_hashanah_1.build import rubric_words, unit_urn
from opensiddur.importer.marmorstein_yom_kippur_eve.build import (
    normalize_document_names,
)
from opensiddur.importer.scan.authoring import (
    XML,
    apply_corrections,
    element,
    write_documents,
)
from opensiddur.importer.util.validation import validate

from . import BOOK, PROJECTS, ROOT_URN
from .morning import T, literal_witness, witness_header

BATCH = "batches/pesuqei_s26_s57"
SERVICE_URN = ROOT_URN + "/shacharit/pesuqei_dezimrah"


def edition_contexts(value):
    """Rehome donor arrangement identities without changing canonical prayer URNs."""
    if isinstance(value, dict):
        return {key: edition_contexts(item) for key, item in value.items()}
    if isinstance(value, list):
        return [edition_contexts(item) for item in value]
    if isinstance(value, str) and value.startswith("urn:x-opensiddur:"):
        for old in (
            "urn:x-opensiddur:text:siddur:rosh_hashanah/day_two/",
            "urn:x-opensiddur:text:siddur:rosh_hashanah/",
        ):
            if value.startswith(old):
                return ROOT_URN + "/" + value[len(old) :]
    return value


def source_witness(unit, lang):
    unit = deepcopy(unit)
    if unit["stem"] == "psalm_150_repeat":
        for segment in unit["languages"][lang]:
            segment["corresp"] = unit["urn"] + "/quote/psalms/150/6"
            segment["reference_unit"] = "verse"
            segment["chapter_corresp"] = unit["urn"] + "/quote/psalms/150"
    chapter = None
    quotation = 0
    for segment in unit["languages"][lang]:
        source = segment.get("source", "")
        if segment.get("reference_unit") == "verse" and source.startswith(
            "urn:x-opensiddur:text:bible:"
        ):
            current = "urn:x-opensiddur:text:bible:" + "/".join(source.split(":bible:", 1)[1].split("/")[:2])
            if current != chapter:
                quotation += 1
            chapter = current
            segment.setdefault(
                "chapter_corresp",
                ROOT_URN
                + "/morning_occurrences/"
                + unit["stem"]
                + "/quotation_"
                + str(quotation)
                + "/"
                + current.split(":bible:", 1)[1],
            )
        else:
            chapter = None
    root = literal_witness(unit, lang)
    nodes = list(root.iter())
    for index, marker in enumerate(nodes):
        if (
            marker.tag != T + "milestone"
            or marker.get("unit") != "chapter"
            or not marker.get("corresp")
        ):
            continue
        # Empty milestones close scopes. Only annotate already identified openers.
        for following in nodes[index + 1 :]:
            if following.tag == T + "milestone" and following.get("unit") == "chapter":
                break
            candidate = following.get("source", following.get("corresp", ""))
            if candidate.startswith("urn:x-opensiddur:text:bible:"):
                pieces = candidate.split(":bible:", 1)[1].split("/")
                if len(pieces) >= 2:
                    canonical = "urn:x-opensiddur:text:bible:" + "/".join(pieces[:2])
                    if marker.get("corresp") != canonical:
                        marker.set("source", canonical)
                    break
    return root


def service_document(recipe, lang):
    units = {unit["stem"]: unit for unit in recipe["units"]}
    keys = [item["key"] for item in recipe["order"]]
    if len(set(keys)) != len(keys) or set(keys) != set(units):
        raise ValueError("Unique source units and documentary order disagree")
    root, body = witness_header(
        lang,
        PROJECTS[lang],
        "פסוקי דזמרה" if lang == "he" else "Psalms of Praise",
        SERVICE_URN,
    )
    section = element(body, "div", corresp=SERVICE_URN)
    for item in recipe["order"]:
        unit = units[item["key"]]
        if item.get("hebrew_only_repeat") and "en" in unit["languages"]:
            raise ValueError("A printed Hebrew-only repetition cannot invent English")
        for instruction in item.get("instructions", []):
            if lang not in instruction["witnesses"]:
                continue
            note = element(
                section, "note", type="instruction", facs=instruction["facs"]
            )
            note.set(XML + "lang", instruction["language"])
            rubric_words(note, instruction, instruction["language"])
        if lang not in unit["languages"]:
            continue
        targets = (
            [
                (span["target"], lang in span.get("poetry_wrapper", []))
                for span in item.get("ranges", [])
                if lang in span["witnesses"]
            ]
            if item.get("ranges")
            else [
                (
                    item.get("documentary_target", unit.get("start", unit_urn(unit))),
                    False,
                )
            ]
        )
        if not targets:
            continue
        # A verse/chapter milestone extracts its ancestor's contents. Supply the
        # documentary paragraph boundary at the caller for prose range calls.
        caller = (
            element(section, "p")
            if ":bible:" in unit["urn"] and not unit.get("poetry", {}).get(lang)
            else section
        )
        for target, poetry_wrapper in targets:
            if poetry_wrapper and caller.tag == T + "p":
                raise ValueError("Poetry line wrapper requires a poetry source unit")
            destination = (
                element(element(caller, "lg"), "l") if poetry_wrapper else caller
            )
            element(
                destination,
                "j:transclude",
                type="external",
                target=target + "@" + PROJECTS[lang],
            )
    return root


def append_sequence(root, lang):
    root = deepcopy(root)
    parents = root.xpath(
        './/tei:div[@xml:id="morning_blessings"]',
        namespaces={"tei": T[1:-1], "xml": XML[1:-1]},
    )
    if len(parents) != 1:
        raise ValueError("The existing Shacharit section must be unique")
    target = SERVICE_URN + "@" + PROJECTS[lang]
    if any(node.get("target") == target for node in root.iter()):
        raise ValueError("Pesuqei continuation already appended")
    element(parents[0], "j:transclude", type="external", target=target)
    return root


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=SOURCETEXTS_ROOT)
    parser.add_argument("--project-directory", type=Path, default=PROJECT_DIRECTORY)
    args = parser.parse_args(argv)
    batch = args.source_root / BOOK / BATCH
    recipe = json.loads((batch / "encoding_recipe.json").read_text(encoding="utf-8"))
    digest = hashlib.sha256((batch / "resolved.json").read_bytes()).hexdigest()
    approval = json.loads((batch / "source_approval.json").read_text(encoding="utf-8"))
    if (
        digest != recipe["resolved_sha256"]
        or approval.get("status") != "approved_source_only"
        or approval.get("working_readings_sha256") != digest
    ):
        raise ValueError("Daytime Pesuqei source approval is missing or stale")
    recipe = edition_contexts(recipe)
    documents = []
    for unit in recipe["units"]:
        for lang in unit["languages"]:
            documents.append(
                (
                    args.project_directory / PROJECTS[lang] / (unit["stem"] + ".xml"),
                    source_witness(unit, lang),
                )
            )
    apply_corrections(
        {
            str(path.relative_to(args.project_directory)): root
            for path, root in documents
        },
        recipe["corrections"],
    )
    for lang in PROJECTS:
        documents.append(
            (
                args.project_directory / PROJECTS[lang] / "pesuqei_service.xml",
                service_document(recipe, lang),
            )
        )
        path = args.project_directory / PROJECTS[lang] / "morning_prayers_service.xml"
        documents.append(
            (path, append_sequence(etree.parse(str(path)).getroot(), lang))
        )
    for path in write_documents(
        normalize_document_names(documents), validator=validate
    ):
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
