"""Render an adjudicated daytime Shacharit continuation and its service order."""

import argparse
import hashlib
import json
import re
import unicodedata
from copy import deepcopy
from pathlib import Path

from lxml import etree

from opensiddur.common.constants import PROJECT_DIRECTORY, SOURCETEXTS_ROOT
from opensiddur.common.validate_names import load_spellings, respell, respell_urns
from opensiddur.importer.marmorstein_rosh_hashanah_1.build import (
    feature_structures,
    rubric_words,
    unit_urn,
    words,
)
from opensiddur.importer.marmorstein_yom_kippur_eve.build import (
    normalize_document_names,
)
from opensiddur.importer.scan.authoring import (
    XML,
    _insert_at,
    apply_corrections,
    element,
    write_documents,
)
from opensiddur.importer.util.internet_archive import page_image_url
from opensiddur.importer.util.validation import validate

from . import BOOK, IDENTIFIER, PROJECTS, ROOT_URN
from .morning import T, witness_header
from .pesuqei import source_witness as plain_witness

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


def source_instruction(parent, instruction, lang):
    if lang not in instruction["witnesses"]:
        return
    note = element(parent, "note", type=instruction.get("type", "instruction"))
    note.set(XML + "lang", instruction["language"])
    if instruction.get("facs"):
        note.set("facs", instruction["facs"])
    if navigation := instruction.get("page_navigation"):
        if instruction.get("language_spans") or instruction.get("abbreviations"):
            raise ValueError(
                "Page-navigation conversion cannot overlap other rubric spans"
            )
        if instruction["text"].count(navigation["phrase"]) != 1:
            raise ValueError("Page-navigation phrase must occur exactly once")
        before, _, after = instruction["text"].partition(navigation["phrase"])
        for name in ("resp", "corresp"):
            if instruction.get(name):
                note.set(name, instruction[name])
        words(note, before, instruction["language"])
        clause = element(
            note,
            "seg",
            type="optional-page-reference",
            resp="urn:x-opensiddur:contributor:opensiddur.org/codex",
        )
        words(clause, navigation["prefix"], instruction["language"])
        element(
            clause,
            "ref",
            type="page",
            target=navigation["target"] + "@" + PROJECTS[lang],
        )
        words(note, after, instruction["language"])
    elif target := instruction.get("reference"):
        destination = instruction.get("reference_occurrence", target)
        element(
            note, "ref", instruction["text"], target=destination + "@" + PROJECTS[lang]
        )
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
                for instruction in part.get("instructions", [])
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


def service_document(recipe, lang, *, service_urn=SERVICE_URN):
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
            for target in note.get("target", "").split():
                local = target.startswith("#") and bool(
                    root.xpath("//*[@xml:id=$identity]", identity=target[1:])
                )
                if not local and target not in known[(lang, stem)]:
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


def approved_recipe(batch, *, literal_source=True):
    """Load only a complete recipe bound to its adjudicated source bytes."""
    recipe = json.loads((batch / "encoding_recipe.json").read_text(encoding="utf-8"))
    resolved_bytes = (batch / "resolved.json").read_bytes()
    digest = hashlib.sha256(resolved_bytes).hexdigest()
    resolved = json.loads(resolved_bytes)
    approval = json.loads((batch / "source_approval.json").read_text(encoding="utf-8"))
    if (
        digest != recipe["resolved_sha256"]
        or approval.get("status") != "approved_source_only"
        or approval.get("working_readings_sha256") != digest
    ):
        raise ValueError("Daytime continuation source approval is missing or stale")
    if not literal_source:
        return recipe
    if {
        key: value for key, value in recipe.items() if key != "resolved_sha256"
    } != resolved:
        raise ValueError("Continuation recipe differs from the adjudicated source")
    return resolved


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
        previous = json.loads(other.read_text(encoding="utf-8"))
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
    stems = {
        unit["stem"]
        for collection in ("units", "canonical_wrappers", "canonical_verse_projections")
        for unit in recipe.get(collection, [])
    }
    languages = {project: lang for lang, project in PROJECTS.items()}
    sources = {
        (languages[path.parent.name], path.stem): root
        for path, root in documents
        if path.parent.name in languages and path.stem in stems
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


def main(
    argv=None,
    *,
    batch_name=BATCH,
    service_urn=SERVICE_URN,
    service_stem="nishmat_service",
    after=None,
    source_renderer=None,
    document_amender=None,
):
    renderer = source_renderer or source_witness
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=SOURCETEXTS_ROOT)
    parser.add_argument("--project-directory", type=Path, default=PROJECT_DIRECTORY)
    args = parser.parse_args(argv)
    batch = args.source_root / BOOK / batch_name
    recipe = approved_recipe(batch)
    documents, sources = rendered_sources(recipe, args.project_directory, renderer)
    validate_documentary_recipe(recipe, sources)
    validate_batch_isolation(recipe, batch, args.project_directory, sources)
    for lang in PROJECTS:
        documents.append(
            (
                args.project_directory / PROJECTS[lang] / (service_stem + ".xml"),
                service_document(recipe, lang, service_urn=service_urn),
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
