"""Render the reviewed opening installment of daytime Shacharit Selichot."""

from copy import deepcopy

from lxml import etree

from opensiddur.importer.scan.authoring import (
    XML,
    _insert_at,
    _locate,
    apply_editorial_notes,
)

from . import PROJECTS, ROOT_URN
from .continuation import main as build_continuation
from .continuation import service_document
from .repetition import source_witness
from .repetition_before_selichot import SERVICE_URN as PREVIOUS_SERVICE

BATCH = "batches/selichot_s206_s261"
SERVICE_URN = ROOT_URN + "/shacharit/selichot_opening"
SERVICE_STEM = "selichot_opening_service"


def append_canonical_wrappers(documents, recipe, project_directory):
    """Select a compound prayer's regional wording without gating its sources."""
    result = list(documents)
    units = {unit["stem"]: unit for unit in recipe["units"]}
    paths = {path for path, _ in result}
    identities = set()
    for wrapper in recipe.get("canonical_wrappers", []):
        if set(wrapper) != {"stem", "urn", "source_key", "title"}:
            raise ValueError(
                "Canonical wrapper requires its exact reviewed specification"
            )
        identity = wrapper["urn"]
        if (
            not identity.startswith("urn:x-opensiddur:text:prayer:")
            or identity in identities
        ):
            raise ValueError("Canonical wrapper must identify one distinct prayer")
        identities.add(identity)
        unit = units[wrapper["source_key"]]
        if unit["urn"] == identity and unit.get("map_root", True):
            raise ValueError("Canonical wrapper would duplicate its literal provider")
        order = deepcopy(
            [item for item in recipe["order"] if item["key"] == wrapper["source_key"]]
        )
        if not order:
            raise ValueError(
                "Canonical wrapper requires the prayer's actual source order"
            )
        for item in order:
            for key in (
                "group",
                "heading",
                "heading_alignment_corresp",
                "heading_resp",
                "instructions",
                "instructions_after",
                "align_parts",
            ):
                item.pop(key, None)
            for span in item.get("ranges", []):
                for key in ("alignment_corresp", "instructions", "instructions_after"):
                    span.pop(key, None)
                for part in span.get("parts", []):
                    part.pop("role", None)
                    part.pop("instructions", None)
        # Regional variant labels stay with the composition's choices. Cantor
        # roles and other place-specific directions stay in the service spine.
        composition = {"title": wrapper["title"], "units": [unit], "order": order}
        for lang in unit["languages"]:
            path = project_directory / PROJECTS[lang] / (wrapper["stem"] + ".xml")
            if path in paths:
                raise ValueError("Canonical wrapper would overwrite a source document")
            paths.add(path)
            result.append(
                (path, service_document(composition, lang, service_urn=identity))
            )
    result = append_verse_projections(result, recipe, project_directory)
    attribute_source_suffixes(result, recipe, project_directory)
    mark_source_acrostics(result, recipe, project_directory)
    attach_performance_labels(result, recipe, project_directory)
    attach_editorial_source_notes(result, recipe, project_directory)
    bind_source_phrases(result, recipe, project_directory)
    join_documentary_quotations(result, recipe, project_directory)
    lift_service_roles(result, project_directory)
    wrap_documentary_cycles(result, recipe, project_directory)
    separate_documentary_reprises(result, project_directory)
    align_documentary_condition_captions(result, recipe, project_directory)
    relocate_documentary_notes(result, recipe, project_directory)
    return attach_documentary_captions(result, recipe, project_directory)


def _remove_preserving_tail(node):
    parent, previous = node.getparent(), node.getprevious()
    if node.tail:
        if previous is None:
            parent.text = (parent.text or "") + node.tail
        else:
            previous.tail = (previous.tail or "") + node.tail
    parent.remove(node)


def _source_page_at(node, field):
    """Resume the scanned page inside a separately reusable source range."""
    t = "{http://www.tei-c.org/ns/1.0}"
    pages = list(node.iter(t + "pb")) if field == "tail" else []
    if not pages:
        pages = node.xpath(
            "preceding::tei:pb[@facs][1]",
            namespaces={"tei": t[1:-1]},
        )
    pages = [page for page in pages if page.get("facs")]
    if not pages:
        raise ValueError("Reusable scanned source range has no source page")
    return etree.Element(
        t + "pb",
        attrib={
            key: value
            for key, value in pages[-1].attrib.items()
            if key != "{http://www.w3.org/XML/1998/namespace}id"
        },
    )


def _marker_at(scope, offset, unit, corresp=None):
    t = "{http://www.tei-c.org/ns/1.0}"
    node, field, start = _field_at(scope, offset, 0)
    if (
        field == "text"
        and start == 0
        and node.tag == "{http://jewishliturgy.org/ns/jlptei/2}divineName"
    ):
        previous = node.getprevious()
        node, field = (
            (node.getparent(), "text") if previous is None else (previous, "tail")
        )
        if getattr(node, field) is None:
            setattr(node, field, "")
        start = len(getattr(node, field))
    page = _source_page_at(node, field) if corresp else None
    marker = etree.Element(t + "milestone", unit=unit)
    if corresp:
        marker.set("corresp", corresp)
        if unit == "half-verse":
            marker.set("n", corresp.rsplit("/", 1)[-1])
    _insert_at(node, field, start, start, marker)
    if page is not None:
        page.tail, marker.tail = marker.tail, None
        marker.addnext(page)
    return marker


def append_verse_projections(documents, recipe, project_directory):
    """Expose a full verse crossing performance turns without reciting it twice."""
    t = "{http://www.tei-c.org/ns/1.0}"
    result = list(documents)
    roots = {path: root for path, root in result}
    for spec in recipe.get("canonical_verse_projections", []):
        for lang, project in PROJECTS.items():
            path = project_directory / project / (spec["stem"] + ".xml")
            if path in roots:
                raise ValueError("Verse projection would overwrite a source file")
            source = roots[project_directory / project / (spec["source_key"] + ".xml")]
            pieces = source.xpath(
                "//tei:text//tei:seg[@type='quotation' and @source=$verse]",
                namespaces={"tei": t[1:-1]},
                verse=spec["verse"],
            )
            if len(pieces) != 2:
                raise ValueError("Verse projection requires two exact quoted pieces")
            root = deepcopy(source)
            for notes in list(root.findall(t + "standOff")):
                root.remove(notes)
            body = root.find(t + "text/" + t + "body")
            body.clear()
            division = etree.SubElement(body, t + "div", corresp=spec["context"])
            root.find(
                t + "teiHeader/" + t + "fileDesc/" + t + "publicationStmt/" + t + "idno"
            ).text = spec["context"] + "@" + project
            quotes, paragraphs = [], []
            for piece in pieces:
                quote = deepcopy(piece)
                quote.tail = " "
                for marker in list(quote.iter(t + "milestone")):
                    _remove_preserving_tail(marker)
                paragraph = etree.SubElement(division, t + "p")
                paragraph.append(quote)
                quotes.append(quote)
                paragraphs.append(paragraph)
            chapter = etree.Element(
                t + "milestone", unit="chapter", corresp=spec["context"] + "/chapter"
            )
            chapter.set("source", spec["verse"].rsplit("/", 1)[0])
            paragraphs[0].insert(0, chapter)
            paragraphs[0].insert(
                1, etree.Element(t + "milestone", unit="verse", corresp=spec["verse"])
            )
            paragraphs[0].insert(
                2,
                etree.Element(
                    t + "milestone",
                    unit="half-verse",
                    n="a",
                    corresp=spec["verse"] + "/a",
                ),
            )
            text = "".join(value for _, _, value in _inline_text_fields(quotes[1]))
            cut = text.find(spec["second_half_starts"][lang])
            if cut <= 0 or text.find(spec["second_half_starts"][lang], cut + 1) >= 0:
                raise ValueError(
                    "Verse projection needs one evidenced half-verse boundary"
                )
            _marker_at(quotes[1], cut, "half-verse", spec["verse"] + "/b")
            _marker_at(quotes[1], cut, "verse-part")
            _marker_at(quotes[1], 0, "verse-part", spec["verse"] + "/adonai_adonai")
            for unit in ("half-verse", "verse", "chapter"):
                etree.SubElement(paragraphs[-1], t + "milestone", unit=unit)
            result.append((path, root))
            roots[path] = root
    # The already printed opening of verse7 is a registered pair of subverses,
    # not another complete verse provider. Only its initial literal printing maps.
    for spec in recipe.get("canonical_subverse_printings", []):
        for lang, project in PROJECTS.items():
            root = roots[project_directory / project / (spec["source_key"] + ".xml")]
            [quote] = root.xpath(
                "//tei:text//tei:seg[@type='quotation' and @source=$verse]",
                namespaces={"tei": t[1:-1]},
                verse=spec["verse"],
            )
            text = "".join(value for _, _, value in _inline_text_fields(quote))
            from unicodedata import normalize

            comparable = normalize("NFD", text)
            needle = normalize("NFD", spec["last_part_starts"][lang])
            if len(comparable) != len(text):
                raise ValueError(
                    "Subverse boundary needs explicit decomposition mapping"
                )
            cut = comparable.find(needle)
            if cut <= 0 or comparable.find(needle, cut + 1) >= 0:
                raise ValueError("Subverse requires one evidenced literal boundary")
            _marker_at(quote, len(text), "verse-part")
            _marker_at(quote, cut, "verse-part", spec["verse"] + "/venakeh")
            _marker_at(quote, 0, "verse-part", spec["verse"] + "/notzer_chesed")
    return result


def main(argv=None):
    return build_continuation(
        argv,
        batch_name=BATCH,
        service_urn=SERVICE_URN,
        service_stem=SERVICE_STEM,
        after=PREVIOUS_SERVICE,
        source_renderer=source_witness,
        document_amender=append_canonical_wrappers,
    )


def relocate_documentary_notes(documents, recipe, project_directory):
    """Anchor source captions at their documentary positions, outside prayer words."""
    namespace = "{http://www.tei-c.org/ns/1.0}"
    by_path = {
        str(path.relative_to(project_directory)): root for path, root in documents
    }
    for spec in recipe.get("source_annotations", []):
        root = by_path[spec["file"]]
        text = root.find(namespace + "text")
        matches = [
            note
            for note in text.iter(namespace + "note")
            if note.get(XML + "lang") == spec["language"]
            and note.get("facs") == spec["facs"]
            and "".join(note.itertext()) == spec["text"]
        ]
        if len(matches) != 1:
            raise ValueError(
                f"Source caption {spec['id']} requires one exact documentary occurrence; "
                f"found {len(matches)}"
            )
        note = matches[0]
        if root.xpath("//*[@xml:id=$identity]", identity=spec["id"]):
            raise ValueError("Source caption anchor identity already exists")
        anchor = etree.Element(namespace + "anchor")
        anchor.set(XML + "id", spec["id"])
        anchor.tail, note.tail = note.tail, None
        note.getparent().replace(note, anchor)
        note.set("target", "#" + spec["id"])
        note.set("type", "commentary")
        notes = root.find(namespace + "standOff[@type='notes']")
        if notes is None:
            notes = etree.Element(namespace + "standOff", type="notes")
            root.insert(list(root).index(text), notes)
        notes.append(note)
    return documents


def align_documentary_condition_captions(documents, recipe, project_directory):
    """Align counterpart labels without changing their conditional-note semantics."""
    t = "{http://www.tei-c.org/ns/1.0}"
    j = "{http://jewishliturgy.org/ns/jlptei/2}"
    roots = {path: root for path, root in documents}
    for number, item in enumerate(recipe["order"]):
        labels = item.get("condition_labels", [])
        if not all(
            any(language in label["witnesses"] for label in labels)
            for language in PROJECTS
        ):
            continue
        for project in PROJECTS.values():
            root = roots[project_directory / project / (SERVICE_STEM + ".xml")]
            matches = root.xpath(
                "//j:conditional[@xml:id=$identity]",
                namespaces={"j": j[1:-1]},
                identity="daytime_selichot_opening_" + str(number),
            )
            if len(matches) != 1:
                raise ValueError("Condition caption requires one labelled scope")
            marker = matches[0]
            wrapper = etree.Element(
                t + "div",
                corresp=SERVICE_URN + "/condition_captions/caption_" + str(number + 1),
            )
            marker.addprevious(wrapper)
            wrapper.append(marker)
    return documents


def attach_documentary_captions(documents, recipe, project_directory):
    """Annotate the actual source range, keeping the edition-qualified target."""
    t = "{http://www.tei-c.org/ns/1.0}"
    j = "{http://jewishliturgy.org/ns/jlptei/2}"
    roots = {str(path.relative_to(project_directory)): root for path, root in documents}
    for spec in recipe.get("source_annotations", []):
        root = roots[spec["file"]]
        matches = root.xpath("//*[@xml:id=$identity]", identity=spec["id"])
        if len(matches) != 1:
            raise ValueError("Source caption requires one documentary anchor")
        anchor = matches[0]
        calls = list(anchor.getparent().iter(j + "transclude"))
        if not calls:
            raise ValueError("Source caption has no displayed source call")
        target = calls[0].get("target")
        if not target or "@" not in target:
            raise ValueError(
                "Source caption requires an edition-qualified source range"
            )
        notes = root.xpath(
            "//tei:standOff[@type='notes']/tei:note[@target=$target]",
            namespaces={"tei": t[1:-1]},
            target="#" + spec["id"],
        )
        if len(notes) != 1:
            raise ValueError("Source caption requires one exact standoff note")
        notes[0].set("target", target)
        _remove_preserving_tail(anchor)
    return documents


def wrap_documentary_cycles(documents, recipe, project_directory):
    """Expose a printed reprise cycle in the service that actually displays it."""
    namespace = "{http://www.tei-c.org/ns/1.0}"
    j = "{http://jewishliturgy.org/ns/jlptei/2}"
    by_path = {
        str(path.relative_to(project_directory)): root for path, root in documents
    }
    for cycle in recipe.get("documentary_cycles", []):
        if not cycle["corresp"].startswith(SERVICE_URN + "/"):
            raise ValueError("Documentary cycle needs its service occurrence identity")
        for lang, project in PROJECTS.items():
            root = by_path[project + "/" + SERVICE_STEM + ".xml"]
            section = root.xpath(
                "//tei:div[@corresp=$identity]",
                namespaces={"tei": namespace[1:-1]},
                identity=cycle["section"],
            )
            if len(section) != 1:
                raise ValueError(
                    "Documentary cycle needs one enclosing service section"
                )
            section = section[0]
            content = section.xpath(
                "./tei:div[@corresp=$identity]",
                namespaces={"tei": namespace[1:-1]},
                identity=cycle["section"] + "/content",
            )
            if len(content) > 1:
                raise ValueError("Documentary cycle has ambiguous section content")
            if content:
                section = content[0]
            selected = []
            for key in cycle["keys"]:
                targets = {
                    part["target"] + "@" + project
                    for item in recipe["order"]
                    if item["key"] == key
                    for span in item["ranges"]
                    for part in span["parts"]
                    if lang in part["witnesses"]
                }
                if cycle.get("parts"):
                    targets.intersection_update(
                        part + "@" + project for part in cycle["parts"]
                    )
                matches = [
                    child
                    for child in section
                    if any(
                        node.get("target") in targets
                        for node in child.iter(j + "transclude")
                    )
                ]
                if not matches:
                    raise ValueError(
                        "Documentary cycle has no displayed source occurrence"
                    )
                selected.extend(matches)
            if len({id(node) for node in selected}) != len(selected):
                raise ValueError("Documentary cycle repeats a source occurrence")
            indices = [list(section).index(node) for node in selected]
            if indices != list(range(indices[0], indices[0] + len(indices))):
                raise ValueError("Documentary cycle sources must be consecutive")
            if root.xpath("//*[@corresp=$identity]", identity=cycle["corresp"]):
                raise ValueError("Documentary cycle identity already supplied")
            wrapper = etree.Element(namespace + "div", corresp=cycle["corresp"])
            section.insert(indices[0], wrapper)
            for node in selected:
                wrapper.append(node)
    return documents


def separate_documentary_reprises(documents, project_directory):
    """Keep a printed closing reprise cue apart from the following composition."""
    t = "{http://www.tei-c.org/ns/1.0}"
    for path, root in documents:
        if path.name != SERVICE_STEM + ".xml":
            continue
        for note in root.xpath(
            "//tei:div/tei:note[@type='instruction'][tei:ref[starts-with(@target, $prefix)]]",
            namespaces={"tei": t[1:-1]},
            prefix=SERVICE_URN + "/reprises/",
        ):
            paragraph = etree.Element(t + "p")
            note.addprevious(paragraph)
            paragraph.append(note)
    return documents


def join_documentary_quotations(documents, recipe, project_directory):
    """Keep a bounded quotation continuous through a source page turn."""
    t = "{http://www.tei-c.org/ns/1.0}"
    roots = {str(path.relative_to(project_directory)): root for path, root in documents}

    def append_text(parent, text):
        if len(parent):
            parent[-1].tail = (parent[-1].tail or "") + (text or "")
        else:
            parent.text = (parent.text or "") + (text or "")

    def remove_marker(marker):
        parent, before = marker.getparent(), marker.getprevious()
        if before is None:
            parent.text = (parent.text or "") + (marker.tail or "")
        else:
            before.tail = (before.tail or "") + (marker.tail or "")
        parent.remove(marker)

    for spec in recipe.get("continuous_quotations", []):
        root = roots[spec["file"]]
        quotes = root.xpath(
            "//tei:seg[@type='quotation' and @source=$source]",
            namespaces={"tei": t[1:-1]},
            source=spec["source"],
        )
        if len(quotes) != 2:
            raise ValueError("Continuous quotation requires its two exact page pieces")
        first, second = quotes
        left, right = first.getparent(), second.getparent()
        paragraph = left.getparent()
        if (
            right.getparent() is not paragraph
            or paragraph.tag not in {t + "p", t + "l"}
            or left.tag != right.tag
            or left.get("source") != right.get("source")
            or first is not left[-1]
            or (first.tail or "").strip()
            or len(right) != 1
            or (right.text or "").strip()
            or (second.tail or "").strip()
        ):
            raise ValueError("Continuous quotation pieces need one bounded prayer part")
        start, end = list(paragraph).index(left), list(paragraph).index(right)
        bridge = list(paragraph)[start + 1 : end]
        if not bridge or any(node.tag != t + "pb" for node in bridge):
            raise ValueError("Only source page markers may separate quotation pieces")
        closers = list(first)[-2:]
        openers = list(second)[:3]
        # A repeated source-page marker may sit between the chapter and verse.
        openers = [node for node in openers if node.tag == t + "milestone"]
        if (
            [node.get("unit") for node in closers] != ["verse", "chapter"]
            or any(node.get("corresp") for node in closers)
            or [node.get("unit") for node in openers] != ["chapter", "verse"]
            or not all(node.get("corresp") for node in openers)
        ):
            raise ValueError(
                "Continuous quotation requires exact chapter/verse boundaries"
            )
        for node in closers + openers:
            remove_marker(node)
        append_text(first, left.tail or " ")
        left.tail = None
        for node in bridge:
            first.append(node)
        append_text(first, second.text)
        for node in list(second):
            first.append(node)
        left.tail = right.tail
        paragraph.remove(right)
    return documents


def bind_source_phrases(documents, recipe, project_directory):
    """Reuse an existing exact phrase without enlarging its established scope."""
    t = "{http://www.tei-c.org/ns/1.0}"
    roots = {str(path.relative_to(project_directory)): root for path, root in documents}
    for spec in recipe.get("source_phrase_spans", []):
        needle = spec["text"]
        if roots[spec["file"]].xpath(
            "//*[@corresp=$identity]", identity=spec["corresp"]
        ):
            raise ValueError("Source phrase already has a canonical provider")
        _, node, attribute, start = _locate(
            roots, {**spec, "id": spec["corresp"]}, needle, "Source phrase"
        )
        # This is a bounded, nonrepeated opening phrase. An unknown-unit
        # milestone would invoke path-depth fallback and truncate its enclosing
        # local stanza/prayer-part before the source words.
        phrase = etree.Element(t + "seg", corresp=spec["corresp"])
        page = _source_page_at(node, attribute)
        page.tail = needle
        phrase.append(page)
        _insert_at(node, attribute, start, start + len(needle), phrase)
    return documents


def attach_editorial_source_notes(documents, recipe, project_directory):
    """Preserve unexplained source marks as anchored, credited editorial notes."""
    t = "{http://www.tei-c.org/ns/1.0}"
    roots = {str(path.relative_to(project_directory)): root for path, root in documents}
    for spec in recipe.get("editorial_notes", []):
        root = roots[spec["file"]]
        if root.find(t + "standOff[@type='notes']") is None:
            notes = etree.Element(t + "standOff", type="notes")
            root.insert(list(root).index(root.find(t + "text")), notes)
        apply_editorial_notes(roots, [spec])
        note = root.find(t + "standOff[@type='notes']")[-1]
        note.set("resp", spec["resp"])
        [anchor] = root.xpath(
            "//*[@xml:id=$identity]",
            identity="editorial_" + spec["id"].replace("-", "_"),
        )
        cursor = anchor
        while cursor.getparent() is not None:
            following = cursor.getnext()
            if following is not None:
                if not (cursor.tail or "").strip() and (
                    following.text or ""
                ).startswith((".", ",", ":", ";")):
                    cursor.tail = None
                break
            if (cursor.tail or "").strip():
                break
            cursor = cursor.getparent()
    return documents


def lift_service_roles(documents, project_directory):
    """Leave one-part row transclusions visible to the parallel stream matcher."""
    t = "{http://www.tei-c.org/ns/1.0}"
    j = "{http://jewishliturgy.org/ns/jlptei/2}"
    for path, root in documents:
        if path.name != SERVICE_STEM + ".xml":
            continue
        for role in root.xpath(
            "//tei:text/tei:body//tei:seg[@ana and j:transclude]",
            namespaces={"tei": t[1:-1], "j": j[1:-1]},
        ):
            row = role.getparent()
            if (
                row.tag not in {t + "p", t + "l"}
                or len(role) != 1
                or role[0].tag != j + "transclude"
                or (role.text or "").strip()
                or len(list(row.iter(j + "transclude"))) != 1
                or (row.get("ana") and row.get("ana") != role.get("ana"))
            ):
                raise ValueError(
                    "A lifted role must own exactly one complete service row"
                )
            row.set("ana", role.get("ana"))
            target = role[0]
            target.tail = (target.tail or "") + (role.tail or "")
            row.insert(list(row).index(role), target)
            row.remove(role)
    return documents


def attach_performance_labels(documents, recipe, project_directory):
    """Keep an unsplittable stanza's mid-line cue local to its performance."""
    t = "{http://www.tei-c.org/ns/1.0}"
    j = "{http://jewishliturgy.org/ns/jlptei/2}"
    roots = {str(path.relative_to(project_directory)): root for path, root in documents}
    for spec in recipe.get("source_performance_labels", []):
        if spec.get("at_part_start"):
            matches = roots[spec["file"]].xpath(
                "//tei:milestone[@corresp=$identity]",
                namespaces={"tei": t[1:-1]},
                identity=spec["at_part_start"],
            )
            if len(matches) != 1:
                raise ValueError("Performance cue requires one exact source part")
            node, field, start = matches[0], "tail", 0
            if node.tail is None:
                node.tail = ""
        else:
            root = roots[spec["file"]]
            scope = root.find(t + "text")
            if scope is None:
                scope = root
            visible = "".join(value for _, _, value in _inline_text_fields(scope))
            positions = []
            offset = 0
            while (offset := visible.find(spec["before"], offset)) >= 0:
                positions.append(offset)
                offset += len(spec["before"])
            if len(positions) != 1:
                raise ValueError(
                    f"Performance cue {spec['id']}: {len(positions)} places match"
                )
            node, field, start = _field_at(scope, positions[0], 0)
            if field == "text" and start == 0 and node.get("type") == "acrostic":
                previous = node.getprevious()
                if previous is None:
                    node, field = node.getparent(), "text"
                else:
                    node, field = previous, "tail"
                if getattr(node, field) is None:
                    setattr(node, field, "")
                start = len(getattr(node, field))
        holder = etree.Element(t + "seg")
        identity = "selichot_performance_" + spec["id"]
        condition = etree.SubElement(holder, j + "conditional")
        condition.set(XML + "id", identity)
        feature = etree.SubElement(
            etree.SubElement(condition, t + "fs", type="opensiddur:paratext"),
            t + "f",
            name="performance-rubrics",
        )
        etree.SubElement(feature, t + "binary", value="true")
        note = etree.SubElement(
            holder, t + "note", type="description", corresp=spec["role"]
        )
        note.set(XML + "lang", spec["language"])
        if spec.get("facs"):
            note.set("facs", spec["facs"])
        choice = etree.SubElement(note, t + "choice")
        etree.SubElement(choice, t + "abbr").text = spec["printed"]
        etree.SubElement(choice, t + "expan").text = spec["expansion"]
        etree.SubElement(holder, j + "endConditional", target="#" + identity).tail = " "
        _insert_at(node, field, start, start, holder)
        parent = holder.getparent()
        index = list(parent).index(holder)
        children = list(holder)
        for child in children:
            parent.insert(index, child)
            index += 1
        children[-1].tail = (children[-1].tail or "") + (holder.tail or "")
        parent.remove(holder)
    return documents


def attribute_source_suffixes(documents, recipe, project_directory):
    """Bound an expressly borrowed closing phrase, preserving inline semantics."""
    from unicodedata import normalize

    t = "{http://www.tei-c.org/ns/1.0}"
    roots = {str(path.relative_to(project_directory)): root for path, root in documents}
    for spec in recipe.get("source_attributions", []):
        [scope] = roots[spec["file"]].xpath(spec["xpath"], namespaces={"tei": t[1:-1]})
        visible = "".join(value for _, _, value in _inline_text_fields(scope))
        if normalize("NFD", visible) != normalize("NFD", spec["fragment_text"]):
            raise ValueError("Source attribution fragment differs from its evidence")
        if not visible.endswith(spec["text"]) or visible.count(spec["text"]) != 1:
            raise ValueError("Source attribution needs one exact closing phrase")
        node, field, offset = _field_at(scope, len(visible) - len(spec["text"]), 0)
        if not (
            (node is scope and field == "text")
            or (node.getparent() is scope and field == "tail")
        ):
            raise ValueError(
                "Source attribution boundary must precede complete inline elements"
            )
        value = getattr(node, field)
        wrapper = etree.Element(t + "seg", type="quotation", source=spec["source"])
        wrapper.text = value[offset:]
        setattr(node, field, value[:offset])
        index = 0 if node is scope else list(scope).index(node) + 1
        for child in list(scope)[index:]:
            wrapper.append(child)
        scope.append(wrapper)


def _inline_text_fields(root):
    """Yield visible text fields in document order, excluding the root's tail."""
    if root.text:
        yield root, "text", root.text
    for child in root:
        yield from _inline_text_fields(child)
        if child.tail:
            yield child, "tail", child.tail


def _field_at(root, offset, length):
    cursor = 0
    for node, field, value in _inline_text_fields(root):
        if cursor <= offset and offset + length <= cursor + len(value):
            return node, field, offset - cursor
        cursor += len(value)
    raise ValueError("Source span does not fit one exact inline text field")


def mark_source_acrostics(documents, recipe, project_directory):
    """Mark independently evidenced complete graphemes at bound source offsets."""
    from unicodedata import normalize

    t = "{http://www.tei-c.org/ns/1.0}"
    roots = {str(path.relative_to(project_directory)): root for path, root in documents}
    for spec in recipe.get("source_acrostics", []):
        matches = roots[spec["file"]].xpath(spec["xpath"], namespaces={"tei": t[1:-1]})
        if len(matches) != 1:
            raise ValueError("Acrostic requires one exact source fragment")
        scope = matches[0]
        visible = "".join(value for _, _, value in _inline_text_fields(scope))
        if normalize("NFD", visible) != normalize("NFD", spec["fragment_text"]):
            raise ValueError(
                f"Acrostic {spec['id']} source fragment changed before marking"
            )
        node, field, start = _field_at(scope, spec["offset"], len(spec["text"]))
        actual = getattr(node, field)[start : start + len(spec["text"])]
        if normalize("NFD", actual) != normalize("NFD", spec["text"]):
            raise ValueError("Acrostic grapheme differs from reviewed source")
        mark = etree.Element(t + "seg", type="acrostic")
        mark.text = actual
        _insert_at(node, field, start, start + len(actual), mark)


if __name__ == "__main__":
    raise SystemExit(main())
