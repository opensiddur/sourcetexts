"""Apply explicit reviewed canonical-part transactions after rich recipe replay."""

import json
from pathlib import Path

from lxml import etree

from opensiddur.importer.heidenheim_1965.factoring import (
    factor_marked_spans,
    factor_whole_blocks,
    factor_whole_work,
)
from opensiddur.importer.scan.authoring import normalized_xml
from opensiddur.importer.util.validation import validate

from .roundtrip import OWNED_PROJECTS, write_documents

AMENDMENT = Path("encoding/canonical_factors.json")


def _owned_path(value, *, allow_index=False):
    if not isinstance(value, str):
        raise ValueError("Factoring output path must be a string")
    path = Path(value)
    if (
        str(path) != value
        or len(path.parts) != 2
        or path.parent.name not in OWNED_PROJECTS
        or path.suffix != ".xml"
        or (path.name == "index.xml" and not allow_index)
    ):
        raise ValueError("Factoring output is not an owned non-index XML document")
    return path


def include_factored_outputs(generated, factored, managed):
    """Admit new providers only through the explicit reviewed ownership ledger.

    Factoring still authenticates every preimage and final image before writing.
    The complete replay subsequently checks the ledger's exact surviving set and
    all protected inputs; this only records the newly generated provider paths.
    """
    new = {_owned_path(str(path)) for path in factored - generated}
    if new and (managed is None or not new <= {Path(p) for p in managed}):
        raise ValueError("Canonical factoring changed an ungenerated document")
    generated.update(new)


def apply_reviewed_factors(source, project_directory, corpus_directory):
    """Validate all transactions and final images before writing private outputs.

    The stage provides the current owned files; the real corpus supplies unrelated
    providers and incoming references. A later transaction must bind its actual
    reviewed intermediate preimage, not silently rebind to a preceding result.
    This function is called only within the complete private replay, after the
    following-witness guards and identity-source amendment have succeeded.
    """
    manifest = Path(source) / AMENDMENT
    if not manifest.exists():
        return 0
    record = json.loads(manifest.read_text(encoding="utf-8"))
    transactions = record.get("transactions")
    if not isinstance(transactions, list) or not transactions:
        raise ValueError("Canonical factoring requires transactions")
    for transaction in transactions:
        for kind in ("providers", "callers"):
            for binding in transaction[kind].values():
                _owned_path(binding["path"])
    project_directory, corpus_directory = (
        Path(project_directory),
        Path(corpus_directory),
    )
    documents = {
        path.relative_to(corpus_directory): etree.parse(str(path)).getroot()
        for project in sorted(corpus_directory.iterdir())
        if project.is_dir() and project.name not in OWNED_PROJECTS
        # Enter a project root explicitly: a whole-corpus rglob would silently
        # skip linked dependency projects in isolated worktrees and fixtures.
        for path in sorted(project.rglob("*.xml"))
    }
    documents.update(
        (path.relative_to(project_directory), etree.parse(str(path)).getroot())
        for project in OWNED_PROJECTS
        for path in sorted((project_directory / project).rglob("*.xml"))
    )
    changed = {}
    for transaction in transactions:
        contracts = {
            "whole-blocks": factor_whole_blocks,
            "marked-spans": factor_marked_spans,
            "whole-work": factor_whole_work,
        }
        contract = transaction.get("contract", "whole-blocks")
        if contract not in contracts:
            raise ValueError("Unsupported reviewed canonical factoring contract")
        outputs, _ = contracts[contract](documents.items(), transaction)
        for path, root in outputs:
            # Bind the actual validating writer's serialized image, including
            # shared milestone, Unicode and divine-name normalization.
            root = etree.fromstring(normalized_xml(root).encode("utf-8"))
            documents[path] = changed[path] = root
    write_documents(
        [(project_directory / path, root) for path, root in sorted(changed.items())],
        validator=validate,
    )
    return len(changed)
