"""Build the daytime documentary witnesses from adjudicated source evidence."""

import argparse
import hashlib
import json
import shutil
import tempfile
from copy import copy
from pathlib import Path

from lxml import etree

from opensiddur.common.constants import PROJECT_DIRECTORY, SOURCETEXTS_ROOT
from opensiddur.importer.scan.authoring import (
    TEI,
    XML,
    J,
    append_words,
    conditional_scope,
    element,
    write_documents,
)
from opensiddur.importer.util.internet_archive import page_image_url
from opensiddur.importer.util.validation import validate

from . import BOOK, IDENTIFIER, PROJECTS, ROOT_URN, SOURCE_RECORD


def source_lines(parent, lines, indices):
    for number, index in enumerate(indices):
        if number:
            element(parent, "lb")
        append_words(parent, lines[index])


def opening_document(lang, pages, layouts):
    project = PROJECTS[lang]
    root = etree.Element(
        f"{{{TEI}}}TEI", nsmap={"tei": TEI, "j": J}, attrib={XML + "lang": lang}
    )
    desc = element(element(root, "teiHeader"), "fileDesc")
    title = element(desc, "titleStmt")
    element(title, "title", "Prayerbook for the Day of Atonement", type="main")
    for key, description in [
        ("trc", "AI-assisted image transcription"),
        ("mrk", "JLPTEI markup"),
    ]:
        resp = element(title, "respStmt")
        element(resp, "resp", description, key=key)
        element(
            resp,
            "name",
            "Codex",
            ref="urn:x-opensiddur:contributor:opensiddur.org/codex",
        )
    element(
        element(desc, "editionStmt"),
        "edition",
        "Opening front matter. Per-scan acceptance and review "
        "evidence are recorded in sources/marmorstein_yom_kippur_day/batches/.",
    )
    pub = element(desc, "publicationStmt")
    element(
        element(pub, "distributor"),
        "ref",
        "Open Siddur Project",
        target="https://opensiddur.org",
    )
    element(pub, "idno", ROOT_URN + "@" + project, type="urn")
    element(
        element(pub, "availability", status="free"),
        "licence",
        "Creative Commons Zero (Public Domain Dedication)",
        target="http://www.creativecommons.org/publicdomain/zero/1.0",
    )
    source = element(desc, "sourceDesc")
    bibl = element(source, "bibl")
    bibl.set(XML + "id", "daytime_source_bibl")
    element(bibl, "title", "Prayerbook for the Day of Atonement")
    element(bibl, "note", "Arrangement: Wolf Heidenheim.")
    element(bibl, "note", "English translation: Jenny Marmorstein.")
    element(bibl, "publisher", "Victor Goldschmidt Publishers")
    element(bibl, "pubPlace", "Basle")
    element(bibl, "date", "1965", when="1965")
    element(bibl, "idno", f"https://archive.org/details/{IDENTIFIER}", type="url")
    element(bibl, "date", "2026-12-02", type="accessed", when="2026-12-02")
    element(bibl, "ref", "Open Siddur source record", target=SOURCE_RECORD)
    element(bibl, "note", "Digital imaging and document preparation: Aharon N. Varady.")
    element(
        bibl,
        "note",
        "WH transcribes the cover monogram; the adjacent Hebrew text is its legend. "
        "The website preface from volume one is not part of this source transcription.",
        type="encoding",
    )
    front = element(element(root, "text"), "front")
    for page in pages:
        # Paratext belongs to the physical volume, including its other-language
        # title pages. Parallel assembly does not supply a counterpart's front.
        element(front, "pb", facs=page_image_url(IDENTIFIER, page["scan_page"] - 1))
        gate = f"daytime_front_s{page['scan_page']}"
        conditional_scope(
            front, gate, True, fs_type="opensiddur:paratext", feature="title-page"
        )
        if page["kind"] == "title":
            title_page = element(front, "titlePage")
            title_page.set(XML + "id", f"daytime_s{page['scan_page']}")
            title_page.set(XML + "lang", page["language"])
            doc_title = element(title_page, "docTitle")
            layout = layouts[str(page["scan_page"])]
            groups = [
                layout["main"],
                layout.get("sub", []),
                *layout["bylines"],
                layout["imprint"],
            ]
            if [index for group in groups for index in group] != list(
                range(len(page["lines"]))
            ):
                raise ValueError(
                    "Title layout must cover each printed line once, in source order"
                )
            source_lines(
                element(doc_title, "titlePart", type="main"),
                page["lines"],
                layout["main"],
            )
            if layout.get("sub"):
                source_lines(
                    element(doc_title, "titlePart", type="sub"),
                    page["lines"],
                    layout["sub"],
                )
            for indices in layout["bylines"]:
                source_lines(element(title_page, "byline"), page["lines"], indices)
            source_lines(
                element(title_page, "docImprint"), page["lines"], layout["imprint"]
            )
        elif page["kind"] == "copyright":
            title_page = element(front, "titlePage")
            title_page.set(XML + "lang", page["language"])
            title_page.set(XML + "id", f"daytime_s{page['scan_page']}")
            paragraph = element(title_page, "docImprint")
            for number, line in enumerate(page["lines"]):
                if number:
                    element(paragraph, "lb")
                append_words(paragraph, line)
        else:
            division = element(front, "div")
            division.set(XML + "id", f"daytime_s{page['scan_page']}")
            division.set(XML + "lang", page["language"])
            for number, line in enumerate(page["lines"]):
                paragraph = element(division, "p")
                language = page.get("line_languages", {}).get(
                    str(number), page["language"]
                )
                if language != page["language"]:
                    paragraph = element(paragraph, "foreign")
                    paragraph.set(XML + "lang", language)
                paragraph.text = line
        element(front, "j:endConditional", target="#" + gate)
    element(element(front.getparent(), "body"), "div", corresp=ROOT_URN)
    return root


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=SOURCETEXTS_ROOT)
    parser.add_argument("--project-directory", type=Path, default=PROJECT_DIRECTORY)
    args = parser.parse_args(argv)
    source = args.source_root / BOOK
    later = source / "batches/musaf_selichot_s430_s485"
    if (later / "encoding_recipe.json").exists():
        from .continuation import approved_recipe

        approved_recipe(later)
        if not (
            source / "batches/musaf_continuation_s380_s429/encoding_recipe.json"
        ).exists():
            raise ValueError("Musaf Selichot requires the approved continuation recipe")
    batch = source / "batches/musaf_opening_s324_s379"
    if not (batch / "encoding_recipe.json").exists():
        if (
            source / "batches/musaf_continuation_s380_s429/encoding_recipe.json"
        ).exists():
            raise ValueError("Musaf continuation requires the approved opening recipe")
        return _build(args)
    from .continuation import approved_recipe

    # Later receipts must not fail after earlier stages replace a consolidated index.
    approved_recipe(batch)
    continuation = source / "batches/musaf_continuation_s380_s429"
    if (continuation / "encoding_recipe.json").exists():
        approved_recipe(continuation)
    with tempfile.TemporaryDirectory(prefix="opensiddur-daytime-build-") as temporary:
        staged = copy(args)
        staged.project_directory = Path(temporary)
        originals = {}
        for project in PROJECTS.values():
            current = args.project_directory / project
            if current.exists():
                copied = staged.project_directory / project
                shutil.copytree(current, copied)
                for path in copied.glob("*.xml"):
                    originals[project, path.name] = path.read_bytes()
        _build(staged)
        # Every generated file was validated in the private build. Promote only
        # after all stages succeed; preserve unrelated files in the destination.
        candidates = [
            candidate
            for project in PROJECTS.values()
            for candidate in (staged.project_directory / project).glob("*.xml")
        ]
        promotions = []
        for candidate in sorted(
            candidates, key=lambda path: (path.name == "index.xml", str(path))
        ):
            old = originals.get((candidate.parent.name, candidate.name))
            data = candidate.read_bytes()
            if old == data:
                continue
            target = args.project_directory / candidate.parent.name / candidate.name
            current = target.read_bytes() if target.exists() else None
            if current != old:
                raise ValueError("Project changed during staged build: " + str(target))
            promotions.append((candidate, target, data))
        for candidate, target, data in promotions:
            target.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                dir=target.parent, delete=False
            ) as pending:
                pending_path = Path(pending.name)
                try:
                    pending.write(data)
                    pending.flush()
                    shutil.copymode(candidate, pending_path)
                    pending_path.replace(target)
                finally:
                    pending_path.unlink(missing_ok=True)
    return 0


def _build(args):
    source = args.source_root / BOOK
    from .repetition_before_selichot import preflight_existing_printings

    preflight_existing_printings(source, args.project_directory)
    reading_path = source / "front_resolved.json"
    reading = json.loads(reading_path.read_text(encoding="utf-8"))
    checklist = json.loads(
        (source / "batches/front_matter_s1_s4/checklist.json").read_text(
            encoding="utf-8"
        )
    )
    if (
        hashlib.sha256(reading_path.read_bytes()).hexdigest()
        != checklist["gates"]["adjudication"]["resolved_sha256"]
    ):
        raise ValueError("Stale front-matter adjudication hash")
    layouts = json.loads((source / "front_layout.json").read_text(encoding="utf-8"))
    documents = {
        lang: opening_document(lang, reading["pages"], layouts) for lang in PROJECTS
    }
    targets = [
        (args.project_directory / PROJECTS[lang] / "index.xml", root)
        for lang, root in documents.items()
    ]
    for path in write_documents(targets, validator=validate):
        print(path)
    if (source / "batches/morning_s5_s25/encoding_recipe.json").exists():
        from .morning import main as build_morning

        build_morning(
            [
                "--source-root",
                str(args.source_root),
                "--project-directory",
                str(args.project_directory),
            ]
        )
    if (source / "batches/pesuqei_s26_s57/encoding_recipe.json").exists():
        from .pesuqei import main as build_pesuqei

        build_pesuqei(
            [
                "--source-root",
                str(args.source_root),
                "--project-directory",
                str(args.project_directory),
            ]
        )
    if (source / "batches/nishmat_s58_s101/encoding_recipe.json").exists():
        from .continuation import main as build_continuation

        build_continuation(
            [
                "--source-root",
                str(args.source_root),
                "--project-directory",
                str(args.project_directory),
            ]
        )
    if (source / "batches/repetition_s102_s151/encoding_recipe.json").exists():
        from .repetition import main as build_repetition

        build_repetition(
            [
                "--source-root",
                str(args.source_root),
                "--project-directory",
                str(args.project_directory),
            ]
        )
    if (source / "batches/repetition_s152_s205/encoding_recipe.json").exists():
        from .repetition_before_selichot import main as build_before_selichot

        build_before_selichot(
            [
                "--source-root",
                str(args.source_root),
                "--project-directory",
                str(args.project_directory),
            ]
        )
    if (source / "batches/selichot_s206_s261/encoding_recipe.json").exists():
        from .selichot_opening import main as build_selichot_opening

        build_selichot_opening(
            [
                "--source-root",
                str(args.source_root),
                "--project-directory",
                str(args.project_directory),
            ]
        )
    if (
        source / "batches/shacharit_close_torah_s262_s323/encoding_recipe.json"
    ).exists():
        from .shacharit_close import main as build_shacharit_close

        build_shacharit_close(
            [
                "--source-root",
                str(args.source_root),
                "--project-directory",
                str(args.project_directory),
            ]
        )
    if (source / "batches/musaf_opening_s324_s379/encoding_recipe.json").exists():
        from .musaf_opening import main as build_musaf_opening

        build_musaf_opening(
            [
                "--source-root",
                str(args.source_root),
                "--project-directory",
                str(args.project_directory),
            ]
        )
    if (source / "batches/musaf_continuation_s380_s429/encoding_recipe.json").exists():
        from .musaf_continuation import main as build_musaf_continuation

        build_musaf_continuation(
            [
                "--source-root",
                str(args.source_root),
                "--project-directory",
                str(args.project_directory),
            ]
        )
    if (source / "batches/musaf_selichot_s430_s485/encoding_recipe.json").exists():
        from .musaf_selichot import main as build_musaf_selichot

        build_musaf_selichot(
            [
                "--source-root",
                str(args.source_root),
                "--project-directory",
                str(args.project_directory),
            ]
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
