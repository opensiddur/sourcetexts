"""Render the reviewed Musaf Selichot and confession in their existing service."""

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
    normalized_xml,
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
from .musaf_continuation import (
    SERVICE_STEM as PREVIOUS_STEM,
)
from .musaf_continuation import (
    SERVICE_URN as PREVIOUS_URN,
)
from .musaf_continuation import (
    check_service_provider,
    documentary_rows,
    documentary_views,
)
from .musaf_continuation import (
    service_document as render_service,
)
from .musaf_continuation import (
    source_witness as render_source_witness,
)
from .musaf_opening import validate_destinations
from .shacharit_close import NS, T

BATCH = "batches/musaf_selichot_s430_s485"
SERVICE_URN = ROOT_URN + "/musaf/selichot"
SERVICE_STEM = "musaf_selichot_service"


def tighten_variant_punctuation(root):
    """Remove only apparatus separators before punctuation in the same container."""
    for note in root.xpath(
        "./tei:standOff/tei:note[.//tei:seg[@type='variant']]", namespaces=NS
    ):
        target = note.get("target", "")
        if not target.startswith("#"):
            continue
        anchors = root.xpath("//tei:anchor[@xml:id=$id]", namespaces=NS, id=target[1:])
        if len(anchors) != 1:
            raise ValueError("Variant punctuation requires one actual anchor")
        anchor = anchors[0]
        container = next(
            (n for n in anchor.iterancestors() if n.tag in {T + "p", T + "l"}),
            None,
        )
        if container is None:
            raise ValueError("Variant anchor requires a source paragraph or line")
        ancestors = list(anchor.iterancestors())
        if any(n.tag != T + "seg" for n in ancestors[: ancestors.index(container)]):
            # An anchor inside a choice or setting cannot infer its outer adjacency.
            continue
        events = []

        def visit(node, output):
            output.append((node, None))
            output.append((node, "text"))
            for child in node:
                visit(child, output)
                output.append((child, "tail"))

        visit(container, events)
        start = events.index((anchor, None)) + 1
        separators = []
        for owner, field in events[start:]:
            if field is None:
                # Do not infer adjacency across a choice, setting or instruction.
                if owner.tag not in {
                    T + "seg",
                    T + "milestone",
                    T + "pb",
                    T + "anchor",
                }:
                    break
                continue
            value = getattr(owner, field) or ""
            if not value.strip():
                separators.append((owner, field))
                continue
            if value.lstrip()[0] in ".,:;!?":
                for node, attribute in separators:
                    setattr(node, attribute, None)
                setattr(owner, field, value.lstrip())
            break
    return root


def source_witness(unit, lang):
    return tighten_variant_punctuation(render_source_witness(unit, lang))


def append_to_continuation(root, lang):
    """Append one edition-qualified entry after the complete preceding sequence."""
    check_service_provider(root, lang, PREVIOUS_URN)
    root = deepcopy(root)
    section = root.find(T + "text/" + T + "body/" + T + "div")
    target = SERVICE_URN + "@" + PROJECTS[lang]
    calls = root.xpath(".//j:transclude[@target=$target]", namespaces=NS, target=target)
    if calls:
        if (
            len(calls) != 1
            or calls[0].getparent() is not section
            or calls[0] is not section[-1]
            or calls[0].get("type", "external") != "external"
        ):
            raise ValueError(
                "Musaf Selichot must occur once at the end of its predecessor"
            )
        return root
    # Preservation can receive a freshly rendered tree, while a later stage
    # receives parsed XML. Append after the same serialization boundary so both
    # paths retain identical interelement whitespace on a full rebuild.
    root = etree.fromstring(normalized_xml(root).encode("utf-8"))
    section = root.find(T + "text/" + T + "body/" + T + "div")
    element(section, "j:transclude", target=target, type="external")
    return root


def preserve_approved_selichot(root, lang, source_root, project_directory):
    """Preserve an accepted later entry on a standalone earlier-stage rebuild."""
    directory = Path(project_directory) / PROJECTS[lang]
    previous = directory / (PREVIOUS_STEM + ".xml")
    if not previous.is_file():
        return root
    existing = etree.parse(str(previous)).getroot()
    target = SERVICE_URN + "@" + PROJECTS[lang]
    if not existing.xpath(
        ".//j:transclude[@target=$target]", namespaces=NS, target=target
    ):
        return root
    append_to_continuation(existing, lang)
    approved_recipe(Path(source_root) / BOOK / BATCH)
    provider = directory / (SERVICE_STEM + ".xml")
    if not provider.is_file():
        raise ValueError("Reviewed Musaf Selichot provider is missing")
    check_service_provider(etree.parse(str(provider)).getroot(), lang, SERVICE_URN)
    return append_to_continuation(root, lang)


def validate_output_ownership(documents):
    paths = [path for path, _ in documents]
    if len(set(paths)) != len(paths):
        raise ValueError("Duplicate Musaf Selichot output destination")
    validate_destinations(
        [
            (path, root)
            for path, root in documents
            if path.stem not in {SERVICE_STEM, PREVIOUS_STEM}
        ],
        allow_apparatus=True,
    )
    for path, root in documents:
        if path.stem not in {SERVICE_STEM, PREVIOUS_STEM}:
            continue
        lang = next((k for k, v in PROJECTS.items() if v == path.parent.name), None)
        if lang is None:
            raise ValueError("Unknown Musaf Selichot output project")
        expected = SERVICE_URN if path.stem == SERVICE_STEM else PREVIOUS_URN
        check_service_provider(root, lang, expected)
        if path.is_file():
            check_service_provider(etree.parse(str(path)).getroot(), lang, expected)


def service_document(recipe, lang):
    """Omit branches with no words or independent directions for this witness."""
    selected = deepcopy(recipe)
    units = {unit["stem"]: unit for unit in selected["units"]}

    def has_content(item):
        if lang not in item.get("witnesses", PROJECTS):
            return False
        if any(
            lang in note["witnesses"]
            for field in ("instructions", "instructions_after")
            for note in item.get(field, [])
        ):
            return True
        if lang not in units[item["key"]]["languages"]:
            return False
        if "ranges" not in item:
            return True
        return any(
            lang in span.get("witnesses", PROJECTS)
            and any(
                lang in part.get("witnesses", span.get("witnesses", PROJECTS))
                for part in span.get("parts", [{"target": span["target"]}])
            )
            for span in item["ranges"]
        )

    selected["order"] = [item for item in selected["order"] if has_content(item)]
    return render_service(selected, lang, service_urn=SERVICE_URN)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=SOURCETEXTS_ROOT)
    parser.add_argument("--project-directory", type=Path, default=PROJECT_DIRECTORY)
    args = parser.parse_args(argv)
    batch = args.source_root / BOOK / BATCH
    recipe = approved_recipe(batch)
    if recipe.get("canonical_wrappers") or recipe.get("canonical_verse_projections"):
        raise ValueError(
            "Musaf Selichot does not implicitly amend earlier canonical providers"
        )
    for lang, project in PROJECTS.items():
        previous = args.project_directory / project / (PREVIOUS_STEM + ".xml")
        if not previous.is_file():
            raise ValueError(
                "Musaf Selichot requires its preceding continuation provider"
            )
        check_service_provider(etree.parse(str(previous)).getroot(), lang, PREVIOUS_URN)
    documents, sources = rendered_sources(
        recipe, args.project_directory, source_witness
    )
    validate_documentary_recipe(recipe, sources)
    validate_batch_isolation(recipe, batch, args.project_directory, sources)
    row_recipe, row_sources = documentary_views(recipe, sources)
    row_documents, rows, service_recipe, _ = documentary_rows(
        row_recipe,
        row_sources,
        args.project_directory,
        service_urn=SERVICE_URN,
    )
    documents.extend(row_documents)
    validate_documentary_recipe(service_recipe, {**sources, **rows})
    for lang, project in PROJECTS.items():
        directory = args.project_directory / project
        documents.extend(
            [
                (
                    directory / (SERVICE_STEM + ".xml"),
                    service_document(service_recipe, lang),
                ),
                (
                    directory / (PREVIOUS_STEM + ".xml"),
                    append_to_continuation(
                        etree.parse(
                            str(directory / (PREVIOUS_STEM + ".xml"))
                        ).getroot(),
                        lang,
                    ),
                ),
            ]
        )
    apply_corrections(
        {
            str(path.relative_to(args.project_directory)): root
            for path, root in documents
            if path.stem == SERVICE_STEM
        },
        recipe.get("service_corrections", []),
    )
    validate_amended_batch_isolation(
        service_recipe, batch, args.project_directory, documents
    )
    documents = normalize_document_names(documents)
    validate_output_ownership(documents)
    for path in write_documents(documents, validator=validate):
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
