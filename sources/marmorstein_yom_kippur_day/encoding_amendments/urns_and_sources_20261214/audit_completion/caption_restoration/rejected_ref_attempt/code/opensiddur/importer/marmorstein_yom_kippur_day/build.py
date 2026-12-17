"""Build the daytime documentary witnesses from adjudicated source evidence."""

import argparse
import hashlib
import json
import shutil
import tempfile
from copy import copy
from pathlib import Path

from opensiddur.common.constants import PROJECT_DIRECTORY, SOURCETEXTS_ROOT
from opensiddur.importer.heidenheim_1965.header import source_bibl
from opensiddur.importer.scan import roundtrip as scan_roundtrip
from opensiddur.importer.scan.authoring import (
    XML,
    append_words,
    conditional_scope,
    element,
    page_break,
    tei_document,
)
from opensiddur.importer.util.validation import validate

from . import BOOK, IDENTIFIER, PROJECTS, ROOT_URN, SOURCE_RECORD
from .roundtrip import OWNED_PROJECTS, record_generated_xml, stage_cli, write_documents


def managed_outputs(source):
    """Load explicit reviewed file ownership; older source sets keep their guards."""
    path = source / "encoding_amendments/urns_and_sources_20261214/managed_outputs.json"
    if not path.exists():
        return None
    record = json.loads(path.read_text(encoding="utf-8"))
    if record.get("status") != "reviewed_generated_xml_ownership" or not isinstance(
        record.get("managed_xml"), list
    ):
        raise ValueError("Complete replay requires reviewed generated-file ownership")
    if not record["managed_xml"]:
        raise ValueError("Generated-file ownership must not be empty")
    return record


def source_lines(parent, lines, indices):
    for number, index in enumerate(indices):
        if number:
            element(parent, "lb")
        append_words(parent, lines[index])


def opening_document(lang, pages, layouts):
    project = PROJECTS[lang]
    root, source = tei_document(
        lang,
        project,
        ROOT_URN,
        "Prayerbook for the Day of Atonement",
        "Opening front matter. Per-scan acceptance and review "
        "evidence are recorded in sources/marmorstein_yom_kippur_day/batches/.",
    )
    source_bibl(
        source,
        xml_id="daytime_source_bibl",
        title="Prayerbook for the Day of Atonement",
        identifier=IDENTIFIER,
        accessed="2026-12-02",
        record=SOURCE_RECORD,
        notes=[
            ("Digital imaging and document preparation: Aharon N. Varady.", None),
            (
                "WH transcribes the cover monogram; the adjacent Hebrew text is its legend. "
                "The website preface from volume one is not part of this source transcription.",
                "encoding",
            ),
        ],
    )
    front = element(element(root, "text"), "front")
    for page in pages:
        # Paratext belongs to the physical volume, including its other-language
        # title pages. Parallel assembly does not supply a counterpart's front.
        page_break(front, IDENTIFIER, page["scan_page"])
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


@stage_cli
def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=SOURCETEXTS_ROOT)
    parser.add_argument("--project-directory", type=Path, default=PROJECT_DIRECTORY)
    args = parser.parse_args(argv)
    source = args.source_root / BOOK
    if (
        source
        / "batches/neilah_close_evening_appendices_s660_s703/encoding_recipe.json"
    ).exists() and not (
        source / "batches/minchah_close_neilah_s602_s659/encoding_recipe.json"
    ).exists():
        raise ValueError("Neilah conclusion requires its preceding opening recipe")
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
    from .continuation import approved_recipe

    # Later receipts must not fail after earlier stages replace a consolidated index.
    if (batch / "encoding_recipe.json").exists():
        approved_recipe(batch)
    continuation = source / "batches/musaf_continuation_s380_s429"
    if (continuation / "encoding_recipe.json").exists():
        approved_recipe(continuation)
    with tempfile.TemporaryDirectory(prefix="opensiddur-daytime-build-") as temporary:
        staged = copy(args)
        staged.project_directory = Path(temporary) / "project"
        originals = {}
        ledger = managed_outputs(source)
        seed = None
        if ledger is not None:
            seed = scan_roundtrip.seed_managed_stage(
                args.project_directory,
                staged.project_directory,
                OWNED_PROJECTS,
                ledger["managed_xml"],
                accepted=ledger.get("accepted_c14n_sha256"),
            )
            originals = seed.original_xml
        else:
            for project in OWNED_PROJECTS:
                current = args.project_directory / project
                if current.exists():
                    copied = staged.project_directory / project
                    shutil.copytree(current, copied)
                    for path in copied.glob("*.xml"):
                        originals[project, path.name] = path.read_bytes()
        original_settings = {}
        for project in OWNED_PROJECTS:
            settings = args.project_directory.parent / "settings" / project
            if settings.exists():
                copied_settings = Path(temporary) / "settings" / project
                shutil.copytree(settings, copied_settings)
                for path in copied_settings.rglob("*.yaml"):
                    original_settings[path.relative_to(Path(temporary))] = (
                        path.read_bytes()
                    )
        from contextlib import nullcontext

        from opensiddur.importer.util.divine_name_contexts import (
            historical_title_marking,
        )

        from .attributions import amend_final_attributions
        from .continuation import private_complete_replay, reviewed_following_witnesses
        from .neilah_close import BATCH as FINAL_BATCH
        from .neilah_close import SERVICES as FINAL_SERVICES
        from .neilah_close import load_recipe as load_final_recipe
        from .titles import AMENDMENT as TITLE_AMENDMENT
        from .titles import amend_reviewed_titles

        # Authenticate archive/catalogs and restore only known corrected inputs.
        amend_reviewed_titles(source, staged.project_directory, restore=True)
        amend_final_attributions(source, staged.project_directory, restore=True)
        title_replay = (
            historical_title_marking
            if (source / TITLE_AMENDMENT).exists()
            else nullcontext
        )
        with record_generated_xml() as generated:
            with private_complete_replay(), title_replay():
                _build(staged)
        if (source / FINAL_BATCH / "encoding_recipe.json").is_file():
            reviewed_following_witnesses(
                load_final_recipe(source / FINAL_BATCH),
                {
                    phase: value
                    for phase, value in FINAL_SERVICES.items()
                    if phase != "neilah_close"
                },
                staged.project_directory,
            )
        amend_final_attributions(source, staged.project_directory)
        from .factoring import apply_reviewed_factors, include_factored_outputs

        with record_generated_xml() as factored_outputs:
            apply_reviewed_factors(
                source, staged.project_directory, args.project_directory
            )
        include_factored_outputs(
            generated, factored_outputs, ledger["managed_xml"] if ledger else None
        )
        # Current policy is restored before final cleanup/audit; legacy marking
        # cannot reach promoted output, even when replay raises an exception.
        with record_generated_xml() as title_outputs:
            amend_reviewed_titles(source, staged.project_directory)
        if not title_outputs <= generated:
            raise ValueError("Title cleanup changed an ungenerated document")
        from .encoding import amend_reviewed_captions

        with record_generated_xml() as caption_outputs:
            amend_reviewed_captions(source, staged.project_directory)
        if not caption_outputs <= generated:
            raise ValueError("Caption amendment changed an ungenerated document")
        from .encoding import amend_reviewed_scripture

        with record_generated_xml() as scripture_outputs:
            amend_reviewed_scripture(source, staged.project_directory)
        if not scripture_outputs <= generated:
            raise ValueError("Scripture amendment changed an ungenerated document")
        from .encoding import amend_reviewed_structural_references

        with record_generated_xml() as structural_outputs:
            amend_reviewed_structural_references(source, staged.project_directory)
        if not structural_outputs <= generated:
            raise ValueError("Structural amendment changed an ungenerated document")
        from .encoding import repair_reviewed_captions, restore_reviewed_captions

        with record_generated_xml() as restored_caption_outputs:
            restore_reviewed_captions(source, staged.project_directory)
            repair_reviewed_captions(source, staged.project_directory)
        if not restored_caption_outputs <= generated:
            raise ValueError("Caption restoration changed an ungenerated document")
        if seed is not None:
            scan_roundtrip.verify_managed_stage(
                seed, staged.project_directory, generated
            )
        # Every generated file was validated in the private build. The final
        # reviewed attribution and canonical-part amendments are applied only
        # after the rich recipe and following-witness checks.
        # Promote only
        # after all stages succeed; preserve unrelated files in the destination.
        candidates = [
            candidate
            for project in OWNED_PROJECTS
            for candidate in (staged.project_directory / project).glob("*.xml")
        ]
        surviving = {
            (candidate.parent.name, candidate.name) for candidate in candidates
        }
        deletions = []
        for key in originals.keys() - surviving:
            if key[1] == "index.xml":
                raise ValueError("Cannot remove a project index during staged build")
            target = args.project_directory / key[0] / key[1]
            if not target.exists() or target.read_bytes() != originals[key]:
                raise ValueError("Project changed during staged build: " + str(target))
            deletions.append(target)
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
        for candidate in (Path(temporary) / "settings").rglob("*.yaml"):
            target = args.project_directory.parent / candidate.relative_to(
                Path(temporary)
            )
            data = candidate.read_bytes()
            if target.exists() and target.read_bytes() == data:
                continue
            previous = original_settings.get(candidate.relative_to(Path(temporary)))
            current = target.read_bytes() if target.exists() else None
            if current != previous:
                raise ValueError("Settings changed during staged build: " + str(target))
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
        for target in deletions:
            target.unlink()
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
    if (source / "batches/musaf_close_minchah_s486_s541/encoding_recipe.json").exists():
        from .musaf_close_minchah import main as build_close_minchah

        build_close_minchah(
            [
                "--source-root",
                str(args.source_root),
                "--project-directory",
                str(args.project_directory),
            ]
        )

    if (source / "batches/minchah_repetition_s542_s601/encoding_recipe.json").exists():
        from .minchah_repetition import main as build_minchah_repetition

        build_minchah_repetition(
            [
                "--source-root",
                str(args.source_root),
                "--project-directory",
                str(args.project_directory),
            ]
        )

    if (
        source / "batches/minchah_close_neilah_s602_s659/encoding_recipe.json"
    ).exists():
        from .minchah_close_neilah import main as build_minchah_close_neilah

        build_minchah_close_neilah(
            [
                "--source-root",
                str(args.source_root),
                "--project-directory",
                str(args.project_directory),
            ]
        )

    if (
        source
        / "batches/neilah_close_evening_appendices_s660_s703/encoding_recipe.json"
    ).exists():
        from .neilah_close import main as build_neilah_close

        build_neilah_close(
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
