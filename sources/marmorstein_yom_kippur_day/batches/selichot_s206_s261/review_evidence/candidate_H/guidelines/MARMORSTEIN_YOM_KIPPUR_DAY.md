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
- [x] Accept Nishmat through the silent Amidah, scans58–101.
- [x] Accept the Shacharit repetition opening, scans102–151 (50 scans), ending
  before scan152's ובכן לך הכל יכתירו / לאל עורך דין. Source, encoding,
  alignment and final Hebrew/parallel PDF/HTML reviews are complete.
- [x] Accept repetition continuation scans 152–205 (54 physical scans),
  including independent final documentary Hebrew and parallel PDF/HTML approval.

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

Current accepted coverage: physical scans 1–205 of 703; 498 remain. Scan 206 begins Shacharit Selichot.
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

At the earlier scans 26–57 checkpoint, the guarded importer generated 170 schema-valid XML files and two book settings.
That earlier checkpoint’s documentary Hebrew and parallel proofs had 22 and 51 PDF pages respectively,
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

## Accepted continuation: scans 58–101

This batch runs from Nishmat through the silent Amidah, including Yotzer
alternatives, Shema, Ashamnu and Al Chet. Its 137 units add 272 prayer-word
witnesses and four new or amended structural files; the complete current project
pair contains 444 schema-valid XML files. All 44 scans have primary and blind
independent reading, fine-mark adjudication, guideline/alignment/order review,
and independent final PDF/HTML approval. Source question 9 was resolved by a
neutral dedicated reader with the full page’s font context, reading קו״ח as
קהל וחזן; primary agrees. No human confirmation is claimed for that answer.
Current receipts and immutable review history are in `batches/nishmat_s58_s101`.

Responsive Ofan stays in one source file, with 22 paired service-row boundaries.
Weekday and Shabbat piyyutim remain continuous alternatives. The Frankfurt order
keeps its documentary position; no expanded daytime route is supplied. Reuse
includes the registered legacy Chatanu Tzurenu identity rather than creating a
duplicate prayer URN. Variants anchor at their actual words. Optional page
transitions retain their original inside-scope marker and an unconditional
resumption. Interword separators precede the next canonical range so standalone
parallel rows do not acquire leading indentation.

The guarded production build reproduces all 444 reviewed files byte for byte;
168 earlier XML files remain unchanged. Fifty tests and 41 subtests pass. Names,
features, the 41,581-record registry/reference graph and both book profiles pass.
Final documentary PDFs have 32 Hebrew and 83 parallel pages; all 101 physical
scans are represented in the parallel export. Both HTML profiles pass 390/1280
browser checks, including six Shabbat insertions in each language under five
setting routes. Known Shabbat includes without brackets; definite weekday omits.
Final artifacts and receipts are under the accepted `nishmat_s58_s101` output.

Exporter PR 368 is merged as `94f3c227d155c959de26825d6b28a61347628188`.
Its marker module is byte-identical to the independently reviewed code used in
the accepted proofs. Merge remaining processor dependencies before the companion
project PR. No full-volume, complete/expanded Shacharit or
missing-translation coverage is claimed. That historical checkpoint continued at scan 102. The accepted coverage above
and the current source progress record determine where work resumes.


## Accepted continuation: scans 152–205

All 54 physical scans are accepted after full source, guideline, identity, alignment,
order, generated XML and independent final Hebrew/parallel PDF/HTML review.
Current accepted coverage: physical scans 1–205 of 703; 498 remain. Scan 206 begins
Shacharit Selichot. Receipt `batches/repetition_s152_s205/acceptance.json` is
current; rejected presentation candidates remain as history. תְּיַסֵּד retains
explicit critically uncertain tsere (patah possible), not false certainty.

Canonical providers preserve separate earlier/later printings. Four untranslated
English counterparts remain absent. All 705 production XML files match reviewed
staging; 186 batch files passed schema. Source word, page, role, conditional and quotation
ranges and full exact PDF/HTML manifests were independently approved. Separate
exporter dependencies 369/370/371 precede processor 366 and projects 122; source 62
carries corresponding evidence. No complete repetition/expanded daytime service
or full volume is claimed. Durable proofs are outside Git in the accepted batch
output. Continue at scan 206.


## In-progress continuation: scans 206–261

The next larger batch begins at the Shacharit Selichot heading and covers 56
physical scans. It ends after the complete supplication on scan 261; scan 262
begins a new responsive sequence. This is an internal Selichot boundary, not the
end of Selichot. The accepted prefix remains 1–205 until all checklist gates pass.

The source portfolio is `batches/selichot_s206_s261`. Primary and blind readings
must cover every page and fine-mark class. Preserve complete poems as separate reusable works, including continuations on
interleaved pages. The user settled scans 244–247 explicitly: Shofet Kol Haaretz
is recited on all days; Sarei Qodesh stanzas are added on Shabbat at their printed
interleaved positions. They are not mutually exclusive complete alternatives. Keep Frankfurt and ordinary supplication tracks separate and
locally conditional. Repeated attributes and refrains reuse canonical identities
while preserving each actual printing and its facsimile. A generic “many
communities” rubric must not be turned into an unsupported named regional rite.

Acceptance requires source adjudication, existing-identity and exact-extent
checks, independent guideline/alignment/order review, generated XML validation,
and independent final Hebrew/parallel PDF and HTML review. The accepted XML
baseline through scan 205 is frozen for preservation checks. Commit and push the
three companion PRs only after these gates pass.

### Selichot arrangement contexts and reusable words

For this batch only, apply the URN scheme’s ordered biblical-composite exception
explicitly to the documentary chains headed If Avonot, Layy Hayeshuah, Al Tavo,
Tov Adonai Lakkol, Hinneh Mah Tov, Ladonai Hayeshuah, the supplications after
Shofet, and the ordinary/Frankfurt scriptural petitions. Their outer `siddur:`
correspondences identify an edition arrangement, not new canonical prayers.
Keep existing prayer identities on bounded recognized parts, including
`prayer:zekhor_rachamekha`. Nonbiblical joins must not acquire biblical identities.
Only complete verified verses/subverses supply canonical Bible correspondences;
adapted, partial and repeated quotations retain bounded source attribution and
local occurrence scopes. End every scope before the next unrelated part.

Reuse the existing exact three-word invocation identity
`prayer:even_haroshah/1`, with one canonical provider and separate literal
publication occurrences. Do not import English into untranslated occurrences.
Keep the regional selection for `prayer:vidui/15` in a composition wrapper;
its reusable `prayer:vidui/7` insert remains available independently of that
occurrence’s regional condition. Independently verified new poem stanzas use
stable ordinal `stanza_N` identities; response/reading rows remain separate.
The current Adabberah source analysis distinguishes 34 stanzas and 51 performance
parts. These decisions do not by themselves establish batch acceptance.


Opening-Selichot human questions 1–15 are settled in the current source
records. Later individual enlarged-image adjudications are recorded separately;
no current human source-reading question remains open. The scan 206 list retains its own pointing, including השם without the
shin dagesh printed in the later incipit. Source attributions are anchored
commentary at their actual positions around the invocations. The German
shortened-order statement is source commentary before the first paired prayer
row; the anonymous full-order condition separately gates the nine additional
poems and their preceding frames/invocations only through Emunim. It does not
assign that custom to a named community or omit later sections by inference.
Generic documentary settings leave circumcision explicitly undefined; explicit
reader true/false settings select or omit that insertion. Two supplementary
parentheticals in El Melekh remain independently marked and undecided.
Documentary reprise anchors select the actual displayed complete cycle or
refrain occurrence. Those anchors include paratext and are navigation targets,
not word-only ranges for a future expanded edition. Cross-page quotations keep
one context scope with their internal facsimile markers. These implementation
records do not supersede the acceptance gates or advance the accepted prefix.


The rejected candidate C exposed empty Aseh ranges, detached initial role labels,
and an inverted English clause in El Erekh Appayim. The current candidate repairs
these with a bounded existing opening-phrase correspondence, locally selected
literal performance labels, and a coherent bilingual clause with its Hebrew
midpoint role preserved. Source strophes remain independent of those display
turns. Verified acrostic graphemes and bounded explicit quotations are recorded
by source coordinates; unverified signature decoding is not asserted.

A separate `exodus_34_6_printing_206` source projection exposes the complete
already printed verse and existing subdivisions without adding another service
recitation. Its literal source performance remains intact. The two scan248
Jerusalem forms receive the standing meteg–CGJ–hiriq encoding convention as an
explicit normalization, not as a claim of a visible meteg. The human-confirmed
scan218 exception remains without that meteg. These repairs are provisional
until the new frozen candidate passes the complete remaining acceptance gates.
