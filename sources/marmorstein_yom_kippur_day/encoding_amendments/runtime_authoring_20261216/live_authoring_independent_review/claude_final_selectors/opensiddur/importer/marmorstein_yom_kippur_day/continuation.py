"""Render an adjudicated daytime Shacharit continuation and its service order."""

import argparse
import json
import re
import unicodedata
from contextlib import contextmanager
from contextvars import ContextVar
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from urllib.parse import urlsplit

from lxml import etree

from opensiddur.common.constants import PROJECT_DIRECTORY, SOURCETEXTS_ROOT
from opensiddur.common.urn_registry import COMPONENT_RE, parse_urn
from opensiddur.common.validate_names import load_spellings, respell, respell_urns
from opensiddur.exporter.urn import split_project
from opensiddur.importer.heidenheim_1965.units import (
    rubric_words,
    unit_urn,
    words,
)
from opensiddur.importer.scan.authoring import (
    XML,
    _insert_at,
    apply_corrections,
    element,
    feature_structures,
)
from opensiddur.importer.util.internet_archive import page_image_url
from opensiddur.importer.util.validation import validate

from . import BOOK, IDENTIFIER, PROJECTS, ROOT_URN
from .encoding import normalize_document_names
from .morning import T, witness_header
from .pesuqei import source_witness as plain_witness
from .roundtrip import stage_cli, write_documents

BATCH = "batches/nishmat_s58_s101"
SERVICE_URN = ROOT_URN + "/shacharit/nishmat_through_silent_amidah"


def resume_source_pages(root, events):
    """Retain a conditional page transition when its printed words are omitted."""
    nodes = list(root.iter())
    identities = [event["conditional_id"] for event in events]
    if len(set(identities)) != len(identities):
        raise ValueError("Duplicate conditional page resumption")
    for event in events:
        identity = event["conditional_id"]
        openers = [
            node
            for node in nodes
            if node.tag.endswith("}conditional") and node.get(XML + "id") == identity
        ]
        closers = [
            node
            for node in nodes
            if node.tag.endswith("}endConditional")
            and node.get("target") == "#" + identity
        ]
        if len(openers) != 1 or len(closers) != 1:
            raise ValueError("Page resumption requires one matching conditional scope")
        start, end = nodes.index(openers[0]), nodes.index(closers[0])
        facs = page_image_url(IDENTIFIER, int(event["scan"][1:]) - 1, size="")
        pages = [
            node
            for node in nodes[start + 1 : end]
            if node.tag == T + "pb" and node.get("facs") == facs
        ]
        if len(pages) != 1:
            raise ValueError(
                "Page resumption requires the actual page marker inside its condition"
            )
        inside_pages = [node for node in nodes[start + 1 : end] if node.tag == T + "pb"]
        if inside_pages[-1] is not pages[0]:
            raise ValueError(
                "Page resumption must name the last page inside its condition"
            )
        duplicate = deepcopy(pages[0])
        duplicate.attrib.pop(XML + "id", None)
        duplicate.tail, closers[0].tail = closers[0].tail, None
        closers[0].addnext(duplicate)
    return root


def validate_page_resumptions(unit):
    events = unit.get("page_resumptions", {})
    separators = unit.get("word_separators", {})
    if set(separators) - set(unit["languages"]):
        raise ValueError("Word separator configured for an absent source language")
    if separators and unit.get("responsive"):
        raise ValueError("Responsive sources do not support word separators")
    if set(events) - set(unit["languages"]):
        raise ValueError("Page resumption configured for an absent source language")
    if events and unit.get("responsive"):
        raise ValueError("Responsive sources do not support page resumptions")


def separate_conditional_words(root, identities):
    """Keep interword separators outside a clause and before the next text range."""
    if len(set(identities)) != len(identities):
        raise ValueError("Duplicate conditional word separator")
    for identity in identities:
        closers = root.xpath(
            "//j:endConditional[@target=$target]",
            namespaces={"j": "http://jewishliturgy.org/ns/jlptei/2"},
            target="#" + identity,
        )
        if len(closers) != 1:
            raise ValueError("Word separator requires one matching conditional closer")
        closer = closers[0]
        if (closer.tail or "").startswith(" "):
            raise ValueError("Conditional word separator already present")
        closer.tail = " " + (closer.tail or "")
    return root


def attach_citation_anchors(root, unit, lang):
    """Attach a witness note at its unique literal word, preserving all text."""
    citations = unit.get("citations", {}).get(lang, [])
    notes = root.findall(T + "standOff/" + T + "note")
    for number, citation in enumerate(citations):
        if not (after := citation.get("anchor_after")):
            continue
        needle = unicodedata.normalize("NFKD", after)
        matches = []
        for text in root.xpath(
            "./tei:text/tei:body//text()", namespaces={"tei": T[1:-1]}
        ):
            owner = text.getparent().getparent() if text.is_tail else text.getparent()
            if any(
                n.tag in {T + "note", T + "expan", T + "corr"}
                for n in (owner, *owner.iterancestors())
            ):
                continue
            value = str(text)
            offset = 0
            while (found := value.find(needle, offset)) >= 0:
                end = found + len(needle)
                offset = end
                neighbors = (
                    value[found - 1 : found] + value[end : end + 1]
                    if found
                    else value[end : end + 1]
                )
                if any(unicodedata.category(c)[0] in "LM" for c in neighbors):
                    continue
                matches.append(
                    (
                        text.getparent(),
                        "tail" if text.is_tail else "text",
                        found + len(needle),
                    )
                )
                offset = found + len(needle)
        if len(matches) != 1:
            raise ValueError("Citation anchor requires one exact source occurrence")
        identity = unit["stem"] + "_citation_" + str(number + 1)
        if root.xpath("//*[@xml:id=$identity]", identity=identity):
            raise ValueError("Duplicate citation anchor identity")
        if len(notes) != len(citations):
            raise ValueError("Citation records and emitted notes disagree")
        node, attribute, position = matches[0]
        anchor = etree.Element(T + "anchor")
        anchor.set(XML + "id", identity)
        _insert_at(node, attribute, position, position, anchor)
        notes[number].set("target", "#" + identity)
    return root


def source_witness(unit, lang):
    """Render responsive words separately from the service's speaker directions."""
    validate_page_resumptions(unit)
    if not unit.get("responsive"):
        return resume_source_pages(
            separate_conditional_words(
                attach_citation_anchors(plain_witness(unit, lang), unit, lang),
                unit.get("word_separators", {}).get(lang, []),
            ),
            unit.get("page_resumptions", {}).get(lang, []),
        )
    if any(c.get("anchor_after") for c in unit.get("citations", {}).get(lang, [])):
        raise ValueError("Literal citation anchors require non-responsive source units")
    root, body = witness_header(lang, PROJECTS[lang], unit["title"][lang], unit["urn"])
    if citations := unit.get("citations", {}).get(lang):
        notes = element(root, "standOff", type="notes")
        root.remove(notes)
        root.insert(list(root).index(root.find(T + "text")), notes)
        for citation in citations:
            note = element(notes, "note", type="commentary", target=citation["target"])
            note.set(XML + "lang", lang)
            text = citation["text"]
            if text.startswith("(") and text.endswith(")"):
                depth = 0
                for index, character in enumerate(text):
                    depth += (character == "(") - (character == ")")
                    if depth == 0:
                        if index == len(text) - 1:
                            text = text[1:-1]
                        break
            element(element(note, "p"), "seg", text, type="variant")
    section = element(body, "div", corresp=unit["urn"])
    group = element(section, "lg") if lang == "he" else section
    seen = {unit["urn"]}
    for segment in unit["languages"][lang]:
        (fragment,) = segment["fragments"]
        line = element(group, "l" if lang == "he" else "p")
        attributes = {
            "facs": page_image_url(IDENTIFIER, int(fragment["scan"][1:]) - 1, size=""),
            "ed": "1965",
        }
        if fragment.get("printed_page") is not None:
            attributes["n"] = fragment["printed_page"]
        reader = segment["responsive_parts"]["reader"]
        response = segment["responsive_parts"]["congregation"]
        if reader is None and response is None:
            raise ValueError("A responsive source fragment must contain printed words")
        if (
            " ".join(part for part in (reader, response) if part is not None).strip()
            != fragment["text"].strip()
        ):
            raise ValueError("Responsive parts do not reproduce the source fragment")
        if segment.get("abbreviation", {}).get("printed", response) != response:
            raise ValueError("Response abbreviation differs from its printed source")
        identities = (segment["corresp"], segment["response_corresp"])
        if identities[0] == identities[1] or any(
            identity in seen for identity in identities
        ):
            raise ValueError("Responsive range identities must be unique")
        seen.update(identities)
        if reader is not None:
            element(line, "milestone", unit="prayer-part", corresp=segment["corresp"])
            element(line, "pb", **attributes)
            words(element(line, "seg", type="prayer"), reader, lang)
            element(line, "milestone", unit="prayer-part")
        if response is not None:
            context = segment["response_corresp"]
            element(line, "milestone", unit="prayer-part", corresp=context)
            element(line, "pb", **attributes)
            span = element(line, "seg", type="prayer", source=unit["response_source"])
            words(span, " ", lang)
            if abbreviation := segment.get("abbreviation"):
                choice = element(span, "choice")
                element(choice, "abbr", abbreviation["printed"])
                words(element(choice, "expan"), abbreviation["expansion"], lang)
            else:
                words(span, response, lang)
            element(line, "milestone", unit="prayer-part")
    return root


def _source_reference_destination(target, lang):
    """Validate a documentary link and qualify its edition before any fragment."""
    if not isinstance(target, str) or not target or any(c.isspace() for c in target):
        raise ValueError("Source-reference target must be one nonempty URI")
    try:
        url = urlsplit(target)
        if url.scheme.lower() in ("http", "https"):
            if not url.netloc or not url.hostname:
                raise ValueError("Source-reference web URL requires an authority")
            # Accessing port also rejects malformed authority port numbers.
            _ = url.port
            return target
    except ValueError as error:
        raise ValueError("Invalid source-reference web URL") from error
    parsed = parse_urn(target)
    if (
        str(parsed) != target
        or parsed.type != "text"
        or COMPONENT_RE.fullmatch(parsed.namespace) is None
        or not parsed.path
        or any(COMPONENT_RE.fullmatch(part) is None for part in parsed.path)
        or (
            parsed.project is not None
            and re.fullmatch(r"[a-z0-9_]+(?:-[a-z0-9_]+)*", parsed.project) is None
        )
        or (
            parsed.fragment is not None
            and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.-]*", parsed.fragment) is None
        )
    ):
        raise ValueError("Source-reference target must be a well-formed text URN")
    return str(replace(parsed, project=parsed.project or PROJECTS[lang]))


def source_instruction(parent, instruction, lang):
    if lang not in instruction["witnesses"]:
        return
    note = element(parent, "note", type=instruction.get("type", "instruction"))
    note.set(XML + "lang", instruction["language"])
    if instruction.get("facs"):
        note.set("facs", instruction["facs"])
    if "references" in instruction:
        if any(
            key in instruction
            for key in (
                "reference",
                "reference_occurrence",
                "page_navigation",
                "source_pages",
                "abbreviations",
                "numbers",
                "uncertain_characters",
                "language_spans",
            )
        ):
            raise ValueError(
                "Multiple source references cannot overlap rubric interpretations"
            )
        references = instruction["references"]
        if not isinstance(references, list) or not references:
            raise ValueError(
                "Multiple source references require a nonempty ordered list"
            )
        remaining = instruction["text"]
        selected = []
        for reference in references:
            if (
                not isinstance(reference, dict)
                or not {"text", "target"}
                <= set(reference)
                <= {"text", "target", "language"}
                or not isinstance(reference["text"], str)
                or not reference["text"]
                or not isinstance(reference["target"], str)
                or not reference["target"]
                or (
                    "language" in reference
                    and (
                        not isinstance(reference["language"], str)
                        or reference["language"] not in {"he", "en"}
                    )
                )
                or remaining.count(reference["text"]) != 1
            ):
                raise ValueError(
                    "Source-reference span must occur exactly once in order"
                )
            before, _, remaining = remaining.partition(reference["text"])
            target = _source_reference_destination(reference["target"], lang)
            selected.append(
                (
                    before,
                    reference["text"],
                    target,
                    reference.get("language", instruction["language"]),
                )
            )
        if len({reference["text"] for reference in references}) != len(references):
            raise ValueError("Source-reference spans must be distinct")
        for name in ("resp", "corresp"):
            if instruction.get(name):
                note.set(name, instruction[name])
        for before, printed, target, language in selected:
            words(note, before, instruction["language"])
            if language == instruction["language"]:
                element(note, "ref", printed, target=target)
            else:
                reference = element(note, "ref", target=target)
                foreign = element(reference, "foreign")
                foreign.set(XML + "lang", language)
                words(foreign, printed, language)
        words(note, remaining, instruction["language"])
    elif navigation := instruction.get("page_navigation"):
        if any(
            instruction.get(key)
            for key in (
                "abbreviations",
                "numbers",
                "uncertain_characters",
                "source_pages",
            )
        ):
            raise ValueError(
                "Page-navigation conversion cannot overlap other rubric spans"
            )
        if instruction["text"].count(navigation["phrase"]) != 1:
            raise ValueError("Page-navigation phrase must occur exactly once")
        before, _, after = instruction["text"].partition(navigation["phrase"])
        language_spans = instruction.get("language_spans", [])
        for span in language_spans:
            if (
                instruction["text"].count(span["text"]) != 1
                or before.count(span["text"]) + after.count(span["text"]) != 1
            ):
                raise ValueError("Language span overlaps navigation or is ambiguous")

        def surrounding_words(text):
            rubric_words(
                note,
                {
                    "text": text,
                    "language_spans": [s for s in language_spans if s["text"] in text],
                },
                instruction["language"],
            )

        for name in ("resp", "corresp"):
            if instruction.get(name):
                note.set(name, instruction[name])
        surrounding_words(before)
        clause = element(
            note,
            "seg",
            type="optional-page-reference",
            resp="urn:x-opensiddur:contributor:opensiddur.org/codex",
        )
        navigation_language = navigation.get("language", instruction["language"])
        if navigation_language != instruction["language"]:
            clause.set(XML + "lang", navigation_language)
        words(clause, navigation["prefix"], navigation_language)
        element(
            clause,
            "ref",
            type="page",
            target=navigation["target"] + "@" + PROJECTS[lang],
        )
        words(clause, navigation.get("suffix", ""), navigation_language)
        surrounding_words(after)
    elif target := instruction.get("reference"):
        destination = instruction.get("reference_occurrence", target)
        # An unencoded destination may honestly link to its source scan.
        # Publication qualifiers select internal witnesses, not web resources.
        if not destination.lower().startswith(("https://", "http://")):
            destination += "@" + PROJECTS[lang]
        if instruction.get("resp"):
            note.set("resp", instruction["resp"])
        element(note, "ref", instruction["text"], target=destination)
    else:
        content = element(note, "p") if instruction.get("paragraph") else note
        if content is not note:
            content.set(XML + "lang", instruction["language"])
        rubric_words(content, instruction, instruction["language"])


def printing_conditions(unit):
    printings = unit.get("printed_occurrences")
    if not printings:
        return set()
    hebrew = {part["condition"] for part in printings.get("he", [])}
    for occurrences in printings.values():
        if any(
            not isinstance(part.get("text"), str)
            or not part["text"].strip()
            or not re.fullmatch(r"s[1-9][0-9]*", str(part.get("scan", "")))
            for part in occurrences
        ):
            raise ValueError("A printing requires source text and a physical scan")
        flags = [part["condition"] for part in occurrences]
        if len(flags) != len(set(flags)):
            raise ValueError("Printing choices must have distinct conditions")
        if not all(
            isinstance(flag, str)
            and flag.startswith("urn:x-opensiddur:condition:")
            and flag.split(":")[-1]
            for flag in flags
        ):
            raise ValueError("Printing choices require condition URNs")
        if len(hebrew) < 2:
            raise ValueError(
                "A printing choice requires evidenced other occurrences in Hebrew"
            )
        if not set(flags) <= hebrew:
            raise ValueError(
                "Translation printing conditions must match Hebrew evidence"
            )
    if any(not printings.get(lang) for lang in unit["languages"]):
        raise ValueError(
            "Each printed language needs its evidenced printing occurrences"
        )
    return hebrew


def validate_printing_selections(recipe):
    flags_by_unit = {}
    claimed = set()
    selected_in_service = set()
    units = {unit["stem"]: unit for unit in recipe["units"]}
    for unit in recipe["units"]:
        flags = printing_conditions(unit)
        if flags & claimed:
            raise ValueError("Printing conditions cannot be shared by distinct units")
        if flags:
            flags_by_unit[unit["stem"]] = flags
            claimed.update(flags)
    for item in recipe["order"]:
        if item.get("instructions_only"):
            if item.get("ranges") != [] or not item.get("instructions"):
                raise ValueError(
                    "An instructions-only item requires notes and no ranges"
                )
            if any(note.get("before_target") for note in item["instructions"]):
                raise ValueError("Instructions-only notes cannot name a text target")
            continue
        if "ranges" in item and not item["ranges"]:
            raise ValueError("An explicit service range list must contain a range")
        flags = flags_by_unit.get(item["key"])
        if not flags:
            continue
        selected = {}
        for declaration in item.get("declarations", []):
            if declaration["type"] == "opensiddur:variant":
                for flag, value in declaration["features"].items():
                    if flag in flags:
                        if flag in selected or type(value) is not bool:
                            raise ValueError(
                                "Printing selection requires one boolean per condition"
                            )
                        selected[flag] = value
        if selected.keys() != flags or sum(selected.values()) != 1:
            raise ValueError(
                "Printing call must declare all conditions and select exactly one"
            )
        chosen = next(flag for flag, value in selected.items() if value)
        selected_in_service.add(chosen)
        unit = units[item["key"]]
        for lang in unit["languages"]:
            if chosen not in {
                p["condition"] for p in unit["printed_occurrences"][lang]
            }:
                continue
            targets = [
                part["target"]
                for span in _target_ranges(item, unit, lang)
                for part in span.get("parts", [span])
                if lang in part.get("witnesses", span.get("witnesses", PROJECTS))
            ]
            if targets != [unit_urn(unit)]:
                raise ValueError(
                    "A selected printing requires its whole source transclusion"
                )
    if selected_in_service != claimed:
        raise ValueError("Every evidenced Hebrew printing needs its service occurrence")


def _validate_order(recipe):
    current = None
    seen = set()
    alignment_keys = set()
    for item in recipe["order"]:
        ranges = item.get("ranges", [])
        if item.get("align_parts"):
            if not ranges or any(not span.get("alignment_corresp") for span in ranges):
                raise ValueError("Part alignment requires aligned outer ranges")
            for span in ranges:
                expected = set(span.get("witnesses", PROJECTS))
                if (
                    not expected
                    or not span.get("parts")
                    or any(
                        set(part.get("witnesses", expected)) != expected
                        for part in span["parts"]
                    )
                ):
                    raise ValueError(
                        "Part alignment requires matching nonempty language witnesses"
                    )
                for index in range(1, len(span["parts"]) + 1):
                    key = span["alignment_corresp"] + f"/part_{index}"
                    if key in alignment_keys:
                        raise ValueError(
                            "Part alignment requires unique edition context identities"
                        )
                    alignment_keys.add(key)
        if any(span.get("alignment_corresp") for span in ranges):
            if not all(span.get("alignment_corresp") for span in ranges):
                raise ValueError("Alignment rows require all ranges to be aligned")
            expected = set(item.get("witnesses", PROJECTS))
            for span in ranges:
                if set(span.get("witnesses", PROJECTS)) != expected:
                    raise ValueError(
                        "Alignment rows require matching language witnesses"
                    )
        for span in ranges:
            if key := span.get("alignment_corresp"):
                if not key.startswith(ROOT_URN + "/") or key in alignment_keys:
                    raise ValueError(
                        "Alignment rows require unique edition context identities"
                    )
                alignment_keys.add(key)
        group = item.get("group")
        if item.get("condition_labels") and not item.get("conditions"):
            raise ValueError("A condition label requires its governing condition")
        if item.get("heading") and not group:
            raise ValueError("A group heading requires a group")
        if group != current:
            if group in seen:
                raise ValueError("Service groups must be contiguous")
            if group is not None:
                seen.add(group)
            current = group
        elif group is not None and item.get("heading"):
            raise ValueError("A heading belongs on the first item of its group")


def _target_ranges(item, unit, lang):
    for span in item.get("ranges", []):
        if lang not in unit["languages"] or lang not in span["witnesses"]:
            instructions = span.get("instructions", []) + span.get(
                "instructions_after", []
            )
            instructions += [
                instruction
                for part in span.get("parts", [])
                for field in ("instructions", "instructions_after")
                for instruction in part.get(field, [])
            ]
            if any(lang in instruction["witnesses"] for instruction in instructions):
                raise ValueError(
                    "An excluded source range would strand a printed direction"
                )
    if lang not in unit["languages"]:
        if any(lang in span["witnesses"] for span in item.get("ranges", [])):
            raise ValueError("A service range claims an absent source witness")
        targets = []
    elif "ranges" in item:
        targets = [span for span in item["ranges"] if lang in span["witnesses"]]
    else:
        targets = [
            {
                "target": item.get(
                    "documentary_target", unit.get("start", unit_urn(unit))
                )
            }
        ]
    included = []
    for span in targets:
        parts = span.get("parts", [{"target": span["target"]}])
        for part in parts:
            if lang not in part.get(
                "witnesses", span.get("witnesses", PROJECTS)
            ) and any(
                lang in instruction["witnesses"]
                for instruction in part.get("instructions", [])
            ):
                raise ValueError(
                    "An omitted source part would strand a printed direction"
                )
        if any(
            lang in part.get("witnesses", span.get("witnesses", PROJECTS))
            for part in parts
        ):
            included.append(span)
        elif span.get("alignment_corresp"):
            raise ValueError("An aligned row must emit content in every witness")
        elif any(
            lang in instruction["witnesses"]
            for key in ("instructions", "instructions_after")
            for instruction in span.get(key, [])
        ):
            raise ValueError("A source-free range would strand a printed direction")
    targets = included
    identities = {span["target"] for span in targets}
    for instruction in item.get("instructions", []):
        if (
            lang in instruction["witnesses"]
            and instruction.get("before_target")
            and instruction["before_target"] not in identities
        ):
            raise ValueError(
                "An instruction's before_target has no range in its witness"
            )
    continuous = lang in item.get("continuous_prose", [])
    poetry = lang in item.get("poetry_wrapper", [])
    if sum((continuous, poetry, bool(item.get("prose_range")))) > 1:
        raise ValueError("Conflicting service range layout flags")
    return targets


def condition_runs(order):
    """Keep one labelled scope around its adjacent unmarked continuations."""
    starts, ends = {}, {}
    index = 0
    while index < len(order):
        first = order[index]
        if not first.get("conditions"):
            index += 1
            continue
        last = index
        if (
            first.get("condition_labels") or first.get("merge_condition_continuations")
        ) and not first.get("marked"):
            while last + 1 < len(order):
                following = order[last + 1]
                if (
                    any(
                        instruction.get("source_placement") == "after"
                        for instruction in order[last].get("junction_instructions", [])
                    )
                    or any(
                        instruction.get("source_placement") != "after"
                        for instruction in following.get("junction_instructions", [])
                    )
                    or following.get("conditions") != first["conditions"]
                    or following.get("group") != first.get("group")
                    or following.get("marked")
                    or following.get("condition_labels")
                    or following.get("heading")
                ):
                    break
                last += 1
        starts[index] = index
        ends[last] = index
        index = last + 1
    return starts, ends


def conditional_scope_prefix(service_urn):
    """Use the same branch identity for rendering and adjacent directions."""
    return (
        "daytime_continuation"
        if service_urn == SERVICE_URN
        else "daytime_" + service_urn.rsplit("/", 1)[-1].rsplit(":", 1)[-1]
    )


def prune_empty_service_divisions(root):
    """Remove structural padding, retaining page events and scope boundaries."""
    body = root.find(T + "text/" + T + "body")
    if body is None:
        return root
    for division in reversed(list(body.iter(T + "div"))):
        if (
            division.getparent() is body
            or len(division)
            or (division.text or "").strip()
            or division.get("facs")
        ):
            continue
        parent, previous = division.getparent(), division.getprevious()
        if division.tail:
            if previous is None:
                parent.text = (parent.text or "") + division.tail
            else:
                previous.tail = (previous.tail or "") + division.tail
        parent.remove(division)
    return root


def service_has_content(root):
    """A language witness exists through words, calls or actual source context."""
    body = root.find(T + "text/" + T + "body")
    if body is None:
        return False
    return bool(
        root.xpath(
            "./tei:standOff | ./tei:text/tei:front/* | ./tei:text/tei:back/*",
            namespaces={"tei": T[1:-1]},
        )
        or body.xpath(
            ".//j:transclude | .//tei:head | .//tei:note | .//tei:pb | .//tei:anchor | .//tei:milestone[@corresp or @n] | .//*[@facs]",
            namespaces={"tei": T[1:-1], "j": "http://jewishliturgy.org/ns/jlptei/2"},
        )
        or any(
            str(text).strip()
            for text in body.xpath(
                ".//text()[not(ancestor::tei:fs)]", namespaces={"tei": T[1:-1]}
            )
        )
    )


def service_is_empty_skeleton(root):
    """Deletion is restricted to generated structural/configuration padding."""
    if service_has_content(root):
        return False
    body = root.find(T + "text/" + T + "body")
    if body is None or len(body) != 1 or body[0].tag != T + "div":
        return False
    allowed = {
        T + name
        for name in ("body", "div", "fs", "f", "string", "symbol", "binary", "numeric")
    }
    allowed |= {
        "{http://jewishliturgy.org/ns/jlptei/2}" + name
        for name in (
            "conditional",
            "endConditional",
            "declare",
            "endDeclare",
            "all",
            "any",
            "none",
            "one",
        )
    }
    for node in body.iter():
        if node.tag not in allowed:
            return False
        if node.tag == T + "div":
            # The structural root itself is expected; independently addressable
            # descendants or source/semantic attributes are not empty padding.
            permitted = {"corresp"} if node.getparent() is body else set()
            if set(node.attrib) - permitted:
                return False
    return True


def require_service_content(root):
    if not service_has_content(root):
        raise ValueError(
            "Absent language service requires counterpart-aware publishing"
        )
    return root


_complete_replay = ContextVar("daytime_private_complete_replay", default=False)


def complete_replay_active():
    """Whether a stage is running inside the atomic full-book reconstruction."""
    return _complete_replay.get()


@contextmanager
def private_complete_replay():
    """Permit intermediate reconstruction only inside an atomic complete build."""
    token = _complete_replay.set(True)
    try:
        yield
    finally:
        _complete_replay.reset(token)


def reviewed_following_witnesses(recipe, services, project_directory):
    """Require complete installed tails according to recipe witnesses, not survivors."""
    from .musaf_continuation import check_service_provider, service_document

    result = {}
    for phase, (urn, stem) in services.items():
        selected = service_recipe(recipe, phase)
        witnesses = []
        for lang, project in PROJECTS.items():
            expected = service_has_content(
                service_document(selected, lang, service_urn=urn)
            )
            path = project_directory / project / (stem + ".xml")
            if expected:
                witnesses.append(lang)
                if _complete_replay.get():
                    continue
                if not path.is_file():
                    raise ValueError(
                        "Reviewed following service provider is missing: " + str(path)
                    )
                provider = etree.parse(str(path)).getroot()
                check_service_provider(provider, lang, urn)
                if not service_has_content(provider):
                    raise ValueError(
                        "Reviewed following service provider has no content: "
                        + str(path)
                    )
            elif path.exists() and not _complete_replay.get():
                provider = etree.parse(str(path)).getroot()
                check_service_provider(provider, lang, urn)
                if not service_is_empty_skeleton(provider):
                    raise ValueError(
                        "Unexpected following language service has source content: "
                        + str(path)
                    )
        result[urn] = witnesses
    if _complete_replay.get():
        return result
    by_urn = {urn: stem for urn, stem in services.values()}
    for lang, project in PROJECTS.items():
        index = project_directory / project / "index.xml"
        if not index.exists():
            if any(lang in witnesses for witnesses in result.values()):
                raise ValueError(
                    "Installed following services require their index provider"
                )
            continue
        index_root = etree.parse(str(index))
        calls = list(
            index_root.iter("{http://jewishliturgy.org/ns/jlptei/2}transclude")
        )
        expected = [
            urn + "@" + project
            for urn, witnesses in result.items()
            if lang in witnesses
        ]
        actual = [
            call.get("target")
            for call in calls
            if call.get("target", "").partition("@")[0] in by_urn
        ]
        if actual != expected or (
            expected
            and [call.get("target") for call in calls[-len(expected) :]] != expected
        ):
            raise ValueError(
                "Installed following services require their complete ordered index tail"
            )
        for call in calls:
            urn = call.get("target", "").partition("@")[0]
            if urn not in by_urn:
                continue
            if (
                call.get("target") != urn + "@" + project
                or call.get("targetEnd") is not None
                or call.get("type", "external") != "external"
                or call.getparent().tag != T + "div"
                or call.getparent().getparent().tag != T + "body"
            ):
                raise ValueError(
                    "Installed following call must select its exact owned whole-service provider"
                )
            path = project_directory / project / (by_urn[urn] + ".xml")
            if not path.is_file():
                raise ValueError(
                    "Installed following service provider is missing: " + str(path)
                )
            check_service_provider(etree.parse(str(path)).getroot(), lang, urn)
    return result


def service_document(recipe, lang, *, service_urn=SERVICE_URN):
    return prune_empty_service_divisions(
        _service_document(recipe, lang, service_urn=service_urn)
    )


def _service_document(recipe, lang, *, service_urn=SERVICE_URN):
    """Keep place-specific directions and choices around reusable source calls."""
    _validate_order(recipe)
    validate_printing_selections(recipe)
    units = {unit["stem"]: unit for unit in recipe["units"]}
    if len(units) != len(recipe["units"]):
        raise ValueError("Duplicate continuation source filename")
    root, body = witness_header(
        lang, PROJECTS[lang], recipe["title"][lang], service_urn
    )
    section = element(body, "div", corresp=service_urn)
    scope_prefix = conditional_scope_prefix(service_urn)
    groups = {}
    scope_starts, scope_ends = condition_runs(recipe["order"])
    for number, item in enumerate(recipe["order"]):
        caller = section
        if group := item.get("group"):
            if group not in groups:
                groups[group] = element(section, "div", corresp=group)
                if heading := item.get("heading", {}).get(lang):
                    attributes = (
                        {"resp": item["heading_resp"]}
                        if item.get("heading_resp")
                        else {}
                    )
                    # Close this shared heading row before either language's
                    # opening rubric; the enclosing group still owns all words.
                    heading_alignment = item.get("heading_alignment_corresp")
                    if heading_alignment:
                        element(
                            groups[group],
                            "milestone",
                            unit="heading",
                            corresp=heading_alignment,
                        )
                    element(groups[group], "head", heading, **attributes)
                    if heading_alignment:
                        element(groups[group], "milestone", unit="heading")
                        # A bare end marker bounds reference lookup but is not
                        # a shared parallel split point. Put all titled content
                        # in its own bounded, paired division so both headings
                        # precede either language's opening preface on mobile.
                        groups[group] = element(
                            groups[group], "div", corresp=group + "/content"
                        )
            caller = groups[group]
        caller = element(caller, "div")
        conditions = item.get("conditions", [])
        if number in scope_starts:
            marker = element(
                caller.getparent(),
                "j:conditional",
                **({"type": "marked"} if item.get("marked") else {}),
            )
            caller.addprevious(marker)
            marker.set(XML + "id", f"{scope_prefix}_{number}")
            labels = etree.Element("labels")
            for label in item.get("condition_labels", []):
                if label.get("type", "instruction") != "instruction":
                    raise ValueError(
                        "Condition labels must be instructions, not descriptions"
                    )
                source_instruction(labels, label, lang)
            if len(labels) == 1:
                marker.append(labels[0])
            elif len(labels) > 1:
                combined = element(marker, "note", type="instruction")
                combined.set(XML + "lang", lang)
                for label in labels:
                    paragraph = element(combined, "p", label.text)
                    paragraph.attrib.update(
                        {
                            key: value
                            for key, value in label.attrib.items()
                            if key != "type"
                        }
                    )
                    for child in list(label):
                        paragraph.append(child)
            feature_structures(element(marker, "j:all"), conditions)
        declaration_id = None
        if item.get("declarations"):
            declaration_id = f"{scope_prefix}_wording_{number}"
            declaration = element(caller, "j:declare")
            declaration.set(XML + "id", declaration_id)
            feature_structures(declaration, item["declarations"])
        for instruction in item.get("instructions", []):
            if not instruction.get("before_target"):
                source_instruction(caller, instruction, lang)
        unit = units[item["key"]]
        targets = _target_ranges(item, unit, lang)
        if targets:
            flow = (
                element(caller, "p")
                if lang in item.get("continuous_prose", [])
                else caller
            )
            line_group = (
                element(flow, "lg") if lang in item.get("poetry_wrapper", []) else None
            )
            for span in targets:
                target = span["target"]
                destination = (
                    element(line_group, "l")
                    if line_group is not None
                    else element(flow, "p")
                    if item.get("prose_range")
                    or (
                        flow.tag == T + "div"
                        and any(part.get("role") for part in span.get("parts", []))
                    )
                    else flow
                )
                if alignment := span.get("alignment_corresp"):
                    element(destination, "milestone", unit="stanza", corresp=alignment)
                for instruction in item.get("instructions", []):
                    if instruction.get("before_target") == target:
                        source_instruction(destination, instruction, lang)
                for instruction in span.get("instructions", []):
                    source_instruction(destination, instruction, lang)
                parts = span.get("parts", [{"target": target}])
                for part_number, part in enumerate(parts, 1):
                    if lang not in part.get(
                        "witnesses", span.get("witnesses", PROJECTS)
                    ):
                        continue
                    if item.get("align_parts"):
                        if not span.get("alignment_corresp"):
                            raise ValueError(
                                "Part alignment requires an aligned outer range"
                            )
                        element(
                            destination,
                            "milestone",
                            unit="prayer-part",
                            corresp=span["alignment_corresp"] + f"/part_{part_number}",
                        )
                    for instruction in part.get("instructions", []):
                        source_instruction(destination, instruction, lang)
                    placement = (
                        element(destination, "seg", ana=part["role"])
                        if part.get("role")
                        else destination
                    )
                    element(
                        placement,
                        "j:transclude",
                        type="external",
                        target=part["target"] + "@" + PROJECTS[lang],
                    )
                if item.get("align_parts"):
                    element(destination, "milestone", unit="prayer-part")
                for instruction in span.get("instructions_after", []):
                    source_instruction(destination, instruction, lang)
            if any(span.get("alignment_corresp") for span in targets):
                element(flow, "milestone", unit="stanza")
        for instruction in item.get("instructions_after", []):
            source_instruction(caller, instruction, lang)
        if declaration_id is not None:
            element(caller, "j:endDeclare", target="#" + declaration_id)
        if number in scope_ends:
            element(
                caller.getparent(),
                "j:endConditional",
                target=f"#{scope_prefix}_{scope_ends[number]}",
            )
    return root


def validate_documentary_recipe(recipe, sources):
    """Check language pairings and actual emitted identities before any write."""
    validate_printing_selections(recipe)
    owners = {}
    known = {}
    for (lang, stem), root in sources.items():
        identities = []
        for node in root.iter():
            identities.extend(
                identity
                for identity in node.get("corresp", "").split()
                if identity.startswith("urn:x-opensiddur:text:")
            )
        known[(lang, stem)] = set(identities)
        for identity in identities:
            key = (lang, identity)
            if key in owners:
                raise ValueError("Duplicate source identity: " + identity)
            owners[key] = stem
    for (lang, stem), root in sources.items():
        for note in root.findall(T + "standOff/" + T + "note"):
            for target in (
                note.get("target", "") + " " + note.get("targetEnd", "")
            ).split():
                local = target.startswith("#") and bool(
                    root.xpath("//*[@xml:id=$identity]", identity=target[1:])
                )
                identity, project = split_project(target)
                same_source = project is None or project == PROJECTS[lang]
                if not local and not (same_source and identity in known[(lang, stem)]):
                    raise ValueError(
                        "A source note targets an absent source identity: " + target
                    )
    for unit in recipe["units"]:
        validate_page_resumptions(unit)
        if unit.get("responsive"):
            hebrew = {
                segment["corresp"]: segment["response_corresp"]
                for segment in unit["languages"]["he"]
            }
            for segments in unit["languages"].values():
                for segment in segments:
                    if hebrew.get(segment["corresp"]) != segment["response_corresp"]:
                        raise ValueError(
                            "Responsive translation does not match its Hebrew identity"
                        )
    units = {unit["stem"]: unit for unit in recipe["units"]}
    for item in recipe["order"]:
        unit = units[item["key"]]
        for lang in PROJECTS:
            available = known.get((lang, item["key"]), set())
            _target_ranges(item, unit, lang)
            ranges = (
                [span for span in item["ranges"] if lang in span["witnesses"]]
                if "ranges" in item
                else _target_ranges(item, unit, lang)
            )
            for span in ranges:
                parts = span.get("parts", [{"target": span["target"]}])
                for part in parts:
                    included = lang in part.get(
                        "witnesses", span.get("witnesses", PROJECTS)
                    )
                    exists = part["target"] in available
                    if included and not exists:
                        raise ValueError(
                            "Service target is absent from its source witness: "
                            + part["target"]
                        )
                    if (
                        not included
                        and exists
                        and not part.get("omission_by_language", {}).get(lang)
                    ):
                        raise ValueError(
                            "Service part silently omits printed source words"
                        )
            for span in item.get("ranges", []):
                if lang in unit["languages"] and lang not in span["witnesses"]:
                    targets = [
                        part["target"]
                        for part in span.get("parts", [{"target": span["target"]}])
                    ]
                    if any(target in available for target in targets) and not span.get(
                        "omission_by_language", {}
                    ).get(lang):
                        raise ValueError(
                            "Service range silently omits printed source words"
                        )

    for unit in recipe["units"]:
        if not unit.get("responsive"):
            continue
        for lang in unit["languages"]:
            root = sources[(lang, unit["stem"])]
            expected = [
                node.get("corresp")
                for node in root.iter(T + "milestone")
                if node.get("corresp")
            ]
            called, omitted = [], set()
            for item in recipe["order"]:
                if item["key"] != unit["stem"]:
                    continue
                spans = item.get(
                    "ranges",
                    [
                        {
                            "target": item.get(
                                "documentary_target", unit.get("start", unit_urn(unit))
                            ),
                            "witnesses": list(unit["languages"]),
                        }
                    ],
                )
                for span in spans:
                    for part in span.get("parts", [{"target": span["target"]}]):
                        included = lang in span.get(
                            "witnesses", PROJECTS
                        ) and lang in part.get(
                            "witnesses", span.get("witnesses", PROJECTS)
                        )
                        if included:
                            called.append(part["target"])
                        elif part.get("omission_by_language", {}).get(lang) or span.get(
                            "omission_by_language", {}
                        ).get(lang):
                            omitted.add(part["target"])
            if called != [unit["urn"]] and called != [
                identity for identity in expected if identity not in omitted
            ]:
                raise ValueError(
                    "Responsive service ranges omit or reorder printed words"
                )


def current_recipe(batch, *, literal_source=None):
    """Read current transcription, or the two early batches' separate layout.

    Historical approval receipts are QA evidence, never build dependencies.
    The source transcription is authoritative for later batches whose recipe
    duplicated it; the early morning/Pesuqei recipes separately describe layout.
    """
    if literal_source is None:
        literal_source = batch.name not in {
            "morning_s5_s25",
            "pesuqei_s26_s57",
            "musaf_close_minchah_s486_s541",
            "minchah_repetition_s542_s601",
            "minchah_close_neilah_s602_s659",
            "neilah_close_evening_appendices_s660_s703",
        }
    name = "resolved.json" if literal_source else "encoding_recipe.json"
    recipe = json.loads((batch / name).read_text(encoding="utf-8"))
    if not isinstance(recipe, dict) or not isinstance(recipe.get("units"), list):
        raise ValueError("Source recipe requires a units list")
    return recipe


def validate_batch_isolation(recipe, batch, project_directory, sources):
    """Keep earlier and later providers separate during a complete daytime rebuild.

    A full build briefly regenerates the earlier sources before it reinstalls the
    later printing choices. Run the book build through completion to regenerate
    a consolidated edition; an earlier stage alone does not restore later services.
    """
    spellings = load_spellings()
    reserved = {}
    for other in batch.parent.glob("*/encoding_recipe.json"):
        if other.parent == batch:
            continue
        previous = current_recipe(other.parent)
        for unit in (
            previous.get("units", [])
            + previous.get("canonical_wrappers", [])
            + previous.get("canonical_verse_projections", [])
        ):
            reserved[respell(unit["stem"], spellings)] = other.parent.name
    for unit in (
        recipe["units"]
        + recipe.get("canonical_wrappers", [])
        + recipe.get("canonical_verse_projections", [])
    ):
        if respell(unit["stem"], spellings) in reserved:
            raise ValueError(
                "Source filename belongs to another batch: " + unit["stem"]
            )
    canonical = (
        "urn:x-opensiddur:text:prayer:",
        "urn:x-opensiddur:text:poem:",
        "urn:x-opensiddur:text:bible:",
        "urn:x-opensiddur:text:mishnah:",
        "urn:x-opensiddur:text:talmud:",
        "urn:x-opensiddur:text:metsudah:",
    )
    restored_printings = None
    for lang, project in PROJECTS.items():
        current = {
            respell(stem, spellings) for language, stem in sources if language == lang
        }
        providers = {}
        for (language, stem), root in sources.items():
            if language != lang:
                continue
            for node in root.iter():
                for identity in node.get("corresp", "").split():
                    if not identity.startswith(canonical):
                        continue
                    identity = respell_urns(identity, spellings)
                    if identity in providers and providers[identity] != stem:
                        raise ValueError(
                            "Canonical source identity has multiple batch providers: "
                            + identity
                        )
                    providers[identity] = stem
        proposed = set(providers)
        for path in (project_directory / project).glob("*.xml"):
            if path.stem in current:
                continue
            root = etree.parse(str(path)).getroot()
            for node in root.iter():
                for identity in node.get("corresp", "").split():
                    if identity in proposed:
                        if restored_printings is None:
                            from .repetition_before_selichot import (
                                verified_initial_printings,
                            )

                            restored_printings = verified_initial_printings(
                                batch.parent.parent, project_directory, sources
                            )
                        if path in restored_printings:
                            continue
                        raise ValueError(
                            "Canonical source identity already exists: " + identity
                        )


def validate_amended_batch_isolation(recipe, batch, project_directory, documents):
    """Check providers introduced by amendments as well as the literal sources."""
    spellings = load_spellings()
    stems = {
        respell(unit["stem"], spellings)
        for collection in ("units", "canonical_wrappers", "canonical_verse_projections")
        for unit in recipe.get(collection, [])
    }
    languages = {project: lang for lang, project in PROJECTS.items()}
    sources = {
        (languages[path.parent.name], path.stem): root
        for path, root in documents
        if path.parent.name in languages and respell(path.stem, spellings) in stems
    }
    validate_batch_isolation(recipe, batch, project_directory, sources)


def append_sequence(root, lang, *, service_urn=SERVICE_URN, after=None):
    root = deepcopy(root)
    parents = root.xpath(
        './/tei:div[@xml:id="morning_blessings"]',
        namespaces={"tei": T[1:-1], "xml": XML[1:-1]},
    )
    if len(parents) != 1:
        raise ValueError("Require the unique documentary Shacharit container")
    target = service_urn + "@" + PROJECTS[lang]
    if any(node.get("target") == target for node in root.iter()):
        raise ValueError("Daytime continuation already appended")
    if after is not None:
        calls = list(
            parents[0].iter("{http://jewishliturgy.org/ns/jlptei/2}transclude")
        )
        previous = after + "@" + PROJECTS[lang]
        if not calls or calls[-1].get("target") != previous:
            raise ValueError("Previous daytime installment must be present and last")
    element(parents[0], "j:transclude", type="external", target=target)
    return root


def rendered_sources(recipe, project_directory, renderer):
    """Render source documents and apply every correction at its production path."""
    documents = []
    sources = {}
    for unit in recipe["units"]:
        for lang in unit["languages"]:
            key = (lang, unit["stem"])
            if key in sources:
                raise ValueError("Duplicate source filename")
            root = renderer(unit, lang)
            sources[key] = root
            documents.append(
                (
                    project_directory / PROJECTS[lang] / (unit["stem"] + ".xml"),
                    root,
                )
            )
    apply_corrections(
        {str(path.relative_to(project_directory)): root for path, root in documents},
        recipe.get("corrections", []),
    )
    return documents, sources


def literal_speaker_captions(documents):
    """Keep this batch's printed captions local rather than substitutable roles."""
    from .shacharit_close import NS

    for _, root in documents:
        for note in root.xpath(
            "//tei:note[@type='description'][@corresp]", namespaces=NS
        ):
            identities = [
                identity
                for identity in note.get("corresp").split()
                if not identity.startswith("urn:x-opensiddur:instruction:role/")
            ]
            if identities:
                note.set("corresp", " ".join(identities))
            else:
                note.attrib.pop("corresp")
    return documents


def append_service(root, lang, expected_root, target, *, following_targets=()):
    """Append one edition-qualified call, preserving existing words and scope."""
    from .musaf_continuation import check_service_provider
    from .shacharit_close import NS

    check_service_provider(root, lang, expected_root)
    from opensiddur.importer.scan.authoring import normalized_xml

    root = etree.fromstring(normalized_xml(deepcopy(root)).encode("utf-8"))
    section = root.find(T + "text/" + T + "body/" + T + "div")
    if section is None or section.get("corresp") != expected_root:
        raise ValueError("Service append requires its exact structural provider")
    destination = target + "@" + PROJECTS[lang]
    structural_targets = {target, *following_targets}
    for call in section.iter("{" + NS["j"] + "}transclude"):
        selected = call.get("target", "")
        identity = selected.partition("@")[0]
        if identity in structural_targets and call.get("targetEnd") is not None:
            raise ValueError("Appended service must have whole-service scope")
        if (
            identity in structural_targets
            and selected != identity + "@" + PROJECTS[lang]
        ):
            raise ValueError(
                "Appended service must occur exactly once at the end with its own edition"
            )
    calls = root.xpath(
        ".//j:transclude[@target=$target]", namespaces=NS, target=destination
    )
    if calls:
        if len(calls) != 1 or calls[0].getparent() is not section:
            raise ValueError("Appended service must occur exactly once at the end")
        following = list(section)[section.index(calls[0]) + 1 :]
        retained_following = [
            node
            for node in section.iter("{" + NS["j"] + "}transclude")
            if node.get("target", "").partition("@")[0] in following_targets
        ]
        expected = [urn + "@" + PROJECTS[lang] for urn in following_targets]
        actual = [node.get("target") for node in following]
        if (
            calls[0].get("type", "external") != "external"
            or retained_following != following
            or any(
                node.tag != "{" + NS["j"] + "}transclude"
                or node.get("type", "external") != "external"
                for node in following
            )
            or actual not in ([], expected)
            or len(expected) != len(set(expected))
            or destination in expected
        ):
            raise ValueError("Appended service must occur exactly once at the end")
        return root
    if any(
        node.get("target") in {urn + "@" + PROJECTS[lang] for urn in following_targets}
        for node in section.iter("{" + NS["j"] + "}transclude")
    ):
        raise ValueError(
            "Cannot append an earlier service after a retained later service"
        )
    etree.SubElement(
        section, "{" + NS["j"] + "}transclude", target=destination, type="external"
    )
    return root


def remove_absent_service_call(root, lang, expected_root, target):
    """Remove an owned empty counterpart call without touching other services."""
    from .musaf_continuation import check_service_provider

    check_service_provider(root, lang, expected_root)
    result = deepcopy(root)
    section = result.find(T + "text/" + T + "body/" + T + "div")
    calls = [
        node
        for node in section.iter("{http://jewishliturgy.org/ns/jlptei/2}transclude")
        if node.get("target", "").partition("@")[0] == target
    ]
    if len(calls) > 1:
        raise ValueError("Absent counterpart has duplicate structural calls")
    for call in calls:
        if (
            call.getparent() is not section
            or call.get("target") != target + "@" + PROJECTS[lang]
            or call.get("targetEnd") is not None
            or call.get("type", "external") != "external"
        ):
            raise ValueError(
                "Absent counterpart requires its exact owned whole-service call"
            )
        previous = call.getprevious()
        if call.tail:
            if previous is None:
                section.text = (section.text or "") + call.tail
            else:
                previous.tail = (previous.tail or "") + call.tail
        section.remove(call)
    return result


def load_documentary_recipe(
    batch, *, extra_fields=(), label="Documentary continuation"
):
    """Read authoring data; historical review status and hashes are not build gates."""
    recipe = json.loads((batch / "encoding_recipe.json").read_text(encoding="utf-8"))
    allowed = {
        "status",
        "scope",
        "title",
        "title_resp",
        "units",
        "order",
        "corrections",
        "inputs",
        "guidelines",
        "source_model",
        "source_span_ledger",
        "identity_evidence",
        "authoring_notes",
    } | set(extra_fields)
    if set(recipe) - allowed:
        raise ValueError(
            "Unsupported "
            + label
            + " recipe fields: "
            + ", ".join(sorted(set(recipe) - allowed))
        )
    documentary_units(recipe, label=label)
    return recipe


def documentary_units(recipe, *, label="Documentary continuation"):
    """Read one unambiguous source filename for every authoring unit."""
    source_units = recipe.get("units")
    if not isinstance(source_units, list) or any(
        not isinstance(unit, dict)
        or not isinstance(unit.get("stem"), str)
        or not unit["stem"].strip()
        for unit in source_units
    ):
        raise ValueError(label + " requires named source units")
    units = {unit["stem"]: unit for unit in source_units}
    if len(units) != len(source_units):
        raise ValueError("Duplicate source filename in " + label + " recipe")
    return units


def validate_service_groups(recipe, services, *, label="Documentary services"):
    """Require complete, consecutive service groups in their declared order."""
    titles = recipe.get("service_titles", {})
    if (
        not isinstance(titles, dict)
        or set(titles) != set(services)
        or any(
            not isinstance(title, dict)
            or set(title) != set(PROJECTS)
            or any(
                not isinstance(value, str) or not value.strip()
                for value in title.values()
            )
            for title in titles.values()
        )
    ):
        raise ValueError(label + " requires a title in each language for every service")
    units = documentary_units(recipe, label=label)
    if not isinstance(recipe.get("order"), list):
        raise ValueError(label + " requires an ordered service list")
    phases = {}
    sequence = []
    for item in recipe["order"]:
        if (
            not isinstance(item, dict)
            or not isinstance(item.get("service"), str)
            or not item["service"].strip()
        ):
            raise ValueError(label + " order item requires a service")
        if not isinstance(item.get("key"), str) or not item["key"].strip():
            raise ValueError(label + " order item requires a source key")
        phase = item["service"]
        if phase not in services or item["key"] not in units:
            raise ValueError("Unknown service or source in " + label + " order")
        if phases.setdefault(item["key"], phase) != phase:
            raise ValueError("A documentary source occurrence belongs to one service")
        if not sequence or sequence[-1] != phase:
            sequence.append(phase)
    if set(phases) != set(units) or set(phases.values()) != set(services):
        raise ValueError(label + " must account for every source in every service")
    if sequence != list(services):
        raise ValueError(label + " services must follow their declared order")


def service_recipe(recipe, phase):
    """Select a structural service without changing source or recitation order."""
    selected = deepcopy(recipe)
    selected["title"] = selected["service_titles"][phase]
    selected["order"] = [item for item in selected["order"] if item["service"] == phase]
    stems = {item["key"] for item in selected["order"]}
    selected["units"] = [unit for unit in selected["units"] if unit["stem"] in stems]
    return selected


def documentary_grouped_documents(
    recipe,
    batch,
    project_directory,
    *,
    services,
    predecessors,
    source_root,
    preserve_services=None,
    following_services=None,
    following_witnesses=None,
    obsolete_paths=None,
    label="Documentary services",
):
    """Render a batch spanning service boundaries through one shared pipeline."""
    from .musaf_continuation import (
        documentary_rows,
        documentary_views,
        service_document,
        source_witness,
    )
    from .musaf_selichot import tighten_variant_punctuation

    validate_service_groups(recipe, services, label=label)
    if set(predecessors) != set(services):
        raise ValueError(label + " requires one predecessor for each service")
    preserve_services = preserve_services or {}
    following_services = following_services or {}
    following_witnesses = following_witnesses or {}
    if set(following_services) - set(services):
        raise ValueError("Unknown following service configuration")
    if set(preserve_services) - set(services):
        raise ValueError("Unknown service preservation callback")
    documents, sources = rendered_sources(recipe, project_directory, source_witness)
    for root in sources.values():
        tighten_variant_punctuation(root)
    if recipe.get("canonical_wrappers") or recipe.get("canonical_verse_projections"):
        from .selichot_opening import canonical_documents

        documents = canonical_documents(documents, recipe, project_directory)
    validate_documentary_recipe(recipe, sources)
    validate_batch_isolation(recipe, batch, project_directory, sources)
    previous_documents = {}
    service_roots = {}
    for phase, (urn, _stem) in services.items():
        selected = service_recipe(recipe, phase)
        for unit in selected["units"]:
            unit["documentary_preserve_source_rows"] = True
        views_recipe, views = documentary_views(selected, sources)
        row_documents, rows, order, _ = documentary_rows(
            views_recipe, views, project_directory, service_urn=urn
        )
        documents.extend(row_documents)
        validate_documentary_recipe(order, {**sources, **rows})
        for lang in PROJECTS:
            root = service_document(order, lang, service_urn=urn)
            if preserve := preserve_services.get(phase):
                body = root.find(T + "text/" + T + "body")
                if body.find(T + "div") is None:
                    element(body, "div", corresp=urn)
                root = preserve(root, lang, source_root, project_directory)
            service_roots[(phase, lang)] = prune_empty_service_divisions(root)
    available = {
        key for key, root in service_roots.items() if service_has_content(root)
    }
    from .musaf_continuation import check_service_provider

    for phase, (urn, stem) in services.items():
        for lang, project in PROJECTS.items():
            directory = project_directory / project
            provider = directory / (stem + ".xml")
            if (phase, lang) in available:
                documents.append((provider, service_roots[(phase, lang)]))
            elif provider.exists():
                existing = etree.parse(str(provider)).getroot()
                check_service_provider(existing, lang, urn)
                if not service_is_empty_skeleton(existing):
                    raise ValueError(
                        "Cannot remove an existing nonempty language service: "
                        + str(provider)
                    )
                if obsolete_paths is None:
                    raise ValueError(
                        "Empty counterpart removal requires an obsolete-path accumulator"
                    )
                obsolete_paths.append(provider)
            previous_urn, previous_stem = predecessors[phase]
            path = directory / (previous_stem + ".xml")
            if path not in previous_documents:
                if not path.is_file():
                    if (phase, lang) not in available:
                        continue
                    raise ValueError(
                        "Missing preceding structural provider: " + str(path)
                    )
                previous = etree.parse(str(path)).getroot()
                # Remove every missing language service from this predecessor
                # before checking the retained following-service sequence.
                for absent_phase, (expected, parent_stem) in predecessors.items():
                    if (
                        parent_stem == previous_stem
                        and (absent_phase, lang) not in available
                    ):
                        previous = remove_absent_service_call(
                            previous, lang, expected, services[absent_phase][0]
                        )
                previous_documents[path] = previous
            if (phase, lang) in available:
                installed = {
                    call.get("target", "").partition("@")[0]
                    for call in previous_documents[path].iter(
                        "{http://jewishliturgy.org/ns/jlptei/2}transclude"
                    )
                }
                grouped_targets = {value[0]: key for key, value in services.items()}
                following = [
                    target
                    for target in following_services.get(phase, ())
                    if (
                        target in grouped_targets
                        and (grouped_targets[target], lang) in available
                    )
                    or (
                        target not in grouped_targets
                        and (
                            (
                                lang in following_witnesses[target]
                                if target in following_witnesses
                                else target in installed
                            )
                            or (
                                target not in following_witnesses
                                and any(
                                    service_has_content(existing)
                                    and existing.xpath(
                                        "./tei:text/tei:body/tei:div[@corresp=$target]",
                                        namespaces={"tei": T[1:-1]},
                                        target=target,
                                    )
                                    for existing in (
                                        etree.parse(str(path)).getroot()
                                        for path in directory.glob("*.xml")
                                    )
                                )
                            )
                        )
                    )
                ]
                previous_documents[path] = append_service(
                    previous_documents[path],
                    lang,
                    previous_urn,
                    urn,
                    following_targets=following,
                )
    documents = normalize_document_names(
        literal_speaker_captions(documents) + list(previous_documents.items())
    )
    if recipe.get("canonical_wrappers") or recipe.get("canonical_verse_projections"):
        validate_amended_batch_isolation(recipe, batch, project_directory, documents)
    structural = {stem: urn for urn, stem in services.values()}
    spellings = load_spellings()
    structural.update(
        {
            respell(wrapper["stem"], spellings): respell_urns(wrapper["urn"], spellings)
            for wrapper in recipe.get("canonical_wrappers", [])
        }
    )
    structural.update({stem: urn for urn, stem in predecessors.values()})
    validate_documentary_destinations(documents, structural, label=label)
    return documents


def validate_documentary_destinations(
    documents, structural, *, label="Documentary continuation"
):
    """Reject foreign providers and duplicate paths before any output is written."""
    from .musaf_continuation import check_service_provider
    from .musaf_opening import validate_destinations

    paths = [path for path, _ in documents]
    if len(paths) != len(set(paths)):
        raise ValueError("Duplicate " + label + " output path")
    validate_destinations(
        [(path, root) for path, root in documents if path.stem not in structural],
        allow_apparatus=True,
    )
    for path, root in documents:
        if path.stem not in structural:
            continue
        lang = next((k for k, v in PROJECTS.items() if v == path.parent.name), None)
        if lang is None:
            raise ValueError("Unknown " + label + " destination project")
        check_service_provider(root, lang, structural[path.stem])
        if path.exists():
            check_service_provider(
                etree.parse(str(path)).getroot(), lang, structural[path.stem]
            )


def preserve_documentary_continuation(
    root,
    lang,
    source_root,
    project_directory,
    *,
    batch_name,
    service_urn,
    service_stem,
    previous_urn,
    previous_stem,
    recipe_loader=load_documentary_recipe,
):
    """Retain a later service when an earlier stage alone is regenerated."""
    from .musaf_continuation import check_service_provider
    from .shacharit_close import NS

    directory = Path(project_directory) / PROJECTS[lang]
    previous = directory / (previous_stem + ".xml")
    if not previous.is_file():
        return root
    existing = etree.parse(str(previous)).getroot()
    if not any(
        node.get("target", "").partition("@")[0] == service_urn
        for node in existing.iter("{" + NS["j"] + "}transclude")
    ):
        return root
    append_service(existing, lang, previous_urn, service_urn)
    recipe_loader(Path(source_root) / BOOK / batch_name)
    provider = directory / (service_stem + ".xml")
    if not provider.is_file():
        raise ValueError("Existing documentary continuation provider is missing")
    check_service_provider(etree.parse(str(provider)).getroot(), lang, service_urn)
    return append_service(root, lang, previous_urn, service_urn)


def documentary_continuation_documents(
    recipe,
    batch,
    project_directory,
    *,
    service_urn,
    service_stem,
    previous_urn,
    previous_stem,
    source_renderer=None,
    preserve_service=None,
    source_root=None,
):
    """Shared source, row, service and ownership pipeline for later batches."""
    if preserve_service is not None and source_root is None:
        raise ValueError("Service preservation requires an explicit source root")
    from .musaf_continuation import (
        documentary_rows,
        documentary_views,
        service_document,
    )
    from .musaf_continuation import source_witness as default_source
    from .musaf_selichot import tighten_variant_punctuation

    documents, sources = rendered_sources(
        recipe, project_directory, source_renderer or default_source
    )
    # Reuse the apparatus cleanup before deriving documentary copies. A
    # removed parenthetical reading must not leave its separator before a colon.
    for root in sources.values():
        tighten_variant_punctuation(root)
    if recipe.get("canonical_verse_projections"):
        from .selichot_opening import append_verse_projections

        documents = append_verse_projections(documents, recipe, project_directory)
    validate_documentary_recipe(recipe, sources)
    validate_batch_isolation(recipe, batch, project_directory, sources)
    selected = deepcopy(recipe)
    for unit in selected["units"]:
        unit["documentary_preserve_source_rows"] = True
    view_recipe, views = documentary_views(selected, sources)
    row_documents, rows, order, _ = documentary_rows(
        view_recipe, views, project_directory, service_urn=service_urn
    )
    documents.extend(row_documents)
    validate_documentary_recipe(order, {**sources, **rows})
    previous_documents = []
    for lang, project in PROJECTS.items():
        directory = project_directory / project
        previous = directory / (previous_stem + ".xml")
        if not previous.is_file():
            raise ValueError("Missing preceding service provider: " + str(previous))
        service_root = service_document(order, lang, service_urn=service_urn)
        if preserve_service is not None:
            service_root = preserve_service(
                service_root, lang, source_root, project_directory
            )
        require_service_content(service_root)
        documents.append((directory / (service_stem + ".xml"), service_root))
        previous_documents.append(
            (
                previous,
                append_service(
                    etree.parse(str(previous)).getroot(),
                    lang,
                    previous_urn,
                    service_urn,
                ),
            )
        )
    # Clean only the new printed captions, preserving earlier accepted labels.
    documents = normalize_document_names(
        literal_speaker_captions(documents) + previous_documents
    )
    if recipe.get("canonical_verse_projections"):
        validate_amended_batch_isolation(recipe, batch, project_directory, documents)
    validate_documentary_destinations(
        documents, {service_stem: service_urn, previous_stem: previous_urn}
    )
    return documents


@stage_cli
def main(
    argv=None,
    *,
    batch_name=BATCH,
    service_urn=SERVICE_URN,
    service_stem="nishmat_service",
    after=None,
    source_renderer=None,
    document_amender=None,
    recipe_loader=None,
    documentary=False,
    previous_urn=None,
    previous_stem=None,
    preserve_service=None,
    validator=None,
):
    renderer = source_renderer or source_witness
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=SOURCETEXTS_ROOT)
    parser.add_argument("--project-directory", type=Path, default=PROJECT_DIRECTORY)
    args = parser.parse_args(argv)
    batch = args.source_root / BOOK / batch_name
    recipe = (recipe_loader or current_recipe)(batch)
    if documentary:
        if not previous_urn or not previous_stem:
            raise ValueError(
                "A documentary continuation requires its preceding service"
            )
        documents = documentary_continuation_documents(
            recipe,
            batch,
            args.project_directory,
            service_urn=service_urn,
            service_stem=service_stem,
            previous_urn=previous_urn,
            previous_stem=previous_stem,
            source_renderer=source_renderer,
            preserve_service=preserve_service,
            source_root=args.source_root,
        )
        for path in write_documents(documents, validator=validator or validate):
            print(path)
        return 0
    documents, sources = rendered_sources(recipe, args.project_directory, renderer)
    validate_documentary_recipe(recipe, sources)
    validate_batch_isolation(recipe, batch, args.project_directory, sources)
    service_roots = {
        lang: require_service_content(
            service_document(recipe, lang, service_urn=service_urn)
        )
        for lang in PROJECTS
    }
    for lang in PROJECTS:
        documents.append(
            (
                args.project_directory / PROJECTS[lang] / (service_stem + ".xml"),
                service_roots[lang],
            )
        )
        path = args.project_directory / PROJECTS[lang] / "morning_prayers_service.xml"
        documents.append(
            (
                path,
                append_sequence(
                    etree.parse(str(path)).getroot(),
                    lang,
                    service_urn=service_urn,
                    after=after,
                ),
            )
        )
    if document_amender is not None:
        documents = document_amender(documents, recipe, args.project_directory)
    validate_amended_batch_isolation(recipe, batch, args.project_directory, documents)
    for path in write_documents(
        normalize_document_names(documents), validator=validate
    ):
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
