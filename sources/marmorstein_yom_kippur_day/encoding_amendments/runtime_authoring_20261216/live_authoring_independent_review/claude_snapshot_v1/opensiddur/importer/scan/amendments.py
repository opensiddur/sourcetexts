"""Semantic metadata operations for current source authoring decisions.

Selectors and expected attributes identify the operation; review receipts are
not runtime inputs. Preflight every operation before mutating caller trees.
"""

import re
import unicodedata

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


def _selected_node(root, binding):
    """Resolve one explicit source selector; never use a global element ordinal."""
    selector = binding.get("xpath")
    if not isinstance(selector, str) or not selector.startswith("/tei:TEI/"):
        raise ValueError("Metadata binding requires an absolute source XPath")
    nodes = root.xpath(selector, namespaces={
        "tei": "http://www.tei-c.org/ns/1.0",
        "j": "http://jewishliturgy.org/ns/jlptei/2",
    })
    if len(nodes) != 1 or not isinstance(nodes[0], etree._Element):
        raise ValueError("Metadata selector is missing or ambiguous: " + selector)
    return nodes[0]


def caption_key(text):
    """Identify a role-bearing label while allowing pointing and punctuation edits."""
    return "".join(
        c.lower() for c in unicodedata.normalize("NFD", text) if c.isalpha()
    )


def _check_caption(node, binding):
    expected = binding.get("caption")
    if not expected or caption_key("".join(node.itertext())) != expected:
        raise ValueError("Speaker caption words differ from their role binding")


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
        if root.getparent() is not None:
            raise ValueError("Structural amendment requires a whole document")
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
        prepared.append((path, probe))
        count += changed
    for path, probe in prepared:
        root = roots[path]
        root.attrib.clear()
        root.attrib.update(probe.attrib)
        root.text, root.tail = probe.text, probe.tail
        root[:] = list(probe)
    return count


def amend_identity_sources(documents, records):
    """Remove explicitly classified association attributes, preserving quotations.

    Current source selectors and expected provenance are checked on copies before
    any mutation. Words, Name wrappers and unrelated corrections are not frozen.
    """
    documents = list(documents)
    roots = {str(path): root for path, root in documents}
    if len(roots) != len(documents) or len({id(r) for r in roots.values()}) != len(roots):
        raise ValueError("Duplicate attribution document")
    prepared, seen = [], set()
    for record in records:
        key = record["path"]
        if key in seen or key not in roots:
            raise ValueError("Duplicate or missing attribution document")
        seen.add(key)
        root = roots[key]
        if root.getparent() is not None:
            raise ValueError("Attribution requires a whole document")
        bindings = [(_selected_node(root, b), b["source"]) for b in record["bindings"]]
        probe = etree.fromstring(etree.tostring(root))
        remove_identity_source_attributes(probe, [
            (_selected_node(probe, b), b["source"]) for b in record["bindings"]
        ])
        prepared.append((root, bindings))
    return sum(remove_identity_source_attributes(root, bindings) for root, bindings in prepared)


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
        probe = etree.fromstring(etree.tostring(root))
        nodes = list(probe.iter())
        changes, seen = [], set()
        for binding in record["bindings"]:
            index = nodes.index(_selected_node(probe, binding))
            attribute = binding["attribute"]
            if (index, attribute) in seen:
                raise ValueError("Duplicate caption amendment binding")
            seen.add((index, attribute))
            node = nodes[index]
            _check_caption(node, binding)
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
        ):
            raise ValueError("Stale caption repair preimage")
        probe = deepcopy(root)
        nodes, bound, seen = list(probe.iter()), [], set()
        for binding in record["bindings"]:
            index = nodes.index(_selected_node(probe, binding))
            if index in seen:
                raise ValueError("Duplicate caption repair selector")
            seen.add(index)
            original = nodes[index]
            _check_caption(original, binding)
            if not safe_note(original):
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
                "extract_caller": [t + "note", t + "pc"],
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
                    or set(change) != {"before", "after"}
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
                    note, caller = replacement
                    if (
                        "reference_target" in binding
                        or caller.attrib
                        or len(caller)
                        or caller.text != "*)"
                        or note.tail != " "
                    ):
                        raise ValueError(
                            "Caption caller must remain literal punctuation"
                        )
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
        if root.getparent() is not None:
            raise ValueError("Scripture amendment requires a whole document")
        probe = etree.fromstring(etree.tostring(root))
        nodes = list(probe.iter())
        bodies = probe.findall("./" + t + "text/" + t + "body")
        if len(bodies) != 1:
            raise ValueError("Scripture amendment requires one body")
        body = bodies[0]
        events, span, starts = _scripture_intervals(body)
        changes, seen = [], set()
        for binding in record["bindings"]:
            index = nodes.index(_selected_node(probe, binding))
            if index in seen:
                raise ValueError("Duplicate Scripture amendment selector")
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
                uri = guard["corresp"]
                owner = _selected_node(probe, guard)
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
