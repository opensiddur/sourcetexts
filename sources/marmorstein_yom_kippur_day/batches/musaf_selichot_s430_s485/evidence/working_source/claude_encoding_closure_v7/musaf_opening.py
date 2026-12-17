"""Render the reviewed Musaf opening without altering earlier Shacharit sources."""

import argparse
from copy import deepcopy
from pathlib import Path

from lxml import etree

from opensiddur.common.constants import PROJECT_DIRECTORY, SOURCETEXTS_ROOT
from opensiddur.importer.marmorstein_yom_kippur_eve.build import (
    normalize_document_names,
)
from opensiddur.importer.scan.authoring import (
    apply_corrections,
    element,
    write_documents,
)
from opensiddur.importer.util.validation import validate

from . import BOOK, PROJECTS, ROOT_URN
from .continuation import (
    approved_recipe,
    rendered_sources,
    validate_amended_batch_isolation,
    validate_batch_isolation,
    validate_documentary_recipe,
)
from .documentary_rows import documentary_rows
from .shacharit_close import NS, T
from .shacharit_close import service_document as render_service
from .shacharit_close import source_witness as literal_source

BATCH = "batches/musaf_opening_s324_s379"
SERVICE_URN = ROOT_URN + "/musaf/opening"
SERVICE_STEM = "musaf_opening_service"


def marked_for_witness(value, lang):
    """Only the witnesses that print delimiters request marked output."""
    if "marked_languages" not in value:
        return bool(value.get("marked"))
    languages = value["marked_languages"]
    if not isinstance(languages, list) or any(
        language not in PROJECTS for language in languages
    ):
        raise ValueError("Conditional delimiters require known witness languages")
    return lang in languages


def projection_context(root, unit, lang):
    """Give an exact Bible projection its chapter and enclosing verse contexts."""
    if not unit.get("source_projection_only"):
        return root
    target = unit["projection_reference"]
    prefix = "urn:x-opensiddur:text:bible:"
    if not target.startswith(prefix):
        raise ValueError("Bible projection requires a biblical identity")
    parts = target[len(prefix) :].split("/")
    if len(parts) not in (3, 4):
        raise ValueError("Bible projection requires a verse or registered subverse")
    segments = unit["languages"][lang]
    if (
        not segments
        or segments[0].get("corresp") != target
        or any(segment.get("corresp") for segment in segments[1:])
        or any(
            segment.get("source") != target or segment.get("source_type") != "quotation"
            for segment in segments
        )
    ):
        raise ValueError(
            "Bible projection continuations must belong to its exact source"
        )
    primary = root.xpath("//tei:milestone[@corresp=$urn]", namespaces=NS, urn=target)
    chapters = root.xpath("//tei:milestone[@unit='chapter'][@corresp]", namespaces=NS)
    if len(primary) != 1 or len(chapters) != 1:
        raise ValueError("Bible projection requires one exact reference and chapter")
    chapter = chapters[0]
    context = unit["publication_context"]
    chapter.set("corresp", context + "/chapter_context")
    chapter.set("source", prefix + "/".join(parts[:2]))
    if len(parts) == 4:
        marker = primary[0]
        expected = "half-verse" if parts[3] in ("a", "b") else "verse-part"
        if marker.get("unit") != expected:
            raise ValueError("Bible projection has a mismatched subverse unit")
        verse = etree.Element(
            T + "milestone",
            unit="verse",
            corresp=context + "/verse_context",
            source=prefix + "/".join(parts[:3]),
        )
        marker.addprevious(verse)
        following = list(root.iter())
        position = following.index(marker)
        end = next(
            (
                node
                for node in following[position + 1 :]
                if node.tag == T + "milestone" and node.get("unit") == expected
            ),
            None,
        )
        if end is None or end.get("corresp"):
            raise ValueError("Bible projection needs an explicit subverse endpoint")
        end.addnext(etree.Element(T + "milestone", unit="verse"))
    elif primary[0].get("unit") != "verse":
        raise ValueError("Bible projection has a mismatched verse unit")
    return root


def bound_stanza_words(root, unit, lang):
    """End a complete source stanza before the next line's entry metadata."""
    for group in unit.get("reference_groups", {}).get(lang, []):
        starts = root.xpath(
            "//tei:milestone[@unit='stanza'][@corresp=$urn]",
            namespaces=NS,
            urn=group["corresp"],
        )
        lasts = root.xpath(
            "//tei:milestone[@unit='prayer-part'][@corresp=$urn]",
            namespaces=NS,
            urn=group["members"][-1],
        )
        if len(starts) != 1 or len(lasts) != 1:
            raise ValueError("Stanza endpoint requires exact source boundaries")
        nodes = list(root.iter())
        closer = next(
            (
                node
                for node in nodes[nodes.index(starts[0]) + 1 :]
                if node.tag == T + "milestone" and node.get("unit") == "stanza"
            ),
            None,
        )
        if closer is None or closer.get("corresp"):
            raise ValueError("Stanza endpoint requires its explicit closer")
        last = lasts[0]
        container = next(
            (node for node in last.iterancestors() if node.tag in {T + "p", T + "l"}),
            None,
        )
        if container is None:
            raise ValueError("Stanza endpoint requires a source paragraph or line")
        if closer.getparent() is container:
            continue
        inside = list(container.iter())
        if any(
            node.tag == T + "milestone"
            and node.get("unit") == "prayer-part"
            and node.get("corresp")
            for node in inside[inside.index(last) + 1 :]
        ):
            continue
        if (closer.text or "").strip() or (closer.tail or "").strip():
            raise ValueError("Stanza closer carries unexpected source words")
        closer.getparent().remove(closer)
        container.append(closer)
    return root


def source_witness(unit, lang):
    """Bound an attributed work without claiming its documentary prefix or coda."""
    source = deepcopy(unit)
    if "marked_languages" in source:
        source["marked"] = marked_for_witness(source, lang)
    root = projection_context(literal_source(source, lang), source, lang)
    bound_stanza_words(root, source, lang)
    for scope in unit.get("canonical_scopes", {}).get(lang, []):
        identity = scope["urn"]
        if any(
            identity in node.get("corresp").split()
            for node in root.xpath("//*[@corresp]")
        ):
            raise ValueError("Canonical work scope already exists")
        markers = root.xpath(
            "//tei:milestone[@unit='prayer-part'][@corresp]", namespaces=NS
        )
        selected = [
            marker for marker in markers if marker.get("corresp") in scope["members"]
        ]
        if (
            not selected
            or [marker.get("corresp") for marker in selected] != scope["members"]
        ):
            raise ValueError("Canonical work requires exact source-order members")
        first, last = markers.index(selected[0]), markers.index(selected[-1])
        if markers[first : last + 1] != selected:
            raise ValueError("Canonical work must not skip intervening words")

        def container(marker):
            return next(
                (
                    node
                    for node in marker.iterancestors()
                    if node.tag in {T + "l", T + "p"}
                ),
                None,
            )

        start, stop = container(selected[0]), container(selected[-1])
        if (
            start is None
            or stop is None
            or start.getparent() is not stop.getparent()
            or start.tag != stop.tag
        ):
            raise ValueError(
                "Canonical work requires whole sibling verse/prose containers"
            )
        parent = start.getparent()
        first_index, last_index = parent.index(start), parent.index(stop)
        members = list(parent)[first_index : last_index + 1]
        # Inspect declared source segments of every unit, not just prayer-part.
        # A quoted verse sharing this physical line must not leak into the core.
        segments = unit["languages"][lang]
        if any(not segment.get("corresp") for segment in segments):
            raise ValueError("Canonical work requires identified source segments")
        declared = {segment["corresp"] for segment in segments}
        actual = [
            identity
            for member in members
            for node in member.iter()
            for identity in node.get("corresp", "").split()
            if identity in declared
        ]
        if actual != scope["members"]:
            raise ValueError("Canonical work boundary includes extra source words")
        wrapper = etree.Element(
            T + ("lg" if start.tag == T + "l" else "div"), corresp=identity
        )
        if start.tag == T + "p":
            # JLPTEI divisions cannot mix sibling paragraphs and subdivisions.
            # Keep documentary prefix/coda paragraphs in unclaimed divisions.
            before = list(parent)[:first_index]
            after = list(parent)[last_index + 1 :]
            for siblings in [before, after]:
                if any(node.tag == T + "p" for node in siblings):
                    group = etree.Element(T + "div")
                    parent.insert(parent.index(siblings[0]), group)
                    for sibling in siblings:
                        group.append(sibling)
        parent.insert(parent.index(start), wrapper)
        for member in members:
            wrapper.append(member)
    return root


def append_to_index(root, lang):
    """Keep this service after the documentary morning service, exactly once."""
    root = deepcopy(root)
    section = root.find(T + "text/" + T + "body/" + T + "div")
    if section is None or section.get("corresp") != ROOT_URN:
        raise ValueError("Musaf requires the edition's structural index")
    target = SERVICE_URN + "@" + PROJECTS[lang]
    existing = section.xpath(
        "./j:transclude[@target=$target]", namespaces=NS, target=target
    )
    if len(existing) > 1:
        raise ValueError("Duplicate Musaf opening in the index")
    prior = ROOT_URN + "/shacharit@" + PROJECTS[lang]
    calls = section.xpath("./j:transclude", namespaces=NS)
    if sum(call.get("target") == prior for call in calls) != 1:
        raise ValueError("Musaf requires exactly one completed morning service")
    expected = [prior, target] if existing else [prior]
    if [call.get("target") for call in calls[-len(expected) :]] != expected:
        raise ValueError("Musaf opening must follow the completed morning service")
    if any(
        call.get("type", "external") != "external" for call in calls[-len(expected) :]
    ):
        raise ValueError("Service sequence requires external transclusions")
    if existing:
        return root
    element(section, "j:transclude", target=target, type="external")
    return root


def validate_completed_morning(directory, lang):
    """A pointer installed by the first morning batch is not a completion receipt."""
    expected = ROOT_URN + "/shacharit/close_and_torah"
    morning = directory / "morning_prayers_service.xml"
    close = directory / "shacharit_close_torah_service.xml"
    if not morning.is_file() or not close.is_file():
        raise ValueError("Musaf requires the completed morning and Torah service")
    root = etree.parse(str(morning)).getroot()
    calls = root.xpath(".//j:transclude/@target", namespaces=NS)
    if not calls or calls[-1] != expected + "@" + PROJECTS[lang]:
        raise ValueError(
            "Musaf requires the closing Torah service as morning's final call"
        )
    provider = etree.parse(str(close)).getroot()
    if provider.get(
        "{http://www.w3.org/XML/1998/namespace}lang"
    ) != lang or not provider.xpath(
        "./tei:text/tei:body/tei:div[@corresp=$urn]", namespaces=NS, urn=expected
    ):
        raise ValueError("Musaf requires the matching closing Torah provider")


def validate_destinations(documents, *, allow_apparatus=False):
    """Reject normalized collisions and earlier structural file ownership."""
    paths = [path for path, _ in documents]
    if len(paths) != len(set(paths)):
        raise ValueError("Duplicate Musaf output destination")
    for path, _ in documents:
        if path.stem == "index" or not path.exists():
            continue
        existing = etree.parse(str(path)).getroot()
        calls = existing.xpath(".//j:transclude", namespaces=NS)
        if allow_apparatus:
            calls = [
                call
                for call in calls
                if not any(node.tag == T + "standOff" for node in call.iterancestors())
            ]
        if path.stem != SERVICE_STEM and calls:
            raise ValueError(
                "Musaf source would overwrite an existing structural service: "
                + path.name
            )
        proposed = next(root for target, root in documents if target == path)
        old_ids = existing.xpath(
            "./tei:teiHeader/tei:fileDesc/tei:publicationStmt/tei:idno[@type='urn']/text()",
            namespaces=NS,
        )
        new_ids = proposed.xpath(
            "./tei:teiHeader/tei:fileDesc/tei:publicationStmt/tei:idno[@type='urn']/text()",
            namespaces=NS,
        )
        old_roots = existing.xpath(
            "./tei:text/tei:body/tei:div/@corresp", namespaces=NS
        )
        new_roots = proposed.xpath(
            "./tei:text/tei:body/tei:div/@corresp", namespaces=NS
        )
        if (
            len(old_ids) != 1
            or old_ids != new_ids
            or len(old_roots) != 1
            or old_roots != new_roots
        ):
            raise ValueError("Musaf output belongs to another source: " + path.name)


def service_document(recipe, lang, *, service_urn=SERVICE_URN):
    """Keep printed conditional delimiters specific to their source witness."""
    selected = deepcopy(recipe)
    for item in selected["order"]:
        if "marked_languages" in item:
            item["marked"] = marked_for_witness(item, lang)
    root = render_service(selected, lang, service_urn=service_urn)
    # A single-call paragraph owns its role. Keeping the call directly visible
    # avoids a transparent speaker wrapper splitting an untranslated row.
    for paragraph in root.xpath("//tei:p[tei:seg[@ana]/j:transclude]", namespaces=NS):
        wrappers = paragraph.xpath("./tei:seg[@ana][j:transclude]", namespaces=NS)
        calls = paragraph.xpath(".//j:transclude", namespaces=NS)
        if len(wrappers) != 1 or len(calls) != 1:
            continue
        wrapper = wrappers[0]
        if (
            len(wrapper) != 1
            or set(wrapper.attrib) != {"ana"}
            or wrapper[0] is not calls[0]
            or (wrapper.text or "").strip()
            or (calls[0].tail or "").strip()
            or (wrapper.tail or "").strip()
            or (paragraph.text or "").strip()
            or any((child.tail or "").strip() for child in paragraph)
            or any(
                child is not wrapper and child.tag not in {T + "milestone", T + "note"}
                for child in paragraph
            )
            or paragraph.get("ana") not in (None, wrapper.get("ana"))
        ):
            continue
        paragraph.set("ana", wrapper.get("ana"))
        call = calls[0]
        call.tail = (
            (call.tail + (wrapper.tail or ""))
            if call.tail is not None
            else wrapper.tail
        )
        paragraph.replace(wrapper, call)
    return root


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=SOURCETEXTS_ROOT)
    parser.add_argument("--project-directory", type=Path, default=PROJECT_DIRECTORY)
    args = parser.parse_args(argv)
    batch = args.source_root / BOOK / BATCH
    recipe = approved_recipe(batch)
    if recipe.get("canonical_wrappers") or recipe.get("canonical_verse_projections"):
        raise ValueError(
            "Musaf opening does not render canonical wrapper or projection amendments"
        )
    for lang, project in PROJECTS.items():
        validate_completed_morning(args.project_directory / project, lang)
    documents, sources = rendered_sources(
        recipe, args.project_directory, source_witness
    )
    validate_documentary_recipe(recipe, sources)
    validate_batch_isolation(recipe, batch, args.project_directory, sources)
    row_documents, rows, service_recipe, _ = documentary_rows(
        recipe, sources, args.project_directory, service_urn=SERVICE_URN
    )
    documents.extend(row_documents)
    validate_documentary_recipe(service_recipe, {**sources, **rows})
    from .musaf_continuation import preserve_approved_continuation

    for lang, project in PROJECTS.items():
        directory = args.project_directory / project
        documents.append(
            (
                directory / (SERVICE_STEM + ".xml"),
                preserve_approved_continuation(
                    service_document(service_recipe, lang),
                    lang,
                    args.source_root,
                    args.project_directory,
                ),
            )
        )
        documents.append(
            (
                directory / "index.xml",
                append_to_index(
                    etree.parse(str(directory / "index.xml")).getroot(), lang
                ),
            )
        )
    validate_amended_batch_isolation(
        service_recipe, batch, args.project_directory, documents
    )
    apply_corrections(
        {
            str(path.relative_to(args.project_directory)): root
            for path, root in documents
            if path.stem == SERVICE_STEM
        },
        recipe.get("service_corrections", []),
    )
    documents = normalize_document_names(documents)
    validate_destinations(documents)
    for path in write_documents(documents, validator=validate):
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
