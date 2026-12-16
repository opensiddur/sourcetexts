"""Apply the current shared Divine Name policy to generated edition witnesses."""

from pathlib import Path

from lxml import etree

from opensiddur.importer.util.divine_names import (
    mark_divine_names,
    unwrap_rejected_titles,
)
from opensiddur.importer.util.validation import validate

from .roundtrip import OWNED_PROJECTS, write_documents


def amend_reviewed_titles(source, project_directory):
    """Normalize current trees; old catalog hashes and archived XML are QA only."""
    documents = []
    for project in OWNED_PROJECTS:
        for path in sorted((Path(project_directory) / project).glob("*.xml")):
            root = etree.parse(str(path)).getroot()
            before = etree.tostring(root)
            unwrap_rejected_titles(root, project=project)
            mark_divine_names(root, project=project)
            if etree.tostring(root) != before:
                documents.append((path, root))
    write_documents(documents, validator=validate)
    return len(documents)
