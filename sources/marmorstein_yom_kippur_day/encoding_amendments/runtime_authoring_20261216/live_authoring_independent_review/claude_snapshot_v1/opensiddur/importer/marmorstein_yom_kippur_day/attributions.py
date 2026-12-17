"""Apply current source-association decisions after generating text witnesses."""

import json
from pathlib import Path

from lxml import etree

from opensiddur.importer.scan.amendments import amend_identity_sources
from opensiddur.importer.util.validation import validate

from .factoring import _owned_path
from .roundtrip import write_documents

AMENDMENT = Path("encoding/identity_sources.json")


def amend_final_attributions(source, project_directory):
    path = source / AMENDMENT
    if not path.exists():
        return 0
    records = json.loads(path.read_text(encoding="utf-8"))["documents"]
    documents = [
        (record["path"], etree.parse(str(project_directory / _owned_path(record["path"]))).getroot())
        for record in records
    ]
    count = amend_identity_sources(documents, records)
    write_documents([(project_directory / path, root) for path, root in documents], validator=validate)
    return count
