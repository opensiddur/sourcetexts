"""Daytime documentary output conventions; source recipes retain their evidence."""

from opensiddur.importer.heidenheim_1965.identities import normalize_text_references
from opensiddur.importer.marmorstein_yom_kippur_eve.build import (
    normalize_document_names as normalize_names,
)
from opensiddur.importer.scan.authoring import ROLE, TEI


def normalize_document_names(documents):
    """Keep Name normalization and omit spoken-role analyses from this edition.

    Speaker captions are reusable description instructions at their occurrence. A legacy caption's role,
    if present in ana, is a correspondence; prayer words never become providers
    for an instruction-role identity. Other analysis URNs are retained.
    """
    documents = normalize_names(documents)
    for _, root in documents:
        normalize_text_references(root)
        omit_spoken_roles(root)
    return documents


def omit_spoken_roles(root):
    """Omit this edition's spoken-role analyses without altering other tokens."""
    for node in root.iter():
        analyses = node.get("ana", "").split()
        roles = [value for value in analyses if value.startswith(ROLE)]
        if not roles:
            continue
        if node.tag == "{" + TEI + "}note":
            if node.get("type") != "description" or len(set(roles)) != 1:
                raise ValueError("Ambiguous legacy speaker caption")
            if node.get("corresp") not in (None, roles[0]):
                raise ValueError("Conflicting speaker caption correspondence")
        retained = [value for value in analyses if value not in roles]
        if retained:
            node.set("ana", " ".join(retained))
        else:
            del node.attrib["ana"]
    return root


def _amend_reviewed_attributes(
    source, project_directory, filename, status, amender, *, allow_index=False
):
    """Share manifest, serializer and atomic-write guards for reviewed metadata."""
    import hashlib
    import json
    from pathlib import Path

    from lxml import etree

    from opensiddur.importer.scan.authoring import normalized_xml
    from opensiddur.importer.util.validation import validate

    from .factoring import _owned_path
    from .roundtrip import write_documents

    manifest = Path(source) / (
        "encoding_amendments/urns_and_sources_20261214/" + filename
    )
    if not manifest.exists():
        return 0
    record = json.loads(manifest.read_text(encoding="utf-8"))
    if record.get("status") != status:
        raise ValueError("Attribute corrections are not reviewed")
    bindings = record["documents"]
    documents = [
        (
            binding["path"],
            etree.parse(
                str(
                    Path(project_directory)
                    / _owned_path(binding["path"], allow_index=allow_index)
                )
            ).getroot(),
        )
        for binding in bindings
    ]
    count = amender(documents, bindings)
    for (path, root), binding in zip(documents, bindings, strict=True):
        serialized = etree.fromstring(normalized_xml(root).encode())
        if (
            hashlib.sha256(etree.tostring(serialized, method="c14n")).hexdigest()
            != binding["after_c14n_sha256"]
        ):
            raise ValueError("Attribute serializer changed a reviewed result: " + path)
    write_documents(
        [(Path(project_directory) / path, root) for path, root in documents],
        validator=validate,
    )
    return count


def amend_reviewed_captions(source, project_directory):
    """Correct exact reviewed speaker metadata after the historical replay."""
    from opensiddur.importer.scan.amendments import amend_caption_attributes

    return _amend_reviewed_attributes(
        source,
        project_directory,
        "speaker_captions.json",
        "reviewed_speaker_caption_attributes",
        amend_caption_attributes,
    )


def amend_reviewed_scripture(source, project_directory):
    """Remove exact reviewed own-Scripture associations, retaining quotations."""
    from opensiddur.importer.scan.amendments import amend_scripture_ownership

    return _amend_reviewed_attributes(
        source,
        project_directory,
        "scripture_ownership.json",
        "reviewed_scripture_ownership",
        amend_scripture_ownership,
    )


def amend_reviewed_structural_references(source, project_directory):
    """Normalize reviewed structural spellings after frozen metadata stages."""
    from opensiddur.importer.scan.amendments import amend_structural_references

    return _amend_reviewed_attributes(
        source,
        project_directory,
        "structural_references.json",
        "reviewed_structural_references",
        amend_structural_references,
        allow_index=True,
    )


def restore_reviewed_captions(source, project_directory):
    """Restore reviewed reusable instruction correspondences after legacy replay."""
    from opensiddur.importer.scan.amendments import amend_caption_attributes

    return _amend_reviewed_attributes(
        source,
        project_directory,
        "speaker_caption_restorations.json",
        "reviewed_speaker_caption_restorations",
        amend_caption_attributes,
    )


def repair_reviewed_captions(source, project_directory):
    """Keep caption labels separate from exact source callers and role clauses."""
    from opensiddur.importer.scan.amendments import amend_caption_notes

    return _amend_reviewed_attributes(
        source,
        project_directory,
        "speaker_caption_scopes.json",
        "reviewed_speaker_caption_scopes",
        amend_caption_notes,
    )
