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

Current accepted coverage: scans 1–659 of 703. 44 remain; continue at scan 660.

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
- [x] Accept Shacharit Selichot opening scans 206–261 (56 physical scans),
  including independent final documentary Hebrew and parallel PDF/HTML approval.

- [x] Accept the remaining Shacharit material and Torah service, scans262–323.
- [x] Accept the Musaf opening, scans324–379.
- [x] Accept the Musaf continuation and Avodah, scans380–429.
- [x] Accept Musaf Selichot and confession material, scans430–485, including
  independent final Hebrew/parallel PDF and HTML review.

- [x] Accept Musaf conclusion and Minḥah opening, scans486–541, with independent
  final Hebrew/parallel PDF and HTML review.
- [x] Accept the Minḥah repetition and Selichot, scans542–601 (60 scans), ending
  after the standard martyr excerpt and before scan602’s alternative sequence.
  Source, encoding and independent final PDF/HTML gates are complete.
  Scans554–555 are Hebrew-only printed pages285–286; no English
  counterpart is supplied from an earlier occurrence.
  In the Metz route, retain the first מיכאל מימין reprise, then omit ובכן שרפים,
  the complete אראלי הוד poem and its closing מיכאל reprise as one continuous
  scope. Resume at ובכן לך תעלה קדשה. The user confirmed the endpoint so that
  Metz does not repeat מיכאל twice consecutively; both occurrences remain in
  the other route. Preserve the adjudication in this batch's source evidence.


- [x] Accept Minḥah conclusion and Neʿilah opening, scans602–659 (58 scans).
  Minḥah ends at622; Neʿilah starts at623. End after the complete regional poem אדון כתקח מועד
  and its translation, retaining scan658’s forward regional directions.
  Full expanded Neʿilah is not claimed at this boundary.

- [ ] Accept Neʿilah conclusion, evening service and appendices, scans660–703
  (44 scans), including independent source, encoding and final PDF/HTML review.
  This batch is in progress; accepted coverage remains659/703 until all gates pass.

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

Historical checkpoint: physical scans1–541 of703 were then accepted; scan542 was next.
The authoritative accepted coverage is recorded above and in source progress.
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
At this historical checkpoint, scans 1–205 were accepted; scan 206 began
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
output. The accepted continuation below supersedes that next-scan checkpoint.


## Accepted continuation: scans 206–261

This accepted larger batch begins at the Shacharit Selichot heading and covers 56
physical scans. It ends after the complete supplication on scan 261; scan 262
begins a new responsive sequence. This is an internal Selichot boundary, not the
end of Selichot. All acceptance gates passed; the accepted prefix is now 1–261.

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
one context scope with their internal facsimile markers. These decisions are independently reviewed and bound to the current acceptance record.


The rejected candidate C exposed empty Aseh ranges, detached initial role labels,
and an inverted English clause in El Erekh Appayim. The current candidate repairs
these with a bounded existing opening-phrase correspondence, locally selected
literal performance labels, and a coherent bilingual clause with its Hebrew
midpoint role preserved. Source strophes remain independent of those display
turns. Verified acrostic graphemes and bounded explicit quotations are recorded
by source coordinates; unverified signature decoding is not asserted.

A separate `exodus_34_6_printing_206` source projection exposes the complete
already printed verse and existing subdivisions without adding another service
recitation. Its literal source performance remains intact. The two scan 248
Jerusalem forms receive the standing meteg–CGJ–hiriq encoding convention as an
explicit normalization, not as a claim of a visible meteg. The human-confirmed
scan 218 exception remains without that meteg. These repairs have independent source, encoding and final PDF/HTML approval.
The final source/PDF candidate is H; all 828 production XML files and both settings are
byte-identical to its frozen manifest. All 483 bilingual spoken parts pair.
All 34 documentary reprises have separate paragraphs; 122 Hebrew role labels
stay local, and 20 source-caption notes attach at their exact edition targets.
The 17 condition-caption contexts retain scope through their explicit closers.

Both PDFs converged in 3 passes and passed independent review through colophons;
all earlier accepted pages remain pixel-identical. Original H HTML exposed two
reader-only defects, retained as rejected evidence. Separate PR 373 fixes paired
heading Contents landings and blank rows under decided conditions. Its final
HTML-only supplement is independently approved without changing source XML or
PDFs. PR 372 fixes edition-qualified annotation lookup. These join #369/#370/#371
as processor dependencies before #366, then revalidate projects #122.

Book checks pass 118 tests and 150 subtests; annotation-exporter suite 2,525 / 2,363;
HTML-relevant suite 205 / 753. At the scans 206–261 checkpoint, acceptance was recorded in
`batches/selichot_s206_s261/acceptance.json`; the accepted continuation follows below.


## Accepted continuation: scans 262–323

This 62-scan batch covers the confession, Shacharit conclusion, priestly blessing,
Avinu Malkenu, Torah and Haftarah readings, and return of the Torah. It ends
before scan 324’s independent prayer for the reader. Current acceptance is recorded in
`batches/shacharit_close_torah_s262_s323/acceptance.json`; source, encoding and
final presentation gates are complete.

Accepted Shacharit conclusion and Torah service, scans 262–323 (62 scans).
All source, guideline, identity, alignment and final Hebrew/parallel PDF/HTML
reviews are complete, with hash-bound evidence in the source batch. The Metz
route moves Hashivenu before the Al Tira block; Umeahavatkha closes both routes.
Partial Amarti/Hayom selections do not claim complete canonical work coverage.
The two-chapter Haftarah shares one heading, and missing English stays absent.
Three complete canonical assemblies and four nonperforming verse projections
preserve documentary wording and facsimile provenance. Exporter PR 374 resolves
scan backlinks against visible page transitions. Production regeneration matches
all 1,030 XML files; 826 earlier source files remain byte-identical, with only the
two morning service spine appends. Merge processor dependencies before projects.


## Accepted Musaf opening: scans324–379

The cantor preparations, silent Musaf and opening repetition through the first
Adir Adirenu are accepted, with all56 scans independently read and reviewed.
The source question on scan362 is בִּבְדֽוּדֵי; no sic/corr is needed.
All six source questions are resolved. Current evidence and checklist:
`sources/marmorstein_yom_kippur_day/batches/musaf_opening_s324_s379/acceptance.json`.

Pure works retain canonical ownership. Derived structural row renditions pair
474 complete bilingual occurrences and two Hebrew-only occurrences, preserving
716 semantic roles,182 printed directions/captions,11 variant notes and seven
reprise links. Signed alternatives are apparatus notes; missing translations
remain absent. Community endings and Shabbat passages have independent runtime
checks with known true, false and unknown settings. The Al Chet alternatives
join one shared refrain and common continuation. Unspecified communities stay
explicitly labeled; do not assign their custom to all other communities.

Eleven new works and105 complete stanza identities have separately reviewed
ownership and extent; existing identities are reused elsewhere. The entire
1302-file project pair reproduces the reviewed outputs, with all1028 earlier
non-index XML files unchanged. Final Hebrew136-page and parallel312-page PDFs
and desktop/mobile HTML have independent presentation approval. Earlier PDF
prefixes of114 Hebrew and265 parallel pages are pixel-identical. This does not
claim complete Musaf or an expanded daytime recitation route; next scan380.

## Accepted Musaf continuation: scans 380–429

Accepted coverage is429/703 physical scans;274 remain, next430. This installment finishes the current Musaf continuation through Ammitz Koach and its printed epilogues. It adds172 XML modules and extends the two existing service files without changing their earlier words or contexts.

Review covers616 source blocks,366 bilingual occurrence rows,256 role cues,682 acrostic carriers and all six signed Hebrew variants.32 existing canonical identities are reused with bounded extents;18 new work roots are registered. Pure work paragraphs remain independent of responsive documentary rows. Rebuild guards permit owned apparatus transclusions while rejecting structural collisions.

All170 daytime importer tests pass. Independent reviews approved source readings and guideline adherence,1222 runtime condition checks,264 exact canonical stanza transclusions, and the final153-page Hebrew and356-page parallel PDFs plus desktop/mobile HTML. All earlier compiled content and the first133/309 PDF pages respectively are unchanged. The source batch acceptance record binds the final hashes and review evidence. Historical OCR misreadings of ע״ס as ע״ם are explicitly superseded across all four volumes without changing immutable blind-reading records.

## Accepted Musaf Selichot and confession: scans430–485

All56 physical scans are accepted, bringing the volume to485/703;218 remain, next486. The batch adds250 XML files and appends the two existing Musaf continuation entries. A guarded full rebuild produces1724 exact files, preserving1472 prior files byte-for-byte and permitting only the two reviewed service appends.

There are268 source blocks,87 reusable units,968 source parts and528 documentary rows:367 bilingual and161 Hebrew-only. English476–485 is absent; English directions on those leaves belong to the Hebrew witness. Existing prayer identities are reused in94 exact associations; ten genuinely new poem roots and6736 documentary contexts are registered. Biblical quotations have exact chapter/verse scope. Source paragraphs and verse clauses remain independent from documentary alignment, including14 prose English translations and seven Hebrew page-spanning clauses.

Frankfurt alternatives remain complete chains, Ki Anu responses follow horizontal call/response order, and the two penalty orders rejoin one full refrain. Six optional-word settings reuse existing identities; Shabbat and regional controls are checked in true, false and undecided states. The abbreviated short-Selichot notice is preserved without guessing an unprinted omission extent.

All189 importer tests and210 subtests pass, with302 runtime assertions,48 standalone canonical/projection probes and320 actual HTML conditional checks. Final174-page Hebrew and400-page parallel PDFs and desktop/mobile HTML are independently approved; the prior150/353 PDF pages remain pixel-identical. A late signed-variant separator before a colon was removed without changing source words or points and the affected output was freshly reviewed. Acceptance records bind exact inputs, artifacts and review hashes.


## Divine Name conventions after the upstream merge

The current instructions in `schema/JLPTEI-3.md` govern every later batch and
regeneration. All 1,724 documentary files through physical scan 485 are rebuilt
with the shared Divine Name marker: 6,570 names, with prefixes outside and
substitute spellings typed as circumlocutions. Three numerical abbreviations
are explicit `tei:num` values, and the four reviewed other-god references remain
unmarked. Independent semantic review covers nominal epithets in both languages, explicit
non-God exclusions, and all
3,532 acrostic segments. No source words, points, source-page links, canonical
identities or conditional structures change. Upstream whole-block milestone
hoisting is retained, with documentary source-line rows preserving their cues
and attachments in PDF and their nested-line indentation in HTML.

Earlier acceptance receipts remain historical evidence. The hash-bound current
convention amendment is
`sources/marmorstein_yom_kippur_day/conventions/divine_names_2026_12_09/amendment.json`.
This normalization does not advance coverage: 485/703 accepted, next 486.


## Shared pipeline migration — 12 December 2026

PR #366 is rebased after shared-unit PR #422. Daytime units use
`heidenheim_1965.units` and `Volume`; numeric rubric annotations live in the shared
renderer, and scan helpers provide document headers, source pointers and page
breaks. The historical day-one builder has no compatibility re-exports.

Every XML stage accepts the common `--check`, `--diff` and `--overwrite` flags.
Because later recipes consolidate earlier service files, a stage check replays
the complete available recipe chain privately and compares the final files the
pipeline actually generated. It never substitutes copied project files for
recipe output. Explicit overwrite rebuilds that same complete chain. Normal
incremental invocations retain their existing ordering and approval guards.
Settings are staged beside the temporary project tree and promoted only after
all stages pass, with concurrent-change checks.

At the user's direction, published prayer segments do not carry speaker-role
`ana` annotations. Printed descriptions keep their existing labels and role
correspondences; prayer words never acquire an instruction-role identity.
The source recipes retain their adjudicated performance evidence for rendering
and grouping. Historical review snapshots remain immutable and hash-checked;
only explicitly supported current output conventions are applied to trusted
snapshot trees. Source words, pointing, conditions, references and acrostics
remain unchanged, and no additional scan pages are claimed.

## Musaf conclusion and Minḥah, scans 486–541

The batch closes Musaf with complete Yom Ata Lekhapper and Lael Attah Ellohay
poems and begins Minḥah, through the silent Amidah's final petitions. The
reusable poems keep their own coherent stanza/quotation scopes; performance
turns and documentary bilingual rows do not redefine those units. The Minḥah
Torah service includes the printed Leviticus reading, Jonah and Micah passages,
and the bounded Psalm 24 conclusion. Hebrew-only passages retain their genuine
English gaps. Frankfurt penalty orders and independent optional words retain
separate local conditions; no unrelated regional custom is inferred.

All 56 physical pages have independent full-image readings, collation and
adjudication. The 28 human questions and 248 dedicated fine-mark questions are
closed. Physical readings retain inline variants, abbreviated repeat cues,
page-break hyphens and graphic markers separately from logical prayer words.
Current offsets are rebound to the adjudicated pages; immutable primary-reader
provenance and earlier draft offsets remain explicitly historical.

The source freeze is recorded in the batch's encoding_recipe.json and
review/final_source_page_rebinding_review.json. Its 2,010 generated XML files
contain 8,137 Divine Name spans, independently checked against the current
rules and this edition's translation. Explicit project/verse exclusions take
precedence over generic positive contexts in both marking and auditing.
The Hebrew and German portions of mixed navigation captions keep their own
language spans. Independent final PDF/HTML acceptance is recorded separately
from source approval; this section alone does not advance accepted coverage.

Final batch acceptance: all 56 scans486–541 are accepted. The final documentary
Hebrew PDF has 190 pages; the parallel PDF has 437 pages.
Desktop/mobile HTML, true/false/undecided conditions and note/navigation
interactions pass. Independent exact-artifact reviews and consolidated recipe
replay are recorded in the source batch acceptance. Coverage is541/703;162remain.


## Minḥah repetition and Selichot, scans 542–601

The next 60-scan batch extends the documentary Minḥah service through the
printed repetition and its Selichot. Coherent piyyutim remain reusable units;
source-line alignment, speaker captions and page boundaries remain independent
of their canonical stanza and biblical scopes. The Metz omission retains the
opening Michael reprise and omits the poem with its closing reprise. Regional
shortened sequences and the Tiher/Hayyom Kammah choice use locally scoped
conditions without claiming an unencoded future destination.

All 60 pages have independent image readings, collation and source adjudication.
The 22 human questions and 819 dedicated reading cases are closed. Physical
coverage accounts for 94,412 nonspace characters in 566 blocks; printed variants,
attributions, linkage cues and graphic artifacts have explicit dispositions.
The source and encoding closures bind the C13 recipe, 2,341 XML files, 1,312
prayer-part ranges, 386 stanza ranges, 53 biblical witnesses and 40 whole works.
Absent English remains absent.

The batch extends shared continuation and projection code rather than adding a
second rendering implementation. Edition-scoped Divine Name contexts are
reviewed across the entire encoded prefix; predicate adjectives and explicit
non-God readings remain unmarked. Signed-variant separators before punctuation
use the existing shared cleanup helper. Source approval and final presentation
acceptance are recorded separately.

Final batch acceptance is recorded in
`sources/marmorstein_yom_kippur_day/batches/minchah_repetition_s542_s601/acceptance.json`.
All 60 scans are accepted. Final documentary PDFs have 208 Hebrew and 483 parallel
pages; both HTML editions pass desktop/mobile and conditional/navigation review.
All 49 changed/new parallel pages and 21 Hebrew pages have independent visual
coverage, with exact-image reuse bound to prior approvals. The final source
amendment records printed `.foe` with `sic`/`corr` and omits a verified printing
blemish from logical Hebrew while preserving physical evidence.

The complete test run passes 6,593 tests and 8,678 subtests, with 11 skips.
Consolidated recipe replay reproduces all 2,341 XML files and both settings files.
Coverage is 601/703; 102 scans remain, next scan602. Exporter dependency PR444
precedes processor PR366 and its source/project companions.


## Accepted Minḥah conclusion and Neʿilah opening, scans 602–659

All 58 scans are accepted. Minḥah ends at 622, and Neʿilah begins at 623;
this boundary ends after the complete Adon poem and translation on 658–659.
The accepted prefix is now 1–659 of 703; 44 scans remain, next 660. This is a
documentary checkpoint and does not claim a complete expanded daytime sequence.

Primary and blind independent full-page readings, individual close readers and
all 11 human adjudications are closed. The final recipe preserves 525 new literal
spans, Hebrew-only material, source pointing and the original regional choices.
The complete canonical Elekha contains 26 stanzas; its documentary sequence keeps
the earlier opening, interposed Eleh Ezkerah and required continuation. Existing
`prayer:vor_neila_miro/2` identifies Hayom. The two literal Hayom/Anna printings
are selected with the optional Az poem. No missing English is supplied.

The shared grouped importer preserves prayer and Scripture scopes, annotations,
page context and language-specific directions during documentary row construction.
Four copied edition-local Bible contexts were moved into the complete provider's
publication context; canonical identities and words are unchanged, and the final
reference database drops no URNs. The new arrangement and alignment contexts are
registered separately from canonical prayers and poems.

The earlier scan 324 caption is corrected to `תפלה אחרת לחזן.`. The printed
scan 511 `Haphtorah` heading is restored after its blessing and before Jonah;
`The Book of Jonah.` remains its existing citation note. Source 658's removable
page-reference clause includes its separating space, so suppressing the unavailable
destination leaves normal punctuation. The source words and complete regional
instruction remain intact.

All 2,745 XML files pass schema, feature, naming, registry and reference checks.
The importer tests pass 300 tests and 307 subtests. Independent encoding/alignment/
order review covers five routes and all final frozen artifacts. Browser checks
also verify actual Shabbat false/true/undecided behavior, Az printing selection
and Frankfurt omission. Final Hebrew and parallel PDFs have 224 and 521 pages.
All 20 Hebrew and 61 parallel changed/new full pages were independently inspected;
204 and 460 earlier pages respectively are pixel-identical to accepted proofs.
Final desktop/mobile HTML visual reviews and source-link/Contents checks pass.
Inherited link borders remain documented against the exact baseline.

Current acceptance and all exact hashes are in
`sources/marmorstein_yom_kippur_day/batches/minchah_close_neilah_s602_s659/acceptance.json`.
Images, PDFs and browser captures remain outside Git; their hashes and review
records are committed. Merge [processor #366](https://github.com/opensiddur/opensiddur-processor/pull/366)
before [projects #122](https://github.com/opensiddur/opensiddur-projects/pull/122);
source evidence is in [sources #62](https://github.com/opensiddur/sourcetexts/pull/62).

## Bounded expanded closing module

The final installment may supply `expanded_closing` in its documentary recipe.
This contributes a standalone Hebrew file to `machzor_expanded-opensiddur-he`;
it does not replace that project's index or claim a complete expanded Yom Kippur.
`expanded_closing.py` delegates recitation rendering to the existing maḥzor
`expanded_order` renderer and uses the shared editorial header/source-pointer
helpers. It returns artifacts to the same staged validating writer as documentary
files. Both atomic full builds and consolidated roundtrip checks own this module
and its generated profile; unrelated expanded files remain unchanged.
The reserved `index` stem cannot be used. An existing profile must identify this
same module and project, and another expanded file must not already publish its
structural URN. Canonical target lookup includes explicitly catalogued Biblical
identities; a Bible-shaped typo is not sufficient.

The specification has exactly these fields:

- `stem`: a lowercase ASCII file stem; the profile has the same stem.
- `urn`: a distinct structural identity below
  `urn:x-opensiddur:text:siddur:machzor_expanded/yom_kippur/conclusion/`.
- `title`: Hebrew and English editorial titles, without supplied prayer translations.
- `order`: existing expanded-renderer `reference` and `section` objects. References
  contain only an edition-independent canonical `target`. Sections may contain
  headings, editorial rubrics, condition rubrics, registered conditions and local
  declarations. They cannot introduce documentary source units or arbitrary
  rendering directives.
- `dependencies`: distinct Hebrew project records with `project`, `source`
  (its index bibliography pointer) and `reason`.

The closing sequence implements the scan 690 direction through full Kaddish,
Veyitten Lekha and Psalm 128 on Motzaei Shabbat, Aleinu once, and Mourner's Kaddish.
The Motzaei Shabbat route is conditional on the existing calendar feature; an
undecided setting retains its explicit conditional label. No additional optional
custom is inferred. Kaddish sections require a minyan. Kaddish core references
preserve the calendar-responsive ordinary wording after the fast, with a local
`aseret-ymei-tshuva=false` declaration and the Maariv service selection. The
printed Ten Days whole-Kaddish formula is not used for this expanded route.

The generated profile is Hebrew only, begins at this module's file, leaves the
particular day unspecified and supplies no missing English. Priority is the
current Yom Kippur source, compatible Birnbaum ordinary Kaddish core providers,
then any further declared Hebrew dependency. Source credits and licences travel
with transcluded providers; dependency bibliographies are also retained in the
editorial module header. The current source's complete Titqabbal petition can be
preferred independently of the ordinary fallback core.

### Documentary instructions with several links

`source_instruction` accepts an ordered `references` list of exact `{text, target}`
records. Each printed phrase must occur exactly once in the remaining source text,
in order and without overlap. One literal instruction note preserves punctuation
between its links. Bare text URNs acquire the documentary language's project
qualifier; explicit edition qualifiers and web source URLs remain explicit.
The list cannot be combined with the single-reference API, page navigation,
paginated-rubric handling, number, abbreviation, language-span or uncertain-letter
interpretations. Text URNs use the shared parser and strict components; an edition
qualifier precedes any supported fragment (`@project#fragment`). HTTP(S) links
require a valid authority. Existing single-reference instructions retain their behavior.

These implementation contracts do not themselves grant acceptance to the final
installment: its source, encoding, recitation order and PDF/HTML artifacts require
their own independent review records.
