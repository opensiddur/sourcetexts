"""Reusable scan-to-JLPTEI authoring and structural checks.

Edition wording, identifiers, page labels and layout decisions belong to callers.
These operations accept synthetic text/data and are covered independently of books.
"""

import re
import unicodedata
from copy import deepcopy

from lxml import etree

from opensiddur.importer.util.block_milestones import hoist_block_milestones
from opensiddur.importer.util.divine_names import mark_divine_names
from opensiddur.importer.util.internet_archive import page_image_url

TEI = "http://www.tei-c.org/ns/1.0"
J = "http://jewishliturgy.org/ns/jlptei/2"
XML = "{http://www.w3.org/XML/1998/namespace}"


def element(parent, name, text=None, **attributes):
    tag = f"{{{J if name.startswith('j:') else TEI}}}{name.split(':')[-1]}"
    node = etree.SubElement(parent, tag, attributes)
    node.text = text
    return node


def marker(parent, urn):
    element(parent, "milestone", unit="stanza", corresp=urn)


def choice(parent, abbr, expan):
    node = element(parent, "choice")
    element(node, "abbr", abbr)
    element(node, "expan", expan)
    return node


def italicize(parent, phrases):
    """Apply supplied emphasis spans without changing the documentary words."""
    original = parent.text or ""
    locations = []
    for phrase in phrases:
        position = original.find(phrase)
        if position < 0:
            raise ValueError(f"Missing printed emphasis phrase: {phrase}")
        locations.append((position, phrase))
    locations.sort()
    if not locations:
        return
    parent.text = original[: locations[0][0]]
    for i, (position, phrase) in enumerate(locations):
        hi = element(parent, "hi", phrase, rend="italic")
        end = locations[i + 1][0] if i + 1 < len(locations) else len(original)
        hi.tail = original[position + len(phrase) : end]


def source_inline_events(root):
    """Main-text events of an inline source, excluding annotations and settings.

    Selectable readings are boundaries: the caller cannot assume which branch
    supplies neighbouring words. Notes retain their place but not their content
    in this main-text view; their tails still belong to the surrounding text.
    """
    t, j = "{" + TEI + "}", "{" + J + "}"
    if root.tag in {t + "note", t + "fs", t + "standOff"}:
        return
    if root.tag in {t + "choice", j + "option"}:
        yield "boundary", root, None
        return
    yield "start", root, None
    if isinstance(root.tag, str) and root.text:
        yield "text", root, "text"
    for child in root:
        yield from source_inline_events(child)
        if child.tail:
            yield "text", child, "tail"


def join_maqaf_linebreaks(root):
    """Join physical wraps through inline markup without crossing text blocks.

    An annotation is its own text stream; its words never enter the enclosing
    prayer. Empty page/verse markers remain in place while the surrounding text
    fields supply the logical joining context. Selectable readings stay separate.
    """
    t, j = "{" + TEI + "}", "{" + J + "}"
    blocks = {
        t + name
        for name in (
            "text",
            "front",
            "body",
            "back",
            "div",
            "p",
            "ab",
            "lg",
            "l",
            "head",
            "note",
            "rdg",
            "lem",
            "choice",
            "sic",
            "corr",
            "abbr",
            "expan",
            "orig",
            "reg",
        )
    } | {j + name for name in ("option", "read", "written")}

    def flush(fields):
        text = "".join(getattr(node, field) for node, field in fields)
        field_starts = []
        cursor = 0
        for node, field in fields:
            field_starts.append(cursor)
            cursor += len(getattr(node, field))
        removed = set()
        for match in re.finditer(r"(?<=־)[ \t]*(?:\r\n|\r|\n)[ \t\r\n]*", text):
            newline = match.start() + re.search(r"[\r\n]", match.group()).start()
            newline_field_start = max(
                start for start in field_starts if start <= newline
            )
            # A preceding field's trailing spaces are authored, even when
            # pretty formatting adds a newline in the next field. Within the
            # newline's own field, indentation is part of the physical wrap.
            start = max(match.start(), newline_field_start)
            removed.update(range(start, match.end()))
        offset = 0
        for node, field in fields:
            value = getattr(node, field)
            if removed:
                setattr(
                    node,
                    field,
                    "".join(c for i, c in enumerate(value, offset) if i not in removed),
                )
            offset += len(value)
        fields.clear()

    def visit(node, fields):
        if isinstance(node.tag, str) and node.text:
            fields.append((node, "text"))
        for child in node:
            if child.tag == t + "fs":
                # Setting values are metadata, never neighbouring prayer words.
                pass
            elif child.tag == t + "note":
                own = []
                visit(child, own)
                flush(own)
            elif child.tag in blocks:
                flush(fields)
                own = []
                visit(child, own)
                flush(own)
            else:
                visit(child, fields)
            if child.tail:
                fields.append((child, "tail"))

    scopes = [
        node
        for node in root.iter(t + "text", t + "standOff")
        if not any(
            parent.tag in {t + "text", t + "standOff"}
            for parent in node.iterancestors()
        )
    ] or [root]
    for scope in scopes:
        fields = []
        visit(scope, fields)
        flush(fields)


def remove_identity_source_attributes(root, bookkeeping=()):
    """Remove explicitly classified identity attributes after association passes.

    ``bookkeeping`` supplies (element, expected source) pairs from reviewed
    association evidence. No tag, namespace or matching correspondence alone
    establishes that a source is bookkeeping. Unselected attributes are untouched.
    All bindings are checked before mutation; quotation/adaptation spans and
    scriptural or multiple-source attributions cannot be removed by this API.
    """
    t = "{" + TEI + "}"
    selected = list(bookkeeping)
    seen = set()
    for node, source in selected:
        if node in seen:
            raise ValueError("Duplicate identity-source binding")
        seen.add(node)
        if not any(parent.tag == t + "text" for parent in node.iterancestors()):
            raise ValueError("Identity-source binding must be in document text")
        if node.getroottree().getroot() is not root.getroottree().getroot():
            raise ValueError("Identity-source binding belongs to another document")
        if (
            node.get("source") != source
            or len(source.split()) != 1
            or not source.startswith("urn:x-opensiddur:text:")
            or source.startswith("urn:x-opensiddur:text:bible:")
            or any(
                ancestor.tag == t + "seg"
                and ancestor.get("type") in {"quotation", "adaptation"}
                for ancestor in (node, *node.iterancestors())
            )
        ):
            raise ValueError("Unsafe or stale identity-source binding")
    for node, _ in selected:
        del node.attrib["source"]
    return len(selected)


def normalized_xml(root, *, normalize_unicode=True):
    """Normalize source glyphs while preserving binding spaces before phrase dots.

    Physical line-wrap whitespace immediately after a maqaf is removed from
    logical text; all other line breaks and explicit layout markers remain.
    A unit that is a whole paragraph or stanza has its milestones put outside the block
    (see `hoist_block_milestones`), so a transclusion of it keeps the block. `root` itself
    is not changed. With ``normalize_unicode=False`` the text keeps the code points it
    was built from. Every name of God is marked with the shared marker
    (`opensiddur.importer.util.divine_names`).
    """
    root = deepcopy(root)
    hoist_block_milestones(root)
    mark_divine_names(root)
    xml = etree.tostring(root, encoding="unicode", pretty_print=True)
    if normalize_unicode:
        # Formatting can itself add whitespace between inline-only children.
        # Reflow the formatted tree and do not pretty-print it a second time.
        tail = root.tail
        root.tail = None
        formatted = etree.fromstring(
            etree.tostring(root, encoding="utf-8", pretty_print=True)
        )
        join_maqaf_linebreaks(formatted)
        formatted.tail = tail
        xml = etree.tostring(formatted, encoding="unicode", pretty_print=False) + "\n"
        xml = "\u00a0".join(
            unicodedata.normalize("NFKD", part) for part in xml.split("\u00a0")
        )
    return xml.replace(" ·", "\u00a0·")


def append_words(parent, words):
    if len(parent):
        parent[-1].tail = (parent[-1].tail or "") + words
    else:
        parent.text = (parent.text or "") + words


def numbered_words(parent, text, decisions, *, word_writer=append_words):
    """Write explicitly identified source numbers, preserving their literal spelling.

    Each decision supplies text, a positive integer value, and an exact occurrence
    count (one by default). No word is guessed to be a number from its letters.
    """
    if not isinstance(decisions, list):
        raise ValueError("Source number decisions must be a list")
    spans = []
    for decision in decisions:
        if not isinstance(decision, dict) or set(decision) - {"text", "value", "count"}:
            raise ValueError("Unexpected source number fields")
        literal, value, count = (
            decision.get("text"),
            decision.get("value"),
            decision.get("count", 1),
        )
        if (
            not isinstance(literal, str)
            or not literal
            or type(value) is not int
            or value < 1
            or type(count) is not int
            or count < 1
        ):
            raise ValueError(
                "Source numbers require literal text, value and exact count"
            )
        matches = list(
            re.finditer(
                r"(?<![\w\u0591-\u05f4])"
                + re.escape(literal)
                + r"(?![\w\u0591-\u05f4])",
                text,
            )
        )
        if len(matches) != count:
            raise ValueError("Source number occurrence is absent or ambiguous")
        spans.extend((m.start(), m.end(), value) for m in matches)
    spans.sort()
    if any(a[1] > b[0] for a, b in zip(spans, spans[1:])):
        raise ValueError("Source number decisions overlap")
    offset = 0
    for start, end, value in spans:
        word_writer(parent, text[offset:start])
        element(parent, "num", text[start:end], value=str(value))
        offset = end
    word_writer(parent, text[offset:])


def mixed_words(parent, words):
    """Wrap Hebrew spans explicitly inside English text."""
    for part in re.split(
        r"([\u0590-\u05ff](?:[\u0590-\u05ff ·\s]*[\u0590-\u05ff])?)", words
    ):
        if re.search(r"[\u05d0-\u05ea]", part):
            element(parent, "foreign", part).set(XML + "lang", "he")
        else:
            append_words(parent, part)


def words_with_notes(parent, words, notes, lang):
    """Place each printed footnote at its recorded anchor, exactly once."""
    rest = words
    for note in notes:
        anchor = unicodedata.normalize("NFKD", note["anchor"])
        if anchor not in rest:
            raise ValueError(f"Footnote anchor absent: {anchor!r}")
        before, rest = rest.split(anchor, 1)
        append_words(parent, before + anchor)
        node = element(parent, "note", type="commentary")
        if lang == "he" and re.search("[A-Za-z]", note["text"]):
            first, following = note["text"].split("\n", 1)
            p = element(node, "p")
            p.set(XML + "lang", "en")
            mixed_words(p, first)
            element(node, "p", following)
        elif "\n" in note["text"]:
            # Each printed line of a multi-paragraph note is its own paragraph, with the
            # emphasis the print gives it.
            italic = note.get("italic", [])
            for phrase in italic:
                if not any(
                    phrase in paragraph for paragraph in note["text"].split("\n")
                ):
                    raise ValueError(f"Missing printed emphasis phrase: {phrase}")
            for paragraph in note["text"].split("\n"):
                p = element(node, "p")
                if lang == "en" and re.search(r"[\u05d0-\u05ea]", paragraph):
                    mixed_words(p, paragraph)
                else:
                    p.text = paragraph
                    italicize(p, [phrase for phrase in italic if phrase in paragraph])
        elif lang == "en" and re.search(r"[\u05d0-\u05ea]", note["text"]):
            node.set(XML + "lang", "en")
            mixed_words(node, note["text"])
        else:
            node.text = note["text"]
    append_words(parent, rest)


def poetic_lines(node, fragments, rule, *, page_break):
    """Keep semantic verse lines across scan boundaries and mark terminal refrains."""
    stops = rule["line_stops"]
    line = None
    for i, fragment in enumerate(fragments):
        data = fragment["he"]
        if i:
            page_break(
                line if line is not None else node, data["scan"], data["printed_page"]
            )
        remaining_notes = list(fragment["notes"]["he"])
        for words in re.findall(
            r"[^"
            + re.escape(stops)
            + r"]+["
            + re.escape(stops)
            + r"][\]\)]?|[^"
            + re.escape(stops)
            + r"]+$",
            data["text"],
        ):
            words = words.strip()
            # A phrase dot is printed apart from the word, but must not wrap alone.
            words = re.sub(r" +(?=·$)", "\u00a0", words)
            if not words:
                continue
            if line is None:
                line = element(node, "l")
                line.tail = " "
            notes = [note for note in remaining_notes if note["anchor"] in words]
            for note in notes:
                remaining_notes.remove(note)
            refrain = rule.get("refrain")
            match = (
                re.search(
                    re.escape(refrain) + r"\s*[" + re.escape(stops) + r"]$", words
                )
                if refrain
                else None
            )
            if match:
                words_with_notes(line, words[: match.start()], notes, "he")
                element(line, "seg", words[match.start() :], type="refrain")
            else:
                words_with_notes(line, words, notes, "he")
            if words.rstrip("])")[-1] in stops:
                line = None
            elif not data.get("join_next"):
                append_words(line, " ")
        if remaining_notes:
            raise ValueError("Poetry footnote anchor crosses a verse boundary")


def wrap_hebrew(node):
    """Wrap Hebrew in English body text as well as its apparatus."""
    for parent in list(node.iter()):
        if parent.get(XML + "lang") == "he" or parent.tag == f"{{{TEI}}}foreign":
            continue
        if parent.text and re.search("[\u05d0-\u05ea]", parent.text):
            words = parent.text
            parent.text = None
            temporary = etree.Element("temporary")
            mixed_words(temporary, words)
            parent.text = temporary.text
            for index, child in enumerate(list(temporary)):
                parent.insert(index, child)
        for child in list(parent):
            if child.tail and re.search("[\u05d0-\u05ea]", child.tail):
                words = child.tail
                child.tail = None
                temporary = etree.Element("temporary")
                mixed_words(temporary, words)
                child.tail = temporary.text
                for index, following in enumerate(
                    list(temporary), parent.index(child) + 1
                ):
                    parent.insert(index, following)


def check_poetry(unit, rule):
    """Audit structure separately: identical prose words must not pass as poetry."""
    lines = unit.findall(f"{{{TEI}}}lg/{{{TEI}}}l")
    if unit.findall(f"{{{TEI}}}p") or len(lines) != rule["line_count"]:
        raise ValueError("Poetry verse structure differs from scan adjudication")
    refrains = unit.findall(f'.//{{{TEI}}}seg[@type="refrain"]')
    if len(refrains) != rule.get("refrain_count", 0):
        raise ValueError("Poetry refrain count differs from scan adjudication")
    for refrain in refrains:
        words = "".join(refrain.itertext())
        if (
            words.rstrip("·׃ ").strip() != rule["refrain"]
            or refrain.getparent().tag != f"{{{TEI}}}l"
            or refrain.getnext() is not None
            or (refrain.tail or "").strip()
        ):
            raise ValueError("Poetry refrain must end its verse exactly once")


CODEX = "urn:x-opensiddur:contributor:opensiddur.org/codex"
CC0 = "http://www.creativecommons.org/publicdomain/zero/1.0"


def tei_document(
    lang,
    project,
    urn,
    title,
    edition,
    *,
    transcription="AI-assisted image transcription",
    title_lang=None,
):
    """A JLPTEI document whose header describes one file of a scan digitization.

    The file is `urn` in `project`, credited to Codex for `transcription` and markup,
    and released under CC0. Returns the root, which has no ``tei:text`` yet, and its
    empty ``tei:sourceDesc``.
    """
    root = etree.Element(
        f"{{{TEI}}}TEI", nsmap={"tei": TEI, "j": J}, attrib={XML + "lang": lang}
    )
    desc = element(element(root, "teiHeader"), "fileDesc")
    titles = element(desc, "titleStmt")
    heading = element(titles, "title", title, type="main")
    if title_lang is not None:
        heading.set(XML + "lang", title_lang)
    for key, description in [("trc", transcription), ("mrk", "JLPTEI markup")]:
        responsibility = element(titles, "respStmt")
        element(responsibility, "resp", description, key=key)
        element(responsibility, "name", "Codex", ref=CODEX)
    element(element(desc, "editionStmt"), "edition", edition)
    publication = element(desc, "publicationStmt")
    element(
        element(publication, "distributor"),
        "ref",
        "Open Siddur Project",
        target="https://opensiddur.org",
    )
    element(publication, "idno", urn + "@" + project, type="urn")
    element(
        element(publication, "availability", status="free"),
        "licence",
        "Creative Commons Zero (Public Domain Dedication)",
        target=CC0,
    )
    return root, element(desc, "sourceDesc")


def source_pointer(source, target, *, scope=None):
    """A ``tei:bibl`` in `source` pointing at the source record `target`.

    `scope` is ``(unit, first, last)``, the part of the source the file holds.
    """
    bibl = element(source, "bibl")
    element(bibl, "ptr", target=target)
    if scope is not None:
        unit, first, last = scope
        element(bibl, "biblScope", unit=unit, **{"from": first, "to": last})
    return bibl


#: The speaker roles' URNs (specs/SIDDUR_URN_SCHEME.md, "Speaker roles").
ROLE = "urn:x-opensiddur:instruction:role/"


def rubric_note(parent, lang, text=None, *, kind="instruction", **attributes):
    """A rubric: a ``tei:note`` of type `kind` (instruction or description) in `lang`.

    `text`, when given, is the note's whole text; otherwise the caller writes it.
    """
    note = element(parent, "note", text, type=kind, **attributes)
    note.set(XML + "lang", lang)
    return note


def role_note(parent, role, lang, text=None, **attributes):
    """A speaker label: a description note whose ``@corresp`` names the `role` URN."""
    return rubric_note(
        parent, lang, text, kind="description", corresp=ROLE + role, **attributes
    )


def page_break(
    parent, identifier, scan, *, printed=None, ed=None, xml_id=None, size="medium"
):
    """A ``tei:pb`` linked to the one-based `scan` of Internet Archive item `identifier`.

    `printed` is the page number printed on the page, `ed` the edition (and context) the
    break belongs to, and `size` the image size of the facsimile link ("" for the original).
    A page without a printed number gets no ``n``; the facsimile link still marks the new
    scan. A blank number is refused.
    """
    if printed is not None and not str(printed).strip():
        raise ValueError("A page break's printed page number cannot be blank")
    attributes = {} if ed is None else {"ed": ed}
    attributes["facs"] = page_image_url(identifier, scan - 1, size=size)
    if printed is not None:
        attributes["n"] = printed
    mark = element(parent, "pb", **attributes)
    if xml_id is not None:
        mark.set(XML + "id", xml_id)
    return mark


def features(parent, fs_type, values):
    """One ``tei:fs`` of `fs_type` with a feature per (name, value) in `values`.

    A bool is binary, a string a symbol and anything else numeric.
    """
    structure = element(parent, "fs", type=fs_type)
    for name, value in values.items():
        feature = element(structure, "f")
        feature.set("name", name)
        if isinstance(value, bool):
            element(feature, "binary", value=str(value).lower())
        elif isinstance(value, str):
            element(feature, "symbol", value=value)
        else:
            element(feature, "numeric", value=str(value))
    return structure


def feature_structures(parent, structures):
    """Append feature structures, or ``j:all``/``j:any``/``j:none``/``j:one`` of them.

    Each structure is ``{"type": fs_type, "features": {name: value}}`` or
    ``{"operator": name, "conditions": [structures]}``.
    """
    for structure in structures:
        if "operator" in structure:
            if structure["operator"] not in ("all", "any", "none", "one"):
                raise ValueError("Unknown condition operator")
            feature_structures(
                element(parent, "j:" + structure["operator"]), structure["conditions"]
            )
            continue
        features(parent, structure["type"], structure["features"])


def declaration(parent, identity, structures):
    """A ``j:declare`` of `structures` (see `feature_structures`)."""
    node = element(parent, "j:declare")
    node.set(XML + "id", identity)
    feature_structures(node, structures)
    return node


def conditional(parent, identity, structures=(), **attributes):
    """A ``j:conditional`` on `structures` (see `feature_structures`)."""
    node = element(parent, "j:conditional", **attributes)
    node.set(XML + "id", identity)
    feature_structures(node, structures)
    return node


def conditional_scope(parent, identity, present, *, fs_type, feature):
    """Start a boolean scope; callers own its edition-specific feature name."""
    return conditional(
        parent, identity, [{"type": fs_type, "features": {feature: bool(present)}}]
    )


def printed_text(node, separator=""):
    """The printed branches of source choices, excluding corrections and expansions."""
    parts = []

    def walk(current):
        if current.text:
            parts.append(current.text)
        for child in current:
            if child.tag not in (f"{{{TEI}}}corr", f"{{{TEI}}}expan"):
                walk(child)
            if child.tail:
                parts.append(child.tail)

    walk(node)
    return separator.join(parts)


def _locate(documents, spec, span, kind):
    """The one text position a correction or editorial note names: (root, node, attribute, start).

    A spec names its `file` (``project/file.xml``) and the `before`/`after` text around `span`
    in one text node (the whole of it, with `exact`), or `follows`: the end of the string value
    of the element whose tail it begins. Text inside an earlier correction is never matched.
    Optional `xpath` narrows the search to a single TEI element (including its
    descendants), for identical printed passages whose occurrence matters.
    It must match exactly once, so an entry never lands twice or goes stale silently.
    """
    root = documents.get(spec["file"])
    if root is None:
        raise ValueError(f"{kind} {spec['id']}: no document {spec['file']}")
    before, after = spec.get("before", ""), spec.get("after", "")
    target = before + span + after
    matches = []
    corrected = {f"{{{TEI}}}sic", f"{{{TEI}}}corr"}
    scope = root
    if "xpath" in spec:
        selected = root.xpath(spec["xpath"], namespaces={"tei": TEI, "j": J})
        if (
            not isinstance(selected, list)
            or len(selected) != 1
            or not isinstance(selected[0], etree._Element)
        ):
            raise ValueError(f"{kind} {spec['id']}: xpath must select one element")
        scope = selected[0]
    for node in scope.iter():
        if not isinstance(node.tag, str):
            continue
        inside = node.tag in corrected or any(
            a.tag in corrected for a in node.iterancestors()
        )
        for attribute in ("text", "tail"):
            if "xpath" in spec and node is scope and attribute == "tail":
                continue  # The selected element's tail belongs outside its scope.
            if inside and (attribute == "text" or node.tag not in corrected):
                continue
            value = getattr(node, attribute)
            if not value:
                continue
            if "follows" in spec:
                if (
                    attribute == "tail"
                    and value.startswith(target)
                    and "".join(node.itertext()).endswith(spec["follows"])
                ):
                    matches.append((node, attribute, len(before)))
            elif spec.get("exact"):
                if value == target:
                    matches.append((node, attribute, len(before)))
            elif value.count(target) == 1:
                matches.append((node, attribute, value.index(target) + len(before)))
            elif value.count(target) > 1:
                matches.extend([None, None])
    if len(matches) != 1 or matches[0] is None:
        raise ValueError(
            f"{kind} {spec['id']}: {len(matches)} places match in {spec['file']}"
        )
    return (root,) + matches[0]


def _insert_at(node, attribute, start, end, new):
    """Put `new` where characters start..end of node.text/.tail were, keeping the rest."""
    value = getattr(node, attribute)
    new.tail = value[end:]
    setattr(node, attribute, value[:start])
    if attribute == "text":
        node.insert(0, new)
    else:
        parent = node.getparent()
        parent.insert(parent.index(node) + 1, new)


def apply_corrections(documents, corrections):
    """Mark each recorded misprint as tei:choice/tei:sic + tei:corr in its document.

    `documents` maps a project-relative path to its root. Each correction gives the printed
    `sic` and its `corr`, located as `_locate` describes.
    """
    for correction in corrections:
        _, node, attribute, start = _locate(
            documents, correction, correction["sic"], "Correction"
        )
        choice_node = etree.Element(f"{{{TEI}}}choice")
        element(choice_node, "sic", correction["sic"] or None)
        element(choice_node, "corr", correction["corr"] or None)
        _insert_at(node, attribute, start, start + len(correction["sic"]), choice_node)


def apply_editorial_notes(documents, notes):
    """Add each editorial note as a standoff tei:note on an anchor at its place in the text.

    A note gives its `text` (English; Hebrew in it is marked as such) and is placed after the
    `before` text, located as `_locate` describes. Notes are found through the anchor, so they
    print only where a book lists the project under its annotations.
    """
    for note in notes:
        root, node, attribute, start = _locate(documents, note, "", "Editorial note")
        anchor = etree.Element(f"{{{TEI}}}anchor")
        anchor.set(XML + "id", "editorial_" + note["id"].replace("-", "_"))
        _insert_at(node, attribute, start, start, anchor)
        standoff = root.find(f'{{{TEI}}}standOff[@type="notes"]')
        if standoff is None:
            standoff = etree.SubElement(root, f"{{{TEI}}}standOff", type="notes")
        editorial = element(
            standoff, "note", type="editorial", target="#" + anchor.get(XML + "id")
        )
        editorial.set(XML + "lang", "en")
        mixed_words(editorial, note["text"])


class WouldChangeExisting(ValueError):
    """Writing would change or remove files that already exist."""


def _canonical(text):
    """Canonical XML, ignoring only known structural-container indentation.

    Whitespace between inline children can separate words or punctuation. Keep
    it in mixed or unknown content, including explicit xml:space preservation.
    Return None if `text` is not XML.
    """
    try:
        parser = etree.XMLParser(remove_blank_text=False)
        root = etree.fromstring(text.encode("utf-8"), parser)
    except etree.XMLSyntaxError:
        return None
    t = "{" + TEI + "}"
    # These TEI header/metadata containers have discrete element-only fields.
    metadata = {
        t + name
        for name in (
            "TEI",
            "teiHeader",
            "fileDesc",
            "titleStmt",
            "editionStmt",
            "publicationStmt",
            "sourceDesc",
            "encodingDesc",
            "profileDesc",
            "respStmt",
            "availability",
            "standOff",
        )
    }
    containers = {
        t + name
        for name in ("text", "front", "body", "back", "div", "lg", "list", "listBibl")
    }
    blocks = containers | {
        t + name
        for name in ("head", "p", "ab", "l", "item", "bibl", "note", "milestone", "pb")
    }
    for node in root.iter():
        if node.tag not in metadata | containers:
            continue
        space = next(
            (
                ancestor.get(XML + "space")
                for ancestor in (node, *node.iterancestors())
                if ancestor.get(XML + "space") is not None
            ),
            None,
        )
        if space == "preserve":
            continue
        if re.search(r"[^ \t\r\n]", node.text or "") or any(
            re.search(r"[^ \t\r\n]", child.tail or "") for child in node
        ):
            continue
        if node.tag in containers and any(
            isinstance(child.tag, str) and child.tag not in blocks for child in node
        ):
            continue
        if node.text:
            node.text = None
        for child in node:
            if child.tail:
                child.tail = None
    return etree.tostring(root, method="c14n2")


def _same(existing, text):
    if existing == text:
        return True
    canonical = _canonical(existing)
    return canonical is not None and canonical == _canonical(text)


def refuse_changes(prepared, obsolete_paths=()):
    """The `prepared` ((path, text) pairs) that would change nothing on disk; raise
    WouldChangeExisting instead if writing them or removing `obsolete_paths` would change an
    existing file.

    For importers whose committed output holds more than they can regenerate, so that a run
    reproduces what it owns and cannot silently discard the rest. An existing XML file that
    differs only in declaration, attribute order or indentation inside known TEI
    element-only containers is equivalent. Mixed or unknown content and explicit
    xml:space preservation retain whitespace significance.
    Comparing with what is on disk now, not with a recorded hash, means a legitimate later
    edit never makes the importer refuse to run; it only keeps the edit from being
    overwritten unawares.
    """
    unchanged, changed = [], []
    for path, text in prepared:
        if path.exists():
            same = _same(path.read_text(encoding="utf-8"), text)
            (unchanged if same else changed).append(path)
    changed += [path for path in obsolete_paths if path.exists()]
    if changed:
        raise WouldChangeExisting(
            "Refusing to change existing files (pass --overwrite to replace them, then "
            "keep only the changes you want):\n" + "\n".join(map(str, sorted(changed)))
        )
    return unchanged


def write_documents(
    documents,
    *,
    validator,
    obsolete_paths=(),
    overwrite=True,
):
    """Validate the complete generated set before writing or removing any files.

    With ``overwrite=False``, refuse (writing nothing) when the set would change or remove
    an existing file: see :func:`refuse_changes`. Either way, a file that is already
    equivalent (differing only in declaration, attribute order or indentation in
    known TEI element-only containers) is left as it is. Meaningful mixed-content
    whitespace is a content change, including when overwrite is enabled.
    """
    from opensiddur.importer.util.validation import validate, validate_many

    prepared = []
    if validator is validate:
        prepared = [(path, normalized_xml(root)) for path, root in documents]
        results = validate_many([xml for _, xml in prepared])
        for (path, _), (valid, errors) in zip(prepared, results, strict=True):
            if not valid:
                raise ValueError(f"{path}: " + "\n".join(errors))
    else:
        # Custom validators retain their call order and short-circuit behavior.
        for path, root in documents:
            xml = normalized_xml(root)
            valid, errors = validator(xml)
            if not valid:
                raise ValueError(f"{path}: " + "\n".join(errors))
            prepared.append((path, xml))
    if not overwrite:
        unchanged = set(refuse_changes(prepared, obsolete_paths))
        written = [path for path, _ in prepared]
        for path, xml in prepared:
            if path not in unchanged:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(xml, encoding="utf-8")
        return written
    for path, xml in prepared:
        if path.exists() and _same(path.read_text(encoding="utf-8"), xml):
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(xml, encoding="utf-8")
    for path in obsolete_paths:
        path.unlink(missing_ok=True)
    return [path for path, _ in prepared]
