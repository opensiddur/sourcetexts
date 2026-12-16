"""Hash-bound final metadata amendments, after source association is complete.

The caller supplies reviewed bindings; this module does not infer provenance
from namespaces or silently repair an identity. A stale document rejects the
whole amendment before any tree is changed.
"""

import hashlib
import re

from lxml import etree

from .authoring import remove_identity_source_attributes


def remap_text_references(
    root,
    mappings,
    *,
    exact=False,
    namespaces=("prayer", "poem"),
    mirror_conditions=True,
):
    """Apply explicit canonical identity changes to XML reference fields only.

    This does not infer genre, change words, or authenticate a snapshot. Callers
    must verify historical bytes before normalizing them. Descendants and witness
    qualifiers retain their suffixes; unrelated longer incipits are untouched.
    Reject ambiguous or chained rules before changing any field.
    Structural spellings require an explicit siddur-only opt-in and never infer
    corresponding condition identities.
    """
    from opensiddur.common.urn_registry import COMPONENT_RE, parse_urn

    allowed = frozenset(namespaces)
    if not allowed or not (allowed <= {"prayer", "poem"} or allowed == {"siddur"}):
        raise ValueError("Reference mapping requires an explicit supported namespace")
    if allowed == {"siddur"} and mirror_conditions:
        raise ValueError("Structural mappings must not infer condition identities")
    rules = tuple(mappings.items())
    for old, new in rules:
        for value in (old, new):
            if not isinstance(value, str):
                raise ValueError("Identity amendment URNs must be strings")
            urn = parse_urn(value)
            if (
                urn.type != "text"
                or urn.namespace not in allowed
                or not urn.path
                or any(not COMPONENT_RE.fullmatch(part) for part in urn.path)
                or str(urn) != value
                or urn.project is not None
                or urn.fragment is not None
                or value.endswith("/")
            ):
                raise ValueError("Identity amendment requires plain liturgical URNs")
    for old, new in rules:
        for other, _ in rules:
            if not exact and old != other and old.startswith(other + "/"):
                raise ValueError("Overlapping identity amendment roots")
            if new == other or new.startswith(other + "/"):
                raise ValueError("Chained identity amendments are ambiguous")

    def token(value):
        condition = value.startswith("urn:x-opensiddur:condition:")
        if condition and not mirror_conditions:
            return value
        text = value.replace(":condition:", ":text:", 1) if condition else value
        for old, new in rules:
            if text == old or (
                text.startswith(old)
                and text[len(old) : len(old) + 1]
                in ({"@", "#"} if exact else {"/", "@", "#"})
            ):
                text = new + text[len(old) :]
                break
        return text.replace(":text:", ":condition:", 1) if condition else text

    def references(value):
        return re.sub(r"\S+", lambda match: token(match.group()), value)

    count = 0
    for node in root.iter():
        for key in ("corresp", "target", "targetEnd", "source", "ref", "ana"):
            before = node.get(key)
            if before is not None and (after := references(before)) != before:
                node.set(key, after)
                count += 1
        if (
            node.tag == "{http://www.tei-c.org/ns/1.0}idno"
            and node.get("type") == "urn"
            and node.text
            and (after := references(node.text)) != node.text
        ):
            node.text = after
            count += 1
    return count


def amend_structural_references(documents, records):
    """Apply reviewed structural spelling changes after authenticated replay.

    Full pre/postimages and exact changed-field counts bind the transaction.
    Only explicit siddur URI mappings are allowed; condition identities and
    recitation text are never inferred or changed. Preflight every copy before
    changing any input document.
    """
    documents = list(documents)
    roots = {str(path): root for path, root in documents}
    if len(roots) != len(documents) or len({id(r) for r in roots.values()}) != len(
        roots
    ):
        raise ValueError("Duplicate structural amendment document")
    prepared, selected, count = [], set(), 0
    for record in records:
        path = record["path"]
        if path in selected or path not in roots:
            raise ValueError("Duplicate or missing structural amendment document")
        selected.add(path)
        root = roots[path]
        if (
            root.getparent() is not None
            or hashlib.sha256(etree.tostring(root, method="c14n")).hexdigest()
            != record["before_c14n_sha256"]
        ):
            raise ValueError("Stale structural amendment preimage")
        probe = etree.fromstring(etree.tostring(root))
        t = "{http://www.tei-c.org/ns/1.0}"
        before_body = root.find("./" + t + "text/" + t + "body")
        after_body = probe.find("./" + t + "text/" + t + "body")
        if before_body is None or after_body is None:
            raise ValueError("Structural amendment requires a text body")
        changed = remap_text_references(
            probe,
            record["mappings"],
            namespaces=("siddur",),
            mirror_conditions=False,
        )
        if "".join(before_body.itertext()) != "".join(after_body.itertext()):
            raise ValueError("Structural amendment changed literal text")
        if (
            type(record["changed_fields"]) is not int
            or changed != record["changed_fields"]
            or changed <= 0
            or hashlib.sha256(etree.tostring(probe, method="c14n")).hexdigest()
            != record["after_c14n_sha256"]
        ):
            raise ValueError("Structural amendment differs from reviewed result")
        prepared.append((path, probe))
        count += changed
    for path, probe in prepared:
        root = roots[path]
        root.attrib.clear()
        root.attrib.update(probe.attrib)
        root.text, root.tail = probe.text, probe.tail
        root[:] = list(probe)
    return count


def amend_identity_sources(documents, records, *, restore=False):
    """Apply reviewed identity-source removals to (relative path, root) pairs.

    Each record has ``path``, ``before_c14n_sha256`` and ``bindings`` containing
    zero-based ``element`` ordinals and exact ``source`` values. Ordinals alone
    are insufficient: the canonical XML preimage binds the complete document,
    including words, pointing, scope markers and attribute values.
    ``restore=True`` requires a reviewed ``after_c14n_sha256`` too, and restores
    the intermediate association attributes before replaying the original recipe.
    Neither direction is allowed to accept an unrelated or partly changed tree.
    """
    documents = list(documents)
    roots = {}
    root_ids = set()
    for path, root in documents:
        if root.getparent() is not None:
            raise ValueError("Amendment requires complete document roots")
        key = str(path)
        if key in roots:
            raise ValueError(f"Duplicate amendment document: {key}")
        if id(root) in root_ids:
            raise ValueError("Duplicate amendment root")
        root_ids.add(id(root))
        roots[key] = root
    prepared = []
    selected = set()
    for record in records:
        key = record["path"]
        if key in selected:
            raise ValueError(f"Duplicate amendment record: {key}")
        selected.add(key)
        if key not in roots:
            raise ValueError(f"Missing amendment document: {key}")
        root = roots[key]
        digest = hashlib.sha256(etree.tostring(root, method="c14n")).hexdigest()
        expected = "after_c14n_sha256" if restore else "before_c14n_sha256"
        if digest != record[expected]:
            raise ValueError(f"Stale source-amendment preimage: {key}")
        elements = list(root.iter())
        bindings = []
        for binding in record["bindings"]:
            index = binding["element"]
            if type(index) is not int or index < 0 or index >= len(elements):
                raise ValueError(f"Invalid source-amendment ordinal: {key}")
            bindings.append((elements[index], binding["source"]))
        # Validate on a copy so a later bad binding cannot partially amend the
        # caller's trees. The helper checks ownership and protected provenance.
        probe = etree.fromstring(etree.tostring(root))
        probe_elements = list(probe.iter())
        probe_bindings = [
            (probe_elements[b["element"]], b["source"]) for b in record["bindings"]
        ]
        if restore:
            for node, source in probe_bindings:
                if node.get("source") is not None:
                    raise ValueError(f"Source already present in restoration: {key}")
                node.set("source", source)
            # Validate restored provenance with exactly the forward safeguards.
            restored = etree.tostring(probe, method="c14n")
            remove_identity_source_attributes(probe, probe_bindings)
            if hashlib.sha256(restored).hexdigest() != record["before_c14n_sha256"]:
                raise ValueError(f"Restoration differs from reviewed preimage: {key}")
        else:
            remove_identity_source_attributes(probe, probe_bindings)
            if (
                "after_c14n_sha256" in record
                and hashlib.sha256(etree.tostring(probe, method="c14n")).hexdigest()
                != record["after_c14n_sha256"]
            ):
                raise ValueError(f"Amendment differs from reviewed result: {key}")
        prepared.append((root, bindings))
    count = 0
    for root, bindings in prepared:
        if restore:
            for node, source in bindings:
                node.set("source", source)
            count += len(bindings)
        else:
            count += remove_identity_source_attributes(root, bindings)
    return count


def amend_caption_attributes(documents, records):
    """Apply reviewed role/type corrections while retaining reusable captions.

    Full document pre/postimages bind every word, choice, source link and scope.
    Only an inline speaker note's role identity or normative description type
    can change. No role deletion, spoken-word annotation or namespace inference
    is supported. Check all records on copies before mutating any input tree.
    """
    documents = list(documents)
    roots = {str(path): root for path, root in documents}
    if len(roots) != len(documents) or len({id(r) for r in roots.values()}) != len(
        roots
    ):
        raise ValueError("Duplicate caption amendment document")
    prepared, selected = [], set()
    t = "{http://www.tei-c.org/ns/1.0}"
    role = re.compile(
        r"urn:x-opensiddur:instruction:role/[a-z][a-z_]*(?:/[a-z][a-z_]*)*"
    )
    for record in records:
        key = record["path"]
        if key in selected or key not in roots:
            raise ValueError("Duplicate or missing caption amendment document")
        selected.add(key)
        root = roots[key]
        if root.getparent() is not None or root.tag != t + "TEI":
            raise ValueError("Caption amendment requires a whole document")
        if (
            hashlib.sha256(etree.tostring(root, method="c14n")).hexdigest()
            != record["before_c14n_sha256"]
        ):
            raise ValueError("Stale caption amendment preimage")
        probe = etree.fromstring(etree.tostring(root))
        nodes = list(probe.iter())
        changes, seen = [], set()
        for binding in record["bindings"]:
            index, attribute = binding["element"], binding["attribute"]
            if (
                type(index) is not int
                or index < 0
                or index >= len(nodes)
                or (index, attribute) in seen
            ):
                raise ValueError("Invalid or duplicate caption amendment binding")
            seen.add((index, attribute))
            node = nodes[index]
            before, after = binding["before"], binding["after"]
            if (
                node.tag != t + "note"
                or node.get("type") not in {"description", "instruction"}
                or not any(a.tag == t + "body" for a in node.iterancestors())
                or any(
                    a.tag in {t + "standOff", t + "note"} for a in node.iterancestors()
                )
                or not (
                    role.fullmatch(node.get("corresp", ""))
                    or (
                        attribute == "corresp"
                        and before is None
                        and node.get("corresp") is None
                        and node.get("type") == "description"
                    )
                )
                or not "".join(node.itertext()).strip()
                or node.get("target") is not None
                or node.get("targetEnd") is not None
                or any(
                    child.tag
                    not in {
                        t + name
                        for name in (
                            "choice",
                            "abbr",
                            "expan",
                            "sic",
                            "corr",
                            "orig",
                            "reg",
                            "foreign",
                            "seg",
                            "hi",
                            "lb",
                            "pc",
                            "num",
                        )
                    }
                    for child in node.iterdescendants()
                )
                or node.get(attribute) != before
                or before == after
            ):
                raise ValueError("Unsafe or stale speaker caption binding")
            if attribute == "corresp":
                if not isinstance(after, str) or not role.fullmatch(after):
                    raise ValueError(
                        "Speaker caption requires a reusable role identity"
                    )
            elif attribute == "type":
                if (before, after) != ("instruction", "description"):
                    raise ValueError("Unsupported speaker caption type correction")
            else:
                raise ValueError("Unsupported speaker caption attribute")
            changes.append((index, attribute, after))
        for index, attribute, after in changes:
            nodes[index].set(attribute, after)
        if (
            hashlib.sha256(etree.tostring(probe, method="c14n")).hexdigest()
            != record["after_c14n_sha256"]
        ):
            raise ValueError("Caption amendment differs from its reviewed result")
        prepared.append((root, changes))
    count = 0
    for root, changes in prepared:
        nodes = list(root.iter())
        for index, attribute, after in changes:
            nodes[index].set(attribute, after)
            count += 1
    return count


def amend_caption_notes(documents, records):
    """Apply authenticated caption repairs without patching prayer words.

    The three supported shapes preserve exact caption branches, separators,
    non-role attributes and the outside tail. Only an explicitly evidenced
    plain-note transcription correction can change letters. All documents are
    preflighted on copies before changing any caller's tree.
    """
    from copy import deepcopy

    from opensiddur.common.urn_registry import COMPONENT_RE, parse_urn

    t = "{http://www.tei-c.org/ns/1.0}"
    role = re.compile(
        r"urn:x-opensiddur:instruction:role/[a-z][a-z_]*(?:/[a-z][a-z_]*)*"
    )
    documents = list(documents)
    roots = {str(path): root for path, root in documents}
    if len(roots) != len(documents) or len({id(r) for r in roots.values()}) != len(
        roots
    ):
        raise ValueError("Duplicate caption repair document")

    def digest(node):
        return hashlib.sha256(
            etree.tostring(node, method="c14n", with_tail=False)
        ).hexdigest()

    def signature(node, *, with_tail=True):
        # Compare expanded names, not inherited namespace declarations. The
        # complete postimage still binds serialization and namespace context.
        return (
            node.tag,
            tuple(sorted(node.attrib.items())),
            node.text,
            node.tail if with_tail else None,
            tuple(signature(child) for child in node),
        )

    def safe_note(note):
        return (
            note.tag == t + "note"
            and note.get("type") == "description"
            and (note.get("corresp") is None or role.fullmatch(note.get("corresp", "")))
            and any(a.tag == t + "body" for a in note.iterancestors())
            and not any(
                a.tag in {t + "standOff", t + "note"} for a in note.iterancestors()
            )
            and not any(
                k in note.attrib
                for k in (
                    "target",
                    "targetEnd",
                    "{http://www.w3.org/XML/1998/namespace}id",
                )
            )
            and bool("".join(note.itertext()).strip())
            and all(
                n.tag
                in {
                    t + "choice",
                    t + "abbr",
                    t + "expan",
                    t + "foreign",
                    t + "hi",
                    t + "seg",
                    t + "lb",
                    t + "pc",
                    t + "num",
                }
                for n in note.iterdescendants()
            )
        )

    prepared, selected, count = [], set(), 0
    for record in records:
        path = record["path"]
        if path in selected or path not in roots:
            raise ValueError("Duplicate or missing caption repair document")
        selected.add(path)
        root = roots[path]
        if (
            root.getparent() is not None
            or root.tag != t + "TEI"
            or digest(root) != record["before_c14n_sha256"]
        ):
            raise ValueError("Stale caption repair preimage")
        probe = deepcopy(root)
        nodes, bound, seen = list(probe.iter()), [], set()
        for binding in record["bindings"]:
            index = binding["element"]
            if (
                type(index) is not int
                or index < 0
                or index >= len(nodes)
                or index in seen
            ):
                raise ValueError("Invalid or duplicate caption repair ordinal")
            seen.add(index)
            original = nodes[index]
            if (
                not safe_note(original)
                or digest(original) != binding["before_node_c14n_sha256"]
            ):
                raise ValueError("Unsafe or stale caption repair note")
            if any(
                original in n.iterancestors() or n in original.iterancestors()
                for n, _ in bound
            ):
                raise ValueError("Overlapping caption repairs")
            fragment = binding["after_fragment_xml"]
            if not isinstance(fragment, str) or "<!" in fragment or "<?" in fragment:
                raise ValueError("Unsafe caption repair fragment")
            try:
                wrapper = etree.fromstring(
                    ("<fragment>" + fragment + "</fragment>").encode(),
                    etree.XMLParser(resolve_entities=False, no_network=True),
                )
            except etree.XMLSyntaxError as exc:
                raise ValueError("Malformed caption repair fragment") from exc
            replacement = list(wrapper)
            if (
                wrapper.text is not None
                or not replacement
                or replacement[-1].tail is not None
            ):
                raise ValueError("Unexpected caption fragment whitespace")
            kind = binding["kind"]
            expected = {
                "correct_transcription": [t + "note"],
                "split_caption": [t + "note", t + "note"],
                "extract_caller": [t + "note", t + "ref"],
            }
            if kind not in expected or [n.tag for n in replacement] != expected[kind]:
                raise ValueError("Unsupported caption repair shape")
            note_attrs = {k: v for k, v in original.attrib.items() if k != "corresp"}
            for note in (n for n in replacement if n.tag == t + "note"):
                if {
                    k: v for k, v in note.attrib.items() if k != "corresp"
                } != note_attrs or not role.fullmatch(note.get("corresp", "")):
                    raise ValueError("Caption repair changed attributes or lost role")
            if kind == "correct_transcription":
                change = binding.get("allowed_reading_change", {})
                if (
                    len(original)
                    or len(replacement[0])
                    or set(change) != {"before", "after", "evidence_sha256"}
                    or not isinstance(change["evidence_sha256"], str)
                    or not re.fullmatch(r"[a-f0-9]{64}", change["evidence_sha256"])
                    or original.text != change["before"]
                    or replacement[0].text != change["after"]
                    or change["before"] == change["after"]
                ):
                    raise ValueError("Unproved caption reading correction")
            else:
                if "allowed_reading_change" in binding:
                    raise ValueError(
                        "Reading correction not allowed in caption scope repair"
                    )
                if kind == "split_caption":
                    if (
                        len(original)
                        or any(len(n) for n in replacement)
                        or not all(n.text for n in replacement)
                    ):
                        raise ValueError("Split requires two plain caption clauses")
                    if (
                        original.text
                        != replacement[0].text
                        + (replacement[0].tail or "")
                        + replacement[1].text
                        or replacement[0].tail != "\n"
                    ):
                        raise ValueError("Caption split changed text or separator")
                else:
                    note, ref = replacement
                    target = binding["reference_target"]
                    try:
                        urn = parse_urn(target)
                    except (ValueError, TypeError) as exc:
                        raise ValueError("Invalid caption caller destination") from exc
                    if (
                        urn.type != "text"
                        or urn.namespace != "siddur"
                        or urn.project != path.split("/", 1)[0]
                        or not urn.path
                        or any(not COMPONENT_RE.fullmatch(part) for part in urn.path)
                        or str(urn) != target
                        or urn.fragment is not None
                    ):
                        raise ValueError(
                            "Caption caller requires an existing same-edition place"
                        )
                    if (
                        dict(ref.attrib) != {"target": target}
                        or len(ref)
                        or ref.text != "*)"
                        or note.tail != " "
                    ):
                        raise ValueError("Caption caller changed text or destination")
                    restored = deepcopy(note)
                    restored.tail = None
                    if len(restored):
                        restored[-1].tail = (restored[-1].tail or "") + " *)"
                    else:
                        restored.text = (restored.text or "") + " *)"
                    restored.attrib.clear()
                    restored.attrib.update(original.attrib)
                    if signature(restored, with_tail=False) != signature(
                        original, with_tail=False
                    ):
                        raise ValueError(
                            "Caption caller changed the label or its branches"
                        )
            replacement[-1].tail = original.tail
            bound.append((original, replacement))
        for original, replacement in bound:
            parent = original.getparent()
            index = parent.index(original)
            parent.remove(original)
            for offset, node in enumerate(replacement):
                parent.insert(index + offset, node)
        if digest(probe) != record["after_c14n_sha256"]:
            raise ValueError("Caption repair differs from reviewed postimage")
        prepared.append((root, probe))
        count += len(bound)
    for root, probe in prepared:
        root.attrib.clear()
        root.attrib.update(probe.attrib)
        root.text, root.tail = probe.text, probe.tail
        root[:] = list(probe)
    return count


def _scripture_intervals(body):
    """Bind existing Scripture references to their actual document event ranges."""
    t = "{http://www.tei-c.org/ns/1.0}"
    events, starts, ends = [], {}, {}

    def walk(node):
        starts[node] = len(events)
        events.append(None)
        if node.text:
            events.append(node.text)
        for child in node:
            walk(child)
            if child.tail:
                events.append(child.tail)
        ends[node] = len(events)
        events.append(None)

    walk(body)
    nodes = list(body.iter())

    def span(node):
        start, end = starts[node], ends[node]
        if node.tag == t + "milestone":
            unit = node.get("unit")
            following = next(
                (
                    other
                    for other in nodes
                    if starts[other] > start
                    and other.tag == t + "milestone"
                    and (
                        other.get("unit") == unit
                        or (unit == "verse" and other.get("unit") == "chapter")
                    )
                ),
                None,
            )
            container = next(
                (a for a in node.iterancestors() if a.tag == t + "div"), body
            )
            end = starts[following] if following is not None else ends[container]
        return start, end

    return events, span, starts


def amend_scripture_ownership(documents, records):
    """Remove only reviewed self-attributions already owned by Bible references.

    This deliberately separate API does not weaken identity-source protection
    for genuine Scripture quotations. Each selected node has a full-document
    pre/postimage, its own hash and explicit existing canonical owner guards.
    No owner, correspondence, scope or text is created or changed. A standalone
    verse lacking canonical ownership must first undergo a factoring review.
    """
    documents = list(documents)
    roots = {str(path): root for path, root in documents}
    if len(roots) != len(documents) or len({id(r) for r in roots.values()}) != len(
        roots
    ):
        raise ValueError("Duplicate Scripture amendment document")
    t = "{http://www.tei-c.org/ns/1.0}"
    bible = re.compile(
        r"urn:x-opensiddur:text:bible:[a-z][a-z0-9_]*(?:/[1-9][0-9]*){1,2}"
    )

    def unsafe_context(node):
        return any(
            a.tag in {t + "note", t + "head"}
            or a.get("type") == "adaptation"
            or any(
                value.startswith(
                    ("urn:x-opensiddur:text:prayer:", "urn:x-opensiddur:text:poem:")
                )
                for value in a.get("corresp", "").split()
            )
            for a in (node, *node.iterancestors())
        )

    prepared, selected = [], set()
    for record in records:
        key = record["path"]
        if key in selected or key not in roots:
            raise ValueError("Duplicate or missing Scripture amendment document")
        selected.add(key)
        root = roots[key]
        if (
            root.getparent() is not None
            or hashlib.sha256(etree.tostring(root, method="c14n")).hexdigest()
            != record["before_c14n_sha256"]
        ):
            raise ValueError("Stale Scripture amendment preimage")
        probe = etree.fromstring(etree.tostring(root))
        nodes = list(probe.iter())
        bodies = probe.findall("./" + t + "text/" + t + "body")
        if len(bodies) != 1:
            raise ValueError("Scripture amendment requires one body")
        body = bodies[0]
        events, span, starts = _scripture_intervals(body)
        changes, seen = [], set()
        for binding in record["bindings"]:
            index = binding["element"]
            if (
                type(index) is not int
                or index < 0
                or index >= len(nodes)
                or index in seen
            ):
                raise ValueError("Invalid or duplicate Scripture amendment ordinal")
            seen.add(index)
            node, source = nodes[index], binding["source"]
            if (
                node.tag not in {t + "milestone", t + "seg"}
                or body not in node.iterancestors()
                or not isinstance(source, str)
                or not bible.fullmatch(source)
                or node.get("source") != source
                or node.get("type") != binding["type_before"]
                or node.get("type") not in {None, "quotation"}
                or (node.get("type") == "quotation" and node.tag != t + "seg")
                or unsafe_context(node)
                or hashlib.sha256(etree.tostring(node, method="c14n")).hexdigest()
                != binding["node_c14n_sha256"]
            ):
                raise ValueError("Unsafe or stale Scripture ownership binding")
            start, end = span(node)
            if not any(s is not None and s.strip() for s in events[start:end]):
                raise ValueError("Scripture ownership requires literal recitation text")
            if any(
                start <= position < end
                and child.tag == "{http://jewishliturgy.org/ns/jlptei/2}transclude"
                for child, position in starts.items()
            ):
                raise ValueError("Scripture ownership cannot infer transcluded words")
            guards = binding["owners"]
            if not guards:
                raise ValueError("Scripture attribution lacks a canonical owner")
            owned_ranges = []
            for guard in guards:
                owner_index, uri = guard["element"], guard["corresp"]
                if type(owner_index) is not int or not 0 <= owner_index < len(nodes):
                    raise ValueError("Invalid Scripture owner ordinal")
                owner = nodes[owner_index]
                if (
                    body not in owner.iterancestors()
                    or unsafe_context(owner)
                    or owner.get("corresp") != uri
                    or not isinstance(uri, str)
                    or not bible.fullmatch(uri)
                    or (owner.get("unit") or etree.QName(owner).localname)
                    != guard["unit"]
                    or not (
                        source == uri
                        or source.startswith(uri + "/")
                        or uri.startswith(source + "/")
                    )
                ):
                    raise ValueError("Scripture owner differs from reviewed reference")
                a, z = span(owner)
                if not ((a <= start and end <= z) or (start <= a and z <= end)):
                    raise ValueError("Scripture owner does not cover the selected span")
                words = " ".join(
                    "".join(s for s in events[a:z] if s is not None).split()
                )
                if (
                    hashlib.sha256(words.encode()).hexdigest()
                    != guard["scope_text_sha256"]
                ):
                    raise ValueError(
                        "Scripture owner text differs from its reviewed scope"
                    )
                owned_ranges.append((a, z))
            if any(
                word is not None
                and word.strip()
                and not any(a <= position < z for a, z in owned_ranges)
                for position, word in enumerate(events[start:end], start)
            ):
                raise ValueError(
                    "Canonical Scripture owners leave selected words uncovered"
                )
            changes.append(index)
        for index in changes:
            node = nodes[index]
            del node.attrib["source"]
            if node.get("type") == "quotation":
                del node.attrib["type"]
        if (
            hashlib.sha256(etree.tostring(probe, method="c14n")).hexdigest()
            != record["after_c14n_sha256"]
        ):
            raise ValueError("Scripture ownership differs from its reviewed result")
        prepared.append((root, changes))
    count = 0
    for root, changes in prepared:
        nodes = list(root.iter())
        for index in changes:
            node = nodes[index]
            del node.attrib["source"]
            if node.get("type") == "quotation":
                del node.attrib["type"]
            count += 1
    return count
