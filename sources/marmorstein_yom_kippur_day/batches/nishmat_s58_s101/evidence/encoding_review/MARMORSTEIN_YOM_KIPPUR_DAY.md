# Heidenheim–Marmorstein: Day of Atonement

Digitize Volume IV, *Prayerbook for the Day of Atonement* (Basle, 1965),
from https://archive.org/details/mahzor-lyom-kipur-jenny-marmorstein-1965
and source record https://opensiddur.org/?p=68922.
Read SCAN_DIGITIZATION_INSTRUCTIONS.md and schema/JLPTEI-3.md before each batch.

Use separate projects `prayerbook_for_the_day_of_atonement-heidenheim-1965-he`
and `prayerbook_for_the_day_of_atonement-marmorstein-1965-en`.
The edition structural root is `urn:x-opensiddur:text:siddur:yom_kippur/daytime`.
Reuse existing canonical prayer/poem/Scripture URNs, with publication-qualified
transclusions for the documentary sequence. This volume does not replace Eve.

Inventory all 703 physical scans, including front matter and appendices.
Communicate one-based scan numbers; facs uses zero-based Archive leaves.
Keep printed labels and actual language/facing pairs independently evidenced.
Keep images outside Git. OCR is unverified discovery material.
Credit Heidenheim (arranger), Marmorstein (translator), and Varady (digital
imaging/document preparation) separately from digitization. The source record
supplies a CC0 dedication; do not import its first-volume preface as source text.

## Batch checklist

Current authoritative state: `sources/marmorstein_yom_kippur_day/progress.json`
and per-batch checklists; no historical plan grants acceptance.

- [x] Create coordinated worktrees on feat/marmorstein-yom-kippur-day.
- [x] Initialize processor submodules, own dependencies and compiled schema.
- [x] Inventory all 703 scans with shared scan/Archive utilities.
- [x] Cache scans1–66 and preflight images outside Git.
- [x] Accept front matter scans1–4 as coherent preliminary unit.
- [x] Accept opening morning preparation scans5–25, before Barukh Sheamar.
- [x] Accept Pesuqei de-Zimrah scans26–57, from Barukh Sheamar through the
  Song at the Sea and closing verses; next scan58 begins Nishmat.
- [ ] Continue subsequent large coherent batches from their actual boundaries.

For every batch, complete and record:
1. Exact scope/image hashes and primary full-page reading.
2. Blind independent second reading (Claude Opus5.5 medium; authorized GPT6.2
   Astra fallback). Preserve actual model/effort, raw output and failures.
3. Compare every word/point, layout, rubric, omission, repetition; adjudicate.
   Each unresolved question gets its own neutral enlarged-image agent before
   asking the user, and every user pointing question precedes its inline image.
4. Faithful JLPTEI with chapter/verse milestones, citations as notes, true source
   typos in sic/corr, local instructions/conditions, and reused canonical URNs.
5. Independent guideline, identity, translation-alignment and recitation review.
6. Schema, names, feature, registry, refdb and relevant behavior checks.
7. Build documentary Hebrew and parallel PDF/HTML; add expanded routes only for
   complete reviewed sequences. Inspect links, provenance, notes, direction,
   columns, hierarchy and true/false/undecided conditions.
8. Independent review of frozen PDFs/HTML, screenshots and complete QA reports.
9. Bind approvals to current artifact/input hashes, resolve blocking findings,
   update accepted scan count, commit and push linked PRs after acceptance.

Do not count partial excerpts or drafts as accepted scans. Do not fill translation
gaps from other witnesses. Merge processor dependencies before companion projects.
Keep exporter fixes in separate focused PRs and release submodule pins unchanged.

Current accepted coverage: physical scans 1–57 of 703; scan 58 begins Nishmat.
Scans 26–57 have completed primary and blind reading, independent fine-mark
comparison, human adjudication, guideline/alignment/order review, and independent
final PDF/HTML review. All gates and hashes are in `batches/pesuqei_s26_s57`.
The two detached scan 46 strokes are user-confirmed printing blemishes.

The documentary sequence retains Hebrew-only Psalm 91/150 repetitions and the
missing English Psalm 136:25 and Exodus 15:19. Canonical identities are reused;
new registry entries are edition contexts. Hebrew Song at the Sea has 19 logical
verse-lines (18 verses plus the repeated closing verse), preserving the scan 54/56
boundary inside verse 9. English remains prose. Printed “paeons” is retained;
only five obvious English source errors receive sic/corr. Responsive logical
verse lines do not claim to reproduce the source's fixed brickwork typography.

The guarded importer generates 170 schema-valid XML files and two book settings.
Final documentary Hebrew and parallel proofs have 22 and 51 PDF pages respectively,
with all 57 physical scans represented in the parallel export. Source-link bounds,
phone/desktop HTML, notes, Contents and Shabbat/gender cases pass. Exporter PR 365
is merged (17f63399756deac8259958d7db18ece674eab804). The new batch also corrects
the inventory input key for already verified facing pairs 6–19; their words,
language and facsimiles are unchanged. Full/expanded daytime Shacharit remains
outside this partial volume's accepted scope.

The opening checkpoint scans 5–25 retains the human-confirmed attribution
“תפלת רבי נחוניא בן הקנה.” and source spaces before periods on scans 11 and 13.
Scans 20–25 remain Hebrew-only. Its historical acceptance evidence remains in
`batches/morning_s5_s25`; the two service-spine appends are explicitly reviewed
amendments, and 107 earlier XML files remain byte-identical.
