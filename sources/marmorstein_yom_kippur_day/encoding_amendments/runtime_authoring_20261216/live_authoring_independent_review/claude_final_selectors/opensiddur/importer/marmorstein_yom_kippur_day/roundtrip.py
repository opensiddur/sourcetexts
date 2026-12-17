"""Read-only roundtrip checks for the recipe pipeline's consolidated outputs.

Later batches amend earlier service files. A stage check therefore replays the
complete available recipe chain in isolation and compares its final owned files,
not an intermediate service against the already consolidated book. Ordinary
stage invocations retain their existing incremental-build guards.
"""

import argparse
import contextlib
import io
import shutil
import sys
import tempfile
from contextvars import ContextVar
from functools import wraps
from pathlib import Path

from lxml import etree

from opensiddur.common.constants import PROJECT_DIRECTORY, SOURCETEXTS_ROOT
from opensiddur.importer.scan import roundtrip
from opensiddur.importer.scan.authoring import write_documents as write_xml

from . import BOOK, EXPANDED, PROJECTS

OWNED_PROJECTS = (*PROJECTS.values(), EXPANDED)

_owned = ContextVar("daytime_roundtrip_owned_files", default=None)
_owned_settings = ContextVar("daytime_roundtrip_owned_settings", default=None)


@contextlib.contextmanager
def record_generated_xml():
    """Capture actual validating-writer ownership, forwarding to an outer check."""
    outer = _owned.get()
    generated = set()
    token = _owned.set(generated)
    try:
        yield generated
    finally:
        _owned.reset(token)
        if outer is not None:
            outer.update(generated)


def write_documents(documents, **kwargs):
    """Use the shared validating writer and remember pipeline-owned paths."""
    documents = list(documents)
    obsolete = list(kwargs.get("obsolete_paths", ()))
    for path in obsolete:
        if (
            not isinstance(path, Path)
            or path.parent.name not in OWNED_PROJECTS
            or path.suffix != ".xml"
            or path.name == "index.xml"
        ):
            raise ValueError("Daytime obsolete path is not an owned non-index XML file")
    if "obsolete_paths" in kwargs:
        kwargs["obsolete_paths"] = obsolete
    owned = _owned.get()
    if owned is not None:
        for path, _ in documents:
            if path.parent.name not in OWNED_PROJECTS:
                raise ValueError("Daytime writer received an unrelated project")
            owned.add(Path(path.parent.name) / path.name)
    return write_xml(documents, **kwargs)


def write_settings(path, text):
    """Record an explicitly generated settings file, not every copied input."""
    if path.parent.name not in OWNED_PROJECTS or path.parent.parent.name != "settings":
        raise ValueError("Daytime settings writer received an unrelated path")
    owned = _owned_settings.get()
    if owned is not None:
        owned.add(Path("settings") / path.parent.name / path.name)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


def check_pipeline(args, *, label):
    from .build import main as build

    with tempfile.TemporaryDirectory(prefix="daytime-roundtrip-") as temporary:
        base = Path(temporary)
        project_directory = base / "project"
        for project in OWNED_PROJECTS:
            current = args.project_directory / project
            if current.exists():
                shutil.copytree(current, project_directory / project)
            settings = args.project_directory.parent / "settings" / project
            if settings.exists():
                shutil.copytree(settings, base / "settings" / project)
        copied_xml = {
            path.relative_to(project_directory)
            for path in project_directory.rglob("*.xml")
        }
        owned = set()
        generated_settings = set()
        token = _owned.set(owned)
        settings_token = _owned_settings.set(generated_settings)
        try:
            # Builder output is not the check report. Errors/guards still propagate.
            with contextlib.redirect_stdout(io.StringIO()):
                result = build(
                    [
                        "--source-root",
                        str(args.source_root),
                        "--project-directory",
                        str(project_directory),
                    ]
                )
            if result:
                raise ValueError("Daytime recipe replay failed")
        finally:
            _owned_settings.reset(settings_token)
            _owned.reset(token)
        if not owned:
            raise ValueError("Daytime replay produced no owned documents")
        documents = [
            (
                args.project_directory / path,
                etree.parse(str(project_directory / path)).getroot(),
            )
            for path in sorted(owned)
            if (project_directory / path).exists()
        ]
        files = [
            (
                args.project_directory.parent / path,
                (base / path).read_text(encoding="utf-8"),
            )
            for path in sorted(generated_settings)
        ]
        obsolete = [
            args.project_directory / path
            for path in sorted(copied_xml)
            if not (project_directory / path).exists()
        ]
        counts = roundtrip.check(
            documents,
            base=args.project_directory,
            files=files,
            obsolete=obsolete,
            show_diff=args.diff,
        )
        return roundtrip.exit_status(counts, label + " (consolidated recipe replay)")


def stage_cli(function):
    """Give each stage the shared check/diff/overwrite interface."""

    @wraps(function)
    def main(argv=None, **kwargs):
        argv = list(sys.argv[1:] if argv is None else argv)
        if not any(
            flag in argv
            for flag in ("--check", "--diff", "--overwrite", "--help", "-h")
        ):
            return function(argv, **kwargs)
        parser = argparse.ArgumentParser(description=function.__doc__)
        parser.add_argument("--source-root", type=Path, default=SOURCETEXTS_ROOT)
        parser.add_argument("--project-directory", type=Path, default=PROJECT_DIRECTORY)
        roundtrip.add_check_arguments(parser)
        args = parser.parse_args(argv)
        checking = roundtrip.check_requested(parser, args)
        if kwargs:
            parser.error(
                "Roundtrip modes use the complete recipe chain; renderer overrides require an incremental invocation"
            )
        module = sys.modules[function.__module__]
        batch = getattr(module, "BATCH", None)
        if (
            batch
            and not (args.source_root / BOOK / batch / "encoding_recipe.json").is_file()
        ):
            raise ValueError("The requested stage has no source recipe: " + batch)
        if checking:
            return check_pipeline(args, label=function.__module__.rsplit(".", 1)[-1])
        # Explicit overwrite rebuilds the full chain, including later amendments.
        from .build import main as build

        return build(
            [
                "--source-root",
                str(args.source_root),
                "--project-directory",
                str(args.project_directory),
            ]
        )

    return main
