"""Compare what a builder would write with the committed files, writing nothing.

A builder that owns committed files must reproduce them: a correction made only in
the projects is lost at the next build. ``check`` reports, for each file a build
would write (or remove), whether the committed file is already what it would
write, and ``add_check_arguments``/``exit_status`` give every builder the same
``--check``/``--diff``/``--overwrite`` interface.

Statuses:

- ``equal``: the same XML (canonically) or the same text;
- ``divine-names``: equal once ``j:divineName`` elements are unwrapped;
- ``unicode``: equal once both are decomposed (NFD), the committed file keeping the
  code points it was first built from;
- ``whitespace``: equal once indentation inside mixed content is dropped as well;
- ``differs``: anything else;
- ``missing``: the build would write a file that does not exist;
- ``obsolete``: the build would remove a file that exists.
"""

import difflib
import hashlib
import re
import shutil
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from lxml import etree

from .authoring import J, normalized_xml

STATUSES = (
    "equal",
    "divine-names",
    "unicode",
    "whitespace",
    "differs",
    "missing",
    "obsolete",
)


@dataclass(frozen=True)
class ManagedStage:
    """Original XML and protected inputs of one isolated complete replay."""

    original_xml: dict
    managed: frozenset
    protected: dict
    projects: tuple


def seed_managed_stage(base, destination, projects, managed):
    """Copy dependencies/assets while omitting explicitly generated XML.

    An owned project directory does not make all its files generated. The
    authoring configuration lists flat project/XML paths; unlisted files must survive
    unchanged. Capture original XML for the caller's optimistic promotion checks.
    This function does not delete or write anything in the source projects.
    """
    base, destination = Path(base), Path(destination)
    projects, managed = tuple(projects), tuple(managed)
    if any(
        not isinstance(project, str)
        or not project
        or project in {".", ".."}
        or Path(project).name != project
        for project in projects
    ) or len(set(projects)) != len(projects):
        raise ValueError("Managed stage requires distinct plain project names")
    paths = []
    for value in managed:
        if not isinstance(value, (str, Path)):
            raise ValueError("Managed output path must be a string or Path")
        path = Path(value)
        if (
            str(path) != str(value)
            or len(path.parts) != 2
            or path.parts[0] not in projects
            or path.parts[1] in {".", ".."}
            or path.suffix != ".xml"
        ):
            raise ValueError("Managed output must be an explicit project/XML path")
        paths.append(path)
    if len(set(paths)) != len(paths):
        raise ValueError("Duplicate managed output path")
    if (
        destination.exists()
        or destination.resolve() == base.resolve()
        or base.resolve() in destination.resolve().parents
        or destination.resolve() in base.resolve().parents
    ):
        raise ValueError("Managed stage requires a fresh isolated destination")
    managed = frozenset(paths)
    original_xml, protected = {}, {}
    for project in projects:
        current = base / project
        if not current.exists():
            continue
        for file in current.rglob("*"):
            if not file.is_file():
                continue
            relative = file.relative_to(base)
            data = file.read_bytes()
            if file.parent == current and file.suffix == ".xml":
                original_xml[project, file.name] = data
            if relative not in managed:
                protected[relative] = hashlib.sha256(data).hexdigest()
    destination.mkdir(parents=True)
    for project in projects:
        current = base / project
        if current.exists():
            shutil.copytree(
                current,
                destination / project,
                ignore=lambda directory, names: [
                    name
                    for name in names
                    if (Path(directory) / name).relative_to(base) in managed
                ],
            )
    return ManagedStage(original_xml, managed, protected, projects)


def verify_managed_stage(seed, destination, generated):
    """Reject lost dependencies, unreviewed ownership and incomplete replay."""
    destination = Path(destination)
    for relative, digest in seed.protected.items():
        path = destination / relative
        if (
            not path.is_file()
            or hashlib.sha256(path.read_bytes()).hexdigest() != digest
        ):
            raise ValueError("Replay changed an unmanaged input: " + str(relative))
    surviving = frozenset(
        Path(path) for path in generated if (destination / path).is_file()
    )
    if surviving != seed.managed:
        missing = sorted(str(path) for path in seed.managed - surviving)
        extra = sorted(str(path) for path in surviving - seed.managed)
        raise ValueError(
            f"Generated ownership differs: missing={missing}, extra={extra}"
        )
    known_xml = seed.managed | {
        path for path in seed.protected if path.suffix == ".xml"
    }
    actual_xml = {
        path.relative_to(destination)
        for project in seed.projects
        for path in (destination / project).rglob("*.xml")
        if path.is_file()
    }
    if actual_xml != known_xml:
        raise ValueError("Replay contains unrecorded or missing XML")


def canonical(xml):
    """C14N of serialized XML, ignoring whitespace-only text between elements."""
    parser = etree.XMLParser(remove_blank_text=True)
    root = etree.fromstring(xml.encode("utf-8"), parser)
    return etree.tostring(root, method="c14n2").decode("utf-8")


def without_divine_names(xml):
    """The same XML with every ``j:divineName`` unwrapped into its text.

    Comparing without them separates a difference in the marking of names
    (issue #391) from a difference in the text. Pretty-printing replaces the space
    between two adjacent names with a line break, so runs of whitespace that
    contain one are compared as a single space.
    """
    root = etree.fromstring(xml.encode("utf-8"))
    etree.strip_tags(root, f"{{{J}}}divineName")
    for node in root.iter():
        for attribute in ("text", "tail"):
            value = getattr(node, attribute)
            if value and "\n" in value and value.strip():
                setattr(node, attribute, re.sub(r"\s*\n\s*", " ", value))
    return etree.tostring(root, encoding="unicode")


def compare(built, committed):
    """'equal', 'divine-names' (equal once names are unwrapped) or 'differs'."""
    if canonical(built) == canonical(committed):
        return "equal"
    if canonical(without_divine_names(built)) == canonical(
        without_divine_names(committed)
    ):
        return "divine-names"
    return "differs"


def nfd(xml):
    return unicodedata.normalize("NFD", xml)


def _without_blank_text(xml):
    root = etree.fromstring(xml.encode("utf-8"))
    for node in root.iter():
        # Indentation only: whitespace with a line break. A single space between
        # words is text.
        if node.text and "\n" in node.text and not node.text.strip() and len(node):
            node.text = None
        if node.tail and "\n" in node.tail and not node.tail.strip():
            node.tail = None
    return etree.tostring(root, method="c14n2").decode("utf-8")


def serialization_only(built, committed):
    """How a committed file that differs from the build differs only in form.

    'unicode' when it keeps the code points it was first built from (every
    module is written NFKD-normalized), 'whitespace' when it also has
    indentation inside mixed content, else None.
    """
    # Canonical decomposition only: a compatibility character (a presentation
    # form, a thin space) in the committed file is a real difference.
    if compare(nfd(built), nfd(committed)) == "equal":
        return "unicode"
    if _without_blank_text(nfd(built)) == _without_blank_text(nfd(committed)):
        return "whitespace"
    return None


def classify(built, committed):
    """The status of committed XML against the XML a build would write."""
    status = compare(built, committed)
    if status == "equal":
        return status
    return serialization_only(built, committed) or status


def pretty_lines(xml):
    parser = etree.XMLParser(remove_blank_text=True)
    root = etree.fromstring(xml.encode("utf-8"), parser)
    etree.indent(root)
    return etree.tostring(root, encoding="unicode").splitlines(keepends=True)


def check(
    documents=(),
    *,
    base,
    files=(),
    obsolete=(),
    group=None,
    show_diff=False,
):
    """Compare a build's output with the committed files and print what differs.

    `documents` are the ``(path, root)`` pairs a build would write, `files` the
    ``(path, text)`` pairs of other files it would write (compared exactly), and
    `obsolete` the paths it would remove. Each is printed relative to `base` when
    it is under it. With `group`, a function of a path, the counts are kept per
    group. Returns ``{status: count}``, or ``{group: {status: count}}``.
    """
    counts = {}

    def report(status, path, built=None, committed=None, *, xml=True):
        bucket = counts if group is None else counts.setdefault(group(path), {})
        bucket[status] = bucket.get(status, 0) + 1
        if status == "equal":
            return
        shown = path.relative_to(base) if path.is_relative_to(base) else path
        print(f"{status}\t{shown}")
        if show_diff and built is not None and committed is not None:
            before, after = (
                (pretty_lines(committed), pretty_lines(built))
                if xml
                else (
                    committed.splitlines(keepends=True),
                    built.splitlines(keepends=True),
                )
            )
            print(
                "".join(difflib.unified_diff(before, after, "committed", "built", n=1))
            )

    for path, root in documents:
        built = normalized_xml(root)
        if not path.exists():
            report("missing", path)
            continue
        committed = path.read_text(encoding="utf-8")
        report(classify(built, committed), path, built, committed)
    for path, text in files:
        if not path.exists():
            report("missing", path, xml=False)
            continue
        committed = path.read_text(encoding="utf-8")
        status = "equal" if committed == text else "differs"
        report(status, path, text, committed, xml=False)
    for path in obsolete:
        if path.exists():
            report("obsolete", path)
    return counts


def all_equal(counts):
    """Whether `counts` (grouped or not) has nothing but ``equal``."""
    values = list(counts.values())
    if values and isinstance(values[0], dict):
        return all(set(group) <= {"equal"} for group in values)
    return set(counts) <= {"equal"}


def add_check_arguments(parser, *, overwrite=True):
    """``--check`` and ``--diff``, and (unless `overwrite` is false) ``--overwrite``.

    ``--check`` and ``--overwrite`` exclude each other; ``exit_status`` refuses
    ``--diff`` without ``--check``.
    """
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--check",
        action="store_true",
        help="compare what would be written with the committed files; write nothing",
    )
    if overwrite:
        mode.add_argument(
            "--overwrite",
            action="store_true",
            help="replace existing files that differ from the generated ones",
        )
    parser.add_argument(
        "--diff", action="store_true", help="with --check, print each difference"
    )


def check_requested(parser, args):
    """Whether `args` ask for a check, refusing ``--diff`` without ``--check``."""
    if args.diff and not args.check:
        parser.error("--diff needs --check")
    return args.check


def exit_status(counts, label=None):
    """Print `counts` (under `label`, or per group) and return the exit status."""
    values = list(counts.values())
    if values and isinstance(values[0], dict):
        for name, statuses in counts.items():
            print(name, statuses)
    elif label is None:
        print(counts)
    else:
        print(label, counts)
    return 0 if all_equal(counts) else 1
