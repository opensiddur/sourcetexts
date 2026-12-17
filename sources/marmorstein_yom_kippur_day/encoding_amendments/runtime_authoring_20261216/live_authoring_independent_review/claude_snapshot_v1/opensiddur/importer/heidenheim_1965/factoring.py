"""Expose reviewed shared text parts independently of documentary row layout.

This rendered-XML pass follows the rich source pipeline, rather than rebuilding
accepted words from plain strings. Its first contract covers complete coherent
blocks. A part cutting through a block requires an explicitly supported contract;
it must never be rounded to a convenient paragraph or page boundary.
"""

import re
from copy import deepcopy
from pathlib import Path

from lxml import etree

from opensiddur.common.urn_registry import COMPONENT_RE, parse_urn
from opensiddur.importer.scan.authoring import TEI, J

T = "{" + TEI + "}"
JT = "{" + J + "}"
BLOCKS = {T + name for name in ("p", "ab", "l")}
NS = {"tei": TEI, "j": J}


def _path(value):
    if not isinstance(value, (str, Path)):
        raise ValueError("Factoring document path must be a string or Path")
    path = Path(value)
    if str(path) != str(value) or len(path.parts) != 2 or path.suffix != ".xml":
        raise ValueError("Factoring requires a project/XML document path")
    if any(part in {".", ".."} for part in path.parts):
        raise ValueError("Factoring path escapes its project")
    return path


def _identity(value):
    if not isinstance(value, str):
        raise ValueError("Canonical identity must be a string")
    urn = parse_urn(value)
    if (
        urn.type != "text"
        or urn.namespace not in {"prayer", "poem"}
        or not urn.path
        or any(not COMPONENT_RE.fullmatch(part) for part in urn.path)
        or urn.project is not None
        or urn.fragment is not None
        or str(urn) != value
    ):
        raise ValueError("Canonical part requires an edition-independent text identity")


def _drop(node):
    """Remove only a marker, preserving its exact surrounding character data."""
    parent, previous, tail = node.getparent(), node.getprevious(), node.tail
    if tail:
        if previous is None:
            parent.text = (parent.text or "") + tail
        else:
            previous.tail = (previous.tail or "") + tail
    parent.remove(node)


def _unwrap(node):
    """Remove an approved empty envelope, retaining its children and whitespace."""
    parent, previous = node.getparent(), node.getprevious()
    position, children = parent.index(node), list(node)
    if node.text:
        if previous is None:
            parent.text = (parent.text or "") + node.text
        else:
            previous.tail = (previous.tail or "") + node.text
    for child in children:
        node.remove(child)
    if children:
        children[-1].tail = (children[-1].tail or "") + (node.tail or "")
    elif node.tail:
        if previous is None:
            parent.text = (parent.text or "") + node.tail
        else:
            previous.tail = (previous.tail or "") + node.tail
    parent.remove(node)
    for offset, child in enumerate(children):
        parent.insert(position + offset, child)
    return parent


def _content_follows(marker, block):
    """A closed source scope cannot claim later words or elements in its block."""
    if (marker.text or "").strip() or len(marker):
        return True
    node = marker
    while node is not block:
        if (node.tail or "").strip():
            return True
        for sibling in node.itersiblings():
            if (
                sibling.tag != T + "milestone"
                or (sibling.text or "").strip()
                or len(sibling)
                or (sibling.tail or "").strip()
            ):
                return True
        node = node.getparent()
    return False


def factor_whole_work(documents, specification):
    """Extract a reviewed complete one-paragraph work into its sole provider.

    The existing edition occurrence keeps its structural stanza/part selectors
    around an external call. Only explicitly reviewed quotation correspondences
    are unmapped; their citations, delimiters and wording stay intact. Unknown
    providers, paths, note ownership or references fail before returning outputs.
    """
    documents = list(documents)
    originals = {Path(path): root for path, root in documents}
    if len(originals) != len(documents):
        raise ValueError("Duplicate factoring document path")
    work = specification["work"]
    _identity(work)
    providers, callers = specification["providers"], specification["callers"]
    if not providers or set(providers) != set(callers):
        raise ValueError("Every whole-work language requires its occurrence")
    changed, receipts, retired = {}, [], set()
    for language, record in callers.items():
        path, destination = _path(record["path"]), _path(providers[language]["path"])
        if path not in originals:
            raise ValueError("Stale whole-work occurrence: " + str(path))
        if (
            providers[language].get("must_be_absent") is not True
            or destination in originals
            or destination in changed
            or destination.parent != path.parent
        ):
            raise ValueError("Whole-work provider requires a new same-project path")
        source = originals[path]
        if source.get("{http://www.w3.org/XML/1998/namespace}lang") != language:
            raise ValueError("Whole-work language differs from its binding")
        bodies = source.xpath("./tei:text/tei:body", namespaces=NS)
        if len(bodies) != 1 or source.xpath(".//tei:standOff", namespaces=NS):
            raise ValueError("Whole-work note ownership is not supported")
        body = bodies[0]
        if (
            len(source.find(T + "text")) != 1
            or len(body) != 1
            or (source.find(T + "text").text or "").strip()
            or (body.text or "").strip()
            or (body.tail or "").strip()
            or (body[0].tail or "").strip()
        ):
            raise ValueError("Whole-work requires one structural source division")
        outer = body[0]
        context, group, part = (
            record[key] for key in ("structural_root", "source_group", "source_part")
        )
        if (
            outer.tag != T + "div"
            or outer.get("corresp") != context
            or not context.startswith("urn:x-opensiddur:text:siddur:")
            or any(not value.startswith(context + "/") for value in (group, part))
            or group == part
            or len(outer) != 1
            or (outer.text or "").strip()
        ):
            raise ValueError("Whole-work occurrence wrapper is not exact")
        whole = outer[0]
        if (
            whole.tag != T + "div"
            or whole.get("corresp") != work
            or (whole.tail or "").strip()
            or (whole.text or "").strip()
            or any(node.tag != T + "pb" for node in list(whole)[:-1])
            or not len(whole)
            or whole[-1].tag not in {T + "p", T + "ab"}
            or whole.xpath(".//tei:note|.//tei:head|.//j:transclude", namespaces=NS)
        ):
            raise ValueError("Whole-work requires a complete plain source paragraph")
        for other_path, root in originals.items():
            if other_path.parent == path.parent and other_path != path:
                if root.xpath(".//*[@corresp=$work]", namespaces=NS, work=work):
                    raise ValueError("Whole-work already has a competing provider")
        block = whole[-1]
        children = list(block)
        if len(children) < 4:
            raise ValueError("Whole-work scope lacks its complete boundaries")
        starts, ends = children[:2], children[-2:]
        expected = (("stanza", group), ("prayer-part", part))
        if (block.text or "").strip():
            raise ValueError("Whole-work words precede its selected scope")
        for marker, (unit, identity) in zip(starts, expected, strict=True):
            if (
                marker.tag != T + "milestone"
                or dict(marker.attrib) != {"unit": unit, "corresp": identity}
                or len(marker)
                or (marker.text or "").strip()
                or (marker.tail or "").strip()
            ):
                raise ValueError("Whole-work source scope starts inside its words")
        for marker, (unit, _) in zip(ends, expected, strict=True):
            if (
                marker.tag != T + "milestone"
                or dict(marker.attrib) != {"unit": unit}
                or len(marker)
                or (marker.text or "").strip()
                or (marker.tail or "").strip()
            ):
                raise ValueError("Whole-work source scope ends before its words")
        quotes = record.get("quote_corresp", [])
        if (
            not isinstance(quotes, list)
            or any(not isinstance(value, str) for value in quotes)
            or len(set(quotes)) != len(quotes)
        ):
            raise ValueError(
                "Whole-work quotations require distinct reviewed identities"
            )
        local = [
            node
            for node in whole.iter()
            if (node.get("corresp") or "").startswith(context + "/")
        ]
        if sorted(node.get("corresp") for node in local) != sorted(
            [group, part, *quotes]
        ):
            raise ValueError("Whole-work has unreviewed structural text mappings")
        for node in local:
            if node.get("corresp") in quotes and (
                node.tag != T + "milestone"
                or node.get("unit") not in {"chapter", "verse"}
                or node.get("{http://www.w3.org/XML/1998/namespace}id")
            ):
                raise ValueError("Whole-work quotation correspondence is not a marker")
        ids = {
            node.get("{http://www.w3.org/XML/1998/namespace}id")
            for node in whole.iter()
            if node.get("{http://www.w3.org/XML/1998/namespace}id")
        }
        # Moving a note/condition target must not strand an outside document link.
        references = {"/" + str(path.with_suffix("")), "/" + str(path)}
        local_selectors = {context, group, part}
        references.update(local_selectors)
        references.update(value + "@" + path.parent.name for value in local_selectors)
        if ids:
            for other_path, root in originals.items():
                for node in root.iter():
                    if other_path == path and (
                        node is whole or whole in node.iterancestors()
                    ):
                        continue
                    for value in node.attrib.values():
                        for token in value.split():
                            stem, sep, fragment = token.partition("#")
                            if (
                                sep
                                and fragment in ids
                                and (
                                    (other_path == path and not stem)
                                    or stem in references
                                    or (
                                        other_path.parent == path.parent
                                        and stem
                                        in {
                                            path.name,
                                            path.stem,
                                            "./" + path.name,
                                            "./" + path.stem,
                                        }
                                    )
                                )
                            ):
                                raise ValueError(
                                    "Whole-work has an outside fragment reference"
                                )
        provider = deepcopy(source)
        provider_body = provider.find("./" + T + "text/" + T + "body")
        for child in list(provider_body):
            provider_body.remove(child)
        pure = deepcopy(whole)
        pure.tail = None
        provider_body.append(pure)
        pure_block = pure[-1]
        for marker in [*list(pure_block)[:2], *list(pure_block)[-2:]]:
            _drop(marker)
        for node in pure.iter():
            if node.get("corresp") in quotes:
                del node.attrib["corresp"]
        publications = provider.xpath(
            "./tei:teiHeader/tei:fileDesc/tei:publicationStmt/tei:idno[@type='urn']",
            namespaces=NS,
        )
        if len(publications) != 1:
            raise ValueError("Whole-work requires one publication identity")
        publications[0].text = work + "@" + path.parent.name
        retained_ids = {
            node.get("{http://www.w3.org/XML/1998/namespace}id")
            for node in provider.iter()
            if node.get("{http://www.w3.org/XML/1998/namespace}id")
        }
        for node in pure.iter():
            for value in node.attrib.values():
                for token in value.split():
                    stem, sep, fragment = token.partition("#")
                    if sep and (
                        (not stem and fragment not in retained_ids)
                        or stem in references
                        or stem
                        in {path.name, path.stem, "./" + path.name, "./" + path.stem}
                    ):
                        raise ValueError(
                            "Whole-work has an outgoing occurrence fragment reference"
                        )
        caller = deepcopy(source)
        holder = caller.find("./" + T + "text/" + T + "body")[0][0]
        del holder.attrib["corresp"]
        for child in list(holder):
            holder.remove(child)
        holder.text = None
        for marker in starts:
            copy = deepcopy(marker)
            copy.tail = None
            holder.append(copy)
        etree.SubElement(
            holder,
            JT + "transclude",
            type="external",
            target=work + "@" + path.parent.name,
        )
        for marker in ends:
            copy = deepcopy(marker)
            copy.tail = None
            holder.append(copy)
        changed[path], changed[destination] = caller, provider
        retired.update(quotes)
        receipts.append(
            {
                "source": str(path),
                "provider": str(destination),
                "work": work,
                "unmapped_quotes": quotes,
            }
        )
    _check_retired_references(originals, changed, retired)
    return sorted(changed.items()), {"work": work, "witnesses": receipts}


def _check_retired_references(originals, changed, retired):
    """Check both definitions and incoming references, including publications."""
    for path, original in originals.items():
        root = changed.get(path, original)
        for node in root.iter():
            values = list(node.attrib.values())
            if node.tag == T + "idno" and node.get("type") == "urn":
                values.append(node.text or "")
            for value in values:
                for token in value.split():
                    # Compare real URI boundaries, not every retired identity
                    # against every attribute in a full project corpus.
                    if not token.startswith("urn:x-opensiddur:text:siddur:"):
                        continue
                    if token in retired or any(
                        token[: boundary.start()] in retired
                        for boundary in re.finditer(r"[/@#]", token)
                    ):
                        raise ValueError(
                            "Unreviewed incoming retired reference: " + str(path)
                        )


def _remove_reviewed_alignment(caller, binding, source_calls):
    """Remove a fully bound wordless row sequence, never source text scopes."""
    selected = caller.xpath(binding["holder_xpath"], namespaces=NS)
    if len(selected) != 1:
        raise ValueError("Documentary alignment holder differs from its preimage")
    holder = selected[0]
    calls = holder.xpath(".//j:transclude/@target", namespaces=NS)
    if calls != source_calls:
        raise ValueError("Alignment holder does not contain the reviewed calls")
    markers = holder.xpath(".//tei:milestone", namespaces=NS)
    if not markers:
        raise ValueError("Documentary alignment sequence differs from its preimage")
    before_holder = list(caller.iter())[: list(caller.iter()).index(holder)]
    for unit in {node.get("unit") for node in markers}:
        prior = [
            node
            for node in before_holder
            if node.tag == T + "milestone" and node.get("unit") == unit
        ]
        if prior and prior[-1].get("corresp") is not None:
            raise ValueError("Alignment holder inherits an unclosed outside scope")
        if [node for node in markers if node.get("unit") == unit][-1].get(
            "corresp"
        ) is not None:
            raise ValueError("Alignment holder leaves an outside scope open")
    retired = set()
    for marker in markers:
        if (
            marker.get("unit") not in {"stanza", "prayer-part"}
            or set(marker.attrib) - {"unit", "corresp"}
            or len(marker)
            or (marker.text or "").strip()
            or (marker.tail or "").strip()
        ):
            raise ValueError("Alignment removal would discard meaningful markup")
        identity = marker.get("corresp")
        if identity is not None:
            if not identity.startswith("urn:x-opensiddur:text:siddur:"):
                raise ValueError("Cannot remove a shared canonical alignment boundary")
            retired.add(identity)
        _drop(marker)
    return retired


def _marked_part_has_words(marker, block):
    """Exclude notes and controls when checking a marked part is nonempty."""
    if (marker.tail or "").strip():
        return True
    for sibling in marker.itersiblings():
        if sibling.tag == T + "milestone" and sibling.get("unit") in {
            "prayer-part",
            "stanza",
        }:
            break
        for node in sibling.iter():
            if any(
                parent.tag in {T + "note", JT + "conditional", JT + "declare"}
                for parent in (node, *node.iterancestors())
                if parent is not block
            ):
                continue
            if (node.text or "").strip():
                return True
            if node is not sibling and (node.tail or "").strip():
                return True
        if (sibling.tail or "").strip():
            return True
    return False


def factor_whole_blocks(documents, specification):
    """Return private changed trees and a receipt; never mutate input trees.

    Every provider/caller preimage is bound, each source unit must occupy exactly
    one complete block, and each occurrence calls the same shared unit in both
    languages. Any unknown incoming reference or duplicate provider rejects the
    entire operation. Source quotation markup and character data stay intact.
    """
    documents = list(documents)
    originals = {Path(path): root for path, root in documents}
    if len(originals) != len(documents):
        raise ValueError("Duplicate factoring document path")
    work = specification["work"]
    _identity(work)
    for option in ("preserve_caller_verse_rows", "unwrap_prayer_scaffolding"):
        if option in specification and type(specification[option]) is not bool:
            raise ValueError("Factoring option requires a strict bool: " + option)
    preserve_rows = specification.get("preserve_caller_verse_rows", False)
    if specification["unit"] not in {"stanza", "prayer-part"}:
        raise ValueError("Unsupported coherent text-part unit")
    parts = specification["parts"]
    targets = [part["target"] for part in parts]
    if not targets or len(set(targets)) != len(targets):
        raise ValueError("Factoring requires distinct real canonical parts")
    for target in targets:
        _identity(target)
        if not target.startswith(work + "/"):
            raise ValueError("Canonical part must belong to its reviewed work")
    units = [part.get("unit", specification["unit"]) for part in parts]
    if any(unit not in {"stanza", "prayer-part"} for unit in units):
        raise ValueError("Unsupported coherent text-part unit")
    containers = specification.get("containers", [])
    container_targets = set()
    occupied = set()
    for container in containers:
        target = container["target"]
        _identity(target)
        if target in targets or target in container_targets:
            raise ValueError("Duplicate canonical container")
        members = container["members"]
        if not members or any(member not in targets for member in members):
            raise ValueError("Container requires reviewed whole-block members")
        positions = [targets.index(member) for member in members]
        if positions != list(range(positions[0], positions[-1] + 1)):
            raise ValueError("Container members must be consecutive and ordered")
        if not target.startswith(work + "/") or any(
            not member.startswith(target + "/") for member in members
        ):
            raise ValueError("Container must own its canonical child parts")
        if container["unit"] != "stanza" or any(
            units[position] != "prayer-part" for position in positions
        ):
            raise ValueError("Nested stanza requires prayer-part children")
        if occupied.intersection(positions):
            raise ValueError("Overlapping canonical containers are unsupported")
        occupied.update(positions)
        container_targets.add(target)
    source_markers = {part["source"] for part in parts} | {
        part["source_group"] for part in parts
    }
    retired = {
        value
        for value in source_markers
        if value.startswith("urn:x-opensiddur:text:siddur:")
    }
    for value in specification.get("retired_context_prefixes", []):
        if not isinstance(value, str) or not value.startswith(
            "urn:x-opensiddur:text:siddur:"
        ):
            raise ValueError(
                "Retired context prefix must be an explicit structural identity"
            )
        retired.add(value)
    for part in parts:
        if not part["source"].startswith("urn:x-opensiddur:text:siddur:") or (
            part["source_group"] not in retired
            and part["source_group"] != part["target"]
        ):
            raise ValueError("Unreviewed canonical identity replacement")
    if len({part["source"] for part in parts}) != len(parts):
        raise ValueError("Duplicate source part binding")
    changed = {}

    def document(record):
        path = _path(record["path"])
        if path not in originals:
            raise ValueError("Stale factoring document: " + str(path))
        return path, changed.setdefault(path, deepcopy(originals[path]))

    receipts = []
    providers = specification["providers"]
    if not providers or set(providers) != set(specification["callers"]):
        raise ValueError("Every source language requires its reviewed caller")
    for language, record in providers.items():
        provider_path, provider = document(record)
        if provider.get("{http://www.w3.org/XML/1998/namespace}lang") != language:
            raise ValueError("Provider language does not match its reviewed binding")
        project = provider_path.parent.name
        # Newly exposed child identities must not be provided elsewhere, or at
        # a second location in this document.
        for path, root in originals.items():
            if path.parent.name != project:
                continue
            for node in root.iter():
                named = set((node.get("corresp") or "").split()) & (
                    set(targets) | container_targets
                )
                if node.tag == T + "idno" and node.get("type") == "urn":
                    named |= {(node.text or "").split("@", 1)[0]} & (
                        set(targets) | container_targets
                    )
                if named and not (
                    path == provider_path
                    and node.tag == T + "milestone"
                    and node.get("unit") == specification["unit"]
                    and all(
                        any(part["source_group"] == target for part in parts)
                        for target in named
                    )
                ):
                    raise ValueError("Canonical part already has a provider")
        roots = provider.xpath(
            ".//tei:body//tei:div[@corresp=$work]", namespaces=NS, work=work
        )
        if len(roots) != 1:
            raise ValueError("Factoring requires one whole-work provider")
        whole = roots[0]
        whole_order = list(whole.iter())
        caller_path, caller = document(specification["callers"][language])
        if caller.get("{http://www.w3.org/XML/1998/namespace}lang") != language:
            raise ValueError("Caller language does not match its reviewed binding")
        used_blocks = set()
        ordered_blocks = []
        calls = []
        for part in parts:
            groups = whole.xpath(
                ".//tei:milestone[@corresp=$group]",
                namespaces=NS,
                group=part["source_group"],
            )
            if len(groups) != 1 or groups[0].get("unit") != specification["unit"]:
                raise ValueError("Source group binding is missing or ambiguous")
            markers = whole.xpath(
                ".//tei:milestone[@corresp=$source]",
                namespaces=NS,
                source=part["source"],
            )
            if len(markers) != 1 or markers[0].getparent().tag not in BLOCKS:
                raise ValueError("Source part is not one bounded coherent block")
            marker = markers[0]
            block = marker.getparent()
            group = groups[0]
            active_groups = [
                node
                for node in whole_order[: whole_order.index(marker)]
                if node.tag == T + "milestone" and node.get("unit") == group.get("unit")
            ]
            if not active_groups or active_groups[-1] is not group:
                raise ValueError("Source group closes before its own part")
            if group.getparent() is block:
                if block.index(group) >= block.index(marker):
                    raise ValueError("Source group must precede its own part")
            elif (
                group.getparent() is not block.getparent()
                or group.getnext() is not block
            ):
                raise ValueError("Source group is not adjacent to its own block")
            if block in used_blocks:
                raise ValueError(
                    "Multiple parts require a reviewed within-block contract"
                )
            used_blocks.add(block)
            ordered_blocks.append(block)
            other_parts = block.xpath(
                ".//tei:milestone[@unit=$unit][@corresp]",
                namespaces=NS,
                unit=marker.get("unit"),
            )
            if other_parts != [marker]:
                raise ValueError("Part boundary cuts through its source block")
            block_order = list(block.iter())
            terminators = [
                node
                for node in block_order[block_order.index(marker) + 1 :]
                if node.tag == T + "milestone"
                and node.get("unit") in {marker.get("unit"), group.get("unit")}
                and node.get("corresp") is None
            ]
            if any(_content_follows(end, block) for end in terminators):
                raise ValueError("Source words follow the part terminator")
            if (block.text or "").strip() or any(
                node.tag != T + "milestone"
                or node.get("unit") not in {marker.get("unit"), group.get("unit")}
                or (node.tail or "").strip()
                for node in list(block)[: block.index(marker)]
            ):
                raise ValueError("Part starts after source words or contextual content")
            if block.xpath(
                ".//tei:note[@type='instruction' or @type='description']|.//j:declare|.//j:conditional",
                namespaces=NS,
            ):
                raise ValueError(
                    "Contextual content requires explicit occurrence relocation"
                )
            old_target = part["source"] + "@" + project
            matches = caller.xpath(
                ".//j:transclude[@target=$target]", namespaces=NS, target=old_target
            )
            if len(matches) != 1:
                raise ValueError(
                    "Part requires exactly one reviewed documentary occurrence"
                )
            call = matches[0]
            envelope, transparent = call, []
            while (
                envelope.getparent() is not None
                and envelope.getparent().tag == T + "seg"
            ):
                segment = envelope.getparent()
                if (
                    segment.attrib
                    or list(segment) != [envelope]
                    or (segment.text or "").strip()
                    or (envelope.tail or "").strip()
                ):
                    raise ValueError("Caller segment has meaningful inline semantics")
                transparent.append(segment)
                envelope = segment
            wrapper = envelope.getparent()
            if wrapper is None:
                raise ValueError("Caller requires a containing service structure")
            if call.get("type", "external") != "external" or call.get("targetEnd"):
                raise ValueError(
                    "Caller wrapper requires an explicit preserved structure"
                )
            if wrapper.tag in BLOCKS:
                allowed = {T + name for name in ("note", "pb", "milestone")} | {
                    JT + name
                    for name in (
                        "conditional",
                        "endConditional",
                        "declare",
                        "endDeclare",
                    )
                }
                if (
                    wrapper.attrib
                    or (wrapper.text or "").strip()
                    or any(
                        (node is not envelope and node.tag not in allowed)
                        or (node.tail or "").strip()
                        for node in wrapper
                    )
                ):
                    raise ValueError("Caller block contains unreviewed literal content")
            elif wrapper.tag not in {T + name for name in ("div", "lg", "body")}:
                raise ValueError("Unsupported direct caller structure")
            calls.append((call, wrapper, part, transparent))
        # The reviewed parts account for every source block of this work.
        all_blocks = {node for node in whole.iter() if node.tag in BLOCKS}
        if all_blocks != used_blocks:
            raise ValueError("Reviewed parts do not cover the complete work")
        if ordered_blocks != [node for node in whole.iter() if node in used_blocks]:
            raise ValueError("Reviewed part sequence differs from the source order")
        if whole.xpath(
            ".//j:declare|.//j:conditional|.//tei:note[@type='instruction' or @type='description']",
            namespaces=NS,
        ):
            raise ValueError("Provider context needs explicit occurrence relocation")
        first_block_position = min(whole_order.index(block) for block in used_blocks)
        for node in whole.iter():
            in_block = any(
                parent in used_blocks for parent in (node, *node.iterancestors())
            )
            if (
                not in_block
                and isinstance(node.tag, str)
                and (
                    node.tag not in {T + "div", T + "lg", T + "milestone", T + "pb"}
                    or (
                        node.tag == T + "pb"
                        and whole_order.index(node) > first_block_position
                    )
                )
            ):
                raise ValueError(
                    "Content outside blocks requires explicit part ownership"
                )
            spans = [(node.getparent(), node.tail)]
            if isinstance(node.tag, str):
                spans.insert(0, (node, node.text))
            for owner, text in spans:
                ancestors = [] if owner is None else [owner, *owner.iterancestors()]
                if (
                    text
                    and text.strip()
                    and not any(
                        parent in used_blocks or parent.tag == T + "note"
                        for parent in ancestors
                    )
                ):
                    raise ValueError("Source words lie outside the reviewed blocks")
        group_markers = list(whole.iter(T + "milestone"))
        source_units = {
            node.get("unit")
            for node in group_markers
            if node.get("corresp") in source_markers
        }
        for node in group_markers:
            if node.get("unit") in source_units:
                if node.get("corresp") not in source_markers | {None}:
                    raise ValueError("Unreviewed reference sequence in provider")
                _drop(node)
        scaffolding = []
        if specification.get("unwrap_prayer_scaffolding", False):
            scaffolding = [
                node
                for node in whole.iter(T + "seg")
                if dict(node.attrib) == {"type": "prayer"}
            ]
            for node in reversed(scaffolding):
                _unwrap(node)
        for block, part in zip(ordered_blocks, parts, strict=True):
            parent = block.getparent()
            unit = part.get("unit", specification["unit"])
            start = etree.Element(T + "milestone", unit=unit, corresp=part["target"])
            end = etree.Element(T + "milestone", unit=unit)
            parent.insert(parent.index(block), start)
            parent.insert(parent.index(block) + 1, end)
        for container in containers:
            first, last = (
                ordered_blocks[targets.index(container["members"][index])]
                for index in (0, -1)
            )
            parent = first.getparent()
            if last.getparent() is not parent:
                raise ValueError("Canonical container crosses source block parents")
            # Include the child's own boundary markers in the parent range.
            parent.insert(
                parent.index(first.getprevious()),
                etree.Element(
                    T + "milestone", unit=container["unit"], corresp=container["target"]
                ),
            )
            parent.insert(
                parent.index(last.getnext()) + 1,
                etree.Element(T + "milestone", unit=container["unit"]),
            )
        for call, wrapper, part, transparent in calls:
            call.set("target", part["target"] + "@" + project)
            for segment in transparent:
                _unwrap(segment)
            if wrapper.tag not in BLOCKS:
                continue
            if wrapper.tag == T + "l" and preserve_rows:
                # Documentary verse rows may order calls without containing
                # literal prayer words. Their lg/l structure still determines
                # verse layout in single-language output; canonical identities
                # and the transcluded source blocks remain independent of it.
                continue
            parent = _unwrap(wrapper)
            # An lg containing only transclusion placeholders has no literal
            # verse lines. The transcluded source supplies its own verse block.
            if parent.tag == T + "lg" and not any(
                node.tag in {T + "l", T + "lg"} for node in parent
            ):
                if parent.attrib:
                    raise ValueError(
                        "Verse wrapper attributes require explicit relocation"
                    )
                parent.tag = T + "div"
        body = provider.find(".//" + T + "body")
        if any(
            value.startswith("urn:x-opensiddur:text:siddur:")
            for node in body.iter()
            for value in (node.get("corresp") or "").split()
        ):
            raise ValueError("Unmapped structural identity remains in the provider")
        receipts.append(
            {
                "language": language,
                "provider": str(provider_path),
                "caller": str(caller_path),
                "parts": len(parts),
                "removed_scaffolding_segments": len(scaffolding),
                "preserved_caller_verse_rows": sum(
                    preserve_rows and wrapper.tag == T + "l"
                    for _, wrapper, _, _ in calls
                ),
            }
        )
    # Definitions and callers must agree across the entire supplied corpus.
    _check_retired_references(originals, changed, retired)
    return sorted(changed.items()), {"work": work, "witnesses": receipts}


def factor_marked_spans(documents, specification):
    """Factor reviewed whole stanzas and their already marked internal parts.

    Unlike ``factor_whole_blocks``, this contract keeps continuous source
    paragraphs intact. Every group occupies one complete p/ab/l; an internal
    part must already start at a direct child milestone. Only explicitly bound
    guarded captions may move to their corresponding service occurrence.
    Full document preimages and the caller's final-image guard authenticate
    the text; this helper never infers a new boundary from layout or words.
    """
    documents = list(documents)
    originals = {Path(path): root for path, root in documents}
    if len(originals) != len(documents):
        raise ValueError("Duplicate factoring document path")
    work = specification["work"]
    _identity(work)
    groups = specification["groups"]
    parts = [part for group in groups for part in group["parts"]]
    sources = [part["source"] for part in parts]
    targets = [part["target"] for part in parts]
    parents = [group["target"] for group in groups]
    if not groups or len(set(sources)) != len(sources):
        raise ValueError("Marked factoring requires distinct source parts")
    if len(set(parents)) != len(parents) or len(set(targets)) != len(targets):
        raise ValueError("Marked factoring requires distinct canonical parts")
    for group in groups:
        _identity(group["target"])
        if not group["target"].startswith(work + "/"):
            raise ValueError("Canonical stanza lies outside its work")
        if len(group["parts"]) not in {1, 2}:
            raise ValueError("Marked contract supports whole stanzas or two children")
        for part in group["parts"]:
            _identity(part["target"])
            if part["target"] in set(parents) and part["target"] != group["target"]:
                raise ValueError("A canonical child cannot duplicate another stanza")
            if not part["source"].startswith("urn:x-opensiddur:text:siddur:"):
                raise ValueError("Source part must be an explicit structural identity")
            if len(group["parts"]) == 1:
                if part["target"] != group["target"]:
                    raise ValueError("A complete stanza must reuse its parent identity")
            elif not part["target"].startswith(group["target"] + "/"):
                raise ValueError("Internal part must belong to its stanza")
    if not specification["providers"] or set(specification["providers"]) != set(
        specification["callers"]
    ):
        raise ValueError("Every source language requires its reviewed caller")
    changed, receipts = {}, []

    def document(record, language):
        path = _path(record["path"])
        if path not in originals:
            raise ValueError("Stale factoring document: " + str(path))
        root = changed.setdefault(path, deepcopy(originals[path]))
        if root.get("{http://www.w3.org/XML/1998/namespace}lang") != language:
            raise ValueError("Factoring language differs from its reviewed binding")
        return path, root

    retired = set(sources)
    for language, record in specification["providers"].items():
        path, provider = document(record, language)
        caller_path, caller = document(specification["callers"][language], language)
        if path == caller_path or path.parent != caller_path.parent:
            raise ValueError("Provider and service require distinct same-project files")
        project = path.parent.name
        caller_record = specification["callers"][language]
        if "remove_alignment" in caller_record:
            retired.update(
                _remove_reviewed_alignment(
                    caller,
                    caller_record["remove_alignment"],
                    [part["source"] + "@" + project for part in parts],
                )
            )
        roots = provider.xpath(
            ".//tei:body//tei:div[@corresp=$work]", namespaces=NS, work=work
        )
        if len(roots) != 1:
            raise ValueError("Marked factoring requires one whole-work provider")
        whole = roots[0]
        whole_order = list(whole.iter())
        existing_parts = whole.xpath(".//*[@corresp]", namespaces=NS)
        if any(
            node.get("corresp") in set(targets) - set(parents)
            for node in existing_parts
        ):
            raise ValueError("Canonical child already has a provider")
        if any(
            set((node.get("corresp") or "").split()) & set(parents)
            and (
                node.tag != T + "milestone"
                or node.get("unit") != "stanza"
                or node.get("corresp") not in parents
            )
            for node in existing_parts
        ):
            raise ValueError("Canonical stanza has a competing definition")
        for other_path, other in originals.items():
            if other_path == path or other_path.parent != path.parent:
                continue
            if any(
                set((node.get("corresp") or "").split())
                & (set(targets) | set(parents) | {work})
                for node in other.iter()
            ):
                raise ValueError("Canonical part already has another provider")
            if any(
                (node.text or "").split("@", 1)[0]
                in set(targets) | set(parents) | {work}
                for node in other.iter(T + "idno")
                if node.get("type") == "urn"
            ):
                raise ValueError("Canonical work already has another publication")
        # The sole printing wrapper is metadata, not a second provider of words.
        old_printing = record["printing_identity"]
        if not old_printing.startswith("urn:x-opensiddur:text:siddur:"):
            raise ValueError("Printing identity must be explicit")
        wrapper = whole.getparent()
        if (
            wrapper is None
            or wrapper.tag != T + "div"
            or wrapper.get("corresp") != old_printing
        ):
            raise ValueError("Unexpected printing wrapper")
        publication = provider.xpath(
            ".//tei:publicationStmt/tei:idno[@type='urn']", namespaces=NS
        )
        if len(publication) != 1 or publication[0].text != old_printing + "@" + project:
            raise ValueError("Unexpected printing publication identity")
        del wrapper.attrib["corresp"]
        publication[0].text = work + "@" + project
        retired.add(old_printing)
        body = provider.find(".//" + T + "body")
        for node in body.iter():
            inside = node is whole or whole in node.iterancestors()
            parent = node.getparent()
            tail_inside = parent is whole or (
                parent is not None and whole in parent.iterancestors()
            )
            if (not inside and (node.text or "").strip()) or (
                not tail_inside and (node.tail or "").strip()
            ):
                raise ValueError(
                    "Publication has source words outside the canonical work"
                )
        blocks = whole.xpath(".//tei:p|.//tei:ab|.//tei:l", namespaces=NS)
        if len(blocks) != len(groups):
            raise ValueError("Marked groups must cover every complete source block")
        moves, calls = [], []
        for group, block in zip(groups, blocks, strict=True):
            group_markers = whole.xpath(
                ".//tei:milestone[@unit='stanza'][@corresp=$target]",
                namespaces=NS,
                target=group["target"],
            )
            if len(group_markers) != 1:
                raise ValueError("Missing or repeated canonical stanza")
            group_marker = group_markers[0]
            if not (
                (group_marker.getparent() is block)
                or (
                    group_marker.getparent() is block.getparent()
                    and group_marker.getnext() is block
                )
            ):
                raise ValueError("Stanza marker is not adjacent to its complete block")
            markers = block.xpath(
                "./tei:milestone[@unit='prayer-part'][@corresp]", namespaces=NS
            )
            if [node.get("corresp") for node in markers] != [
                part["source"] for part in group["parts"]
            ]:
                raise ValueError("Internal boundaries differ from reviewed parts")
            for marker in markers:
                active_groups = [
                    node
                    for node in whole_order[: whole_order.index(marker)]
                    if node.tag == T + "milestone" and node.get("unit") == "stanza"
                ]
                if not active_groups or active_groups[-1] is not group_marker:
                    raise ValueError("Stanza scope closes before its own part")
            for end in block.xpath(
                ".//tei:milestone[@unit='prayer-part' or @unit='stanza'][not(@corresp)]",
                namespaces=NS,
            ):
                if whole_order.index(end) > whole_order.index(
                    markers[0]
                ) and _content_follows(end, block):
                    raise ValueError("Source words follow a marked part terminator")
            preamble = list(block)[: block.index(markers[0])]
            if (block.text or "").strip() or any(
                node.tag != T + "milestone"
                or node.get("unit") != "stanza"
                or (node.tail or "").strip()
                for node in preamble
            ):
                raise ValueError("Words or context precede the first source part")
            for marker, part in zip(markers, group["parts"], strict=True):
                if set(marker.attrib) != {"unit", "corresp"} or len(marker):
                    raise ValueError(
                        "Part marker carries unreviewed identity or semantics"
                    )
                if not _marked_part_has_words(marker, block):
                    raise ValueError("A canonical part cannot contain only metadata")
                matches = caller.xpath(
                    ".//j:transclude[@target=$target]",
                    namespaces=NS,
                    target=part["source"] + "@" + project,
                )
                if len(matches) != 1:
                    raise ValueError("Part requires exactly one service occurrence")
                call = matches[0]
                if call.get("type", "external") != "external" or call.get("targetEnd"):
                    raise ValueError("Marked parts require complete external calls")
                if call.getparent().tag not in BLOCKS:
                    raise ValueError("Marked caller must preserve its original row")
                row = call.getparent()
                allowed = {T + name for name in ("note", "pb", "milestone")} | {
                    JT + name
                    for name in (
                        "conditional",
                        "endConditional",
                        "declare",
                        "endDeclare",
                    )
                }
                if (row.text or "").strip() or any(
                    (node is not call and node.tag not in allowed)
                    or (node.tail or "").strip()
                    for node in row
                ):
                    raise ValueError("Caller row contains unreviewed literal words")
                call.set("target", part["target"] + "@" + project)
                calls.append(call)
                expected_prefix = record.get("caption_prefixes", {}).get(part["source"])
                next_node = marker.getnext()
                if expected_prefix is not None:
                    if (marker.tail or "").strip():
                        raise ValueError("Source words precede the guarded caption")
                    prefix = []
                    for tag in (JT + "conditional", T + "note", JT + "endConditional"):
                        if next_node is None or next_node.tag != tag:
                            raise ValueError("Guarded caption prefix changed")
                        prefix.append(next_node)
                        next_node = next_node.getnext()
                    if any((node.tail or "").strip() for node in prefix):
                        raise ValueError("Caption relocation would move prayer words")
                    if (
                        prefix[1].get("type") != "description"
                        or prefix[1].get("{http://www.w3.org/XML/1998/namespace}id")
                        is not None
                        or prefix[1].get("target") is not None
                        or prefix[1].get("targetEnd") is not None
                        or prefix[1].xpath(
                            ".//tei:ref|.//tei:ptr|.//tei:anchor|.//j:transclude|.//*[@xml:id]",
                            namespaces=NS,
                        )
                    ):
                        raise ValueError(
                            "Caption relocation requires a local speaker label"
                        )
                    conditional_id = prefix[0].get(
                        "{http://www.w3.org/XML/1998/namespace}id"
                    )
                    if (
                        not conditional_id
                        or prefix[-1].get("target") != "#" + conditional_id
                    ):
                        raise ValueError("Caption guard does not close its own scope")
                    if caller.xpath(
                        "//*[@xml:id=$id]", namespaces=NS, id=conditional_id
                    ):
                        raise ValueError("Caption ID already exists in the caller")
                    if any(
                        "#" + conditional_id in value.split()
                        for node in provider.iter()
                        if node is not prefix[-1]
                        for value in node.attrib.values()
                    ):
                        raise ValueError(
                            "Moved caption has an unreviewed local reference"
                        )
                    moves.append((call, prefix))
                if len(group["parts"]) == 1:
                    _drop(marker)
                else:
                    marker.set("corresp", part["target"])
            # End each child before the next whole stanza. Parent markers stay
            # separate, so the two children never truncate their enclosing unit.
            if len(group["parts"]) == 2:
                for old_end in block.xpath(
                    ".//tei:milestone[@unit='prayer-part'][not(@corresp)]",
                    namespaces=NS,
                ):
                    if dict(old_end.attrib) != {"unit": "prayer-part"} or len(old_end):
                        raise ValueError("Old part terminator has unreviewed semantics")
                    _drop(old_end)
                parent = block.getparent()
                parent.insert(
                    parent.index(block) + 1,
                    etree.Element(T + "milestone", unit="prayer-part"),
                )
        for call, prefix in moves:
            for node in prefix:
                # Whitespace belongs to its original text position. Leave that
                # tail there, and move the entire guarded caption's elements.
                tail, node.tail = node.tail, None
                previous, parent = node.getprevious(), node.getparent()
                parent.remove(node)
                if previous is None:
                    parent.text = (parent.text or "") + (tail or "")
                else:
                    previous.tail = (previous.tail or "") + (tail or "")
                call.addprevious(node)
        if whole.xpath(
            ".//j:conditional|.//j:declare|.//tei:note[@type='description' or @type='instruction']",
            namespaces=NS,
        ):
            raise ValueError("Unreviewed contextual content remains in pure provider")
        expected_caption_keys = set(record.get("caption_prefixes", {}))
        if expected_caption_keys != {
            part["source"]
            for group in groups
            for part in group["parts"]
            if part["source"] in expected_caption_keys
        }:
            raise ValueError("Caption binding does not name a reviewed part")
        unmap = record.get("unmap_quotation_contexts", [])
        if len(unmap) != len(set(unmap)):
            raise ValueError("Duplicate quotation-context binding")
        for identity in unmap:
            matches = whole.xpath(
                ".//tei:milestone[@corresp=$identity]", namespaces=NS, identity=identity
            )
            if len(matches) != 1 or matches[0].get("unit") not in {"chapter", "verse"}:
                raise ValueError("Quotation context is not one chapter/verse milestone")
            del matches[0].attrib["corresp"]
            retired.add(identity)
        for binding in specification["callers"][language].get("annotation_targets", []):
            matches = caller.xpath(
                ".//tei:standOff/tei:note[@target=$old]",
                namespaces=NS,
                old=binding["before"],
            )
            if len(matches) != 1:
                raise ValueError("Annotation differs from its reviewed binding")
            if binding["after"] not in {target + "@" + project for target in targets}:
                raise ValueError("Annotation must retain a reviewed part attachment")
            matches[0].set("target", binding["after"])
        if any(
            token.startswith("urn:x-opensiddur:text:siddur:")
            for node in whole.iter()
            for token in (node.get("corresp") or "").split()
        ):
            raise ValueError("Unmapped structural text remains in provider")
        receipts.append(
            {
                "language": language,
                "groups": len(groups),
                "parts": len(calls),
                "moved_captions": len(moves),
            }
        )
    _check_retired_references(originals, changed, retired)
    return sorted(changed.items()), {"work": work, "witnesses": receipts}
