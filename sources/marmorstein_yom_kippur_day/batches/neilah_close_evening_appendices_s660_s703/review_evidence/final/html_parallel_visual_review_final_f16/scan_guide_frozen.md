# Instructions for scan digitization and review

Read this guide before transcribing, reviewing, regenerating or exporting a
scanned edition. It collects operational lessons from the complete
Heidenheim–Marmorstein Rosh ha-Shanah volumes for Days One and Two. Apply the
general rules to other editions and the edition-specific decisions only to the
witnesses they describe.

## Required references and durable decisions

- Read [AGENTS.md](../AGENTS.md), the general encoding guidelines in
  [JLPTEI-3.md](../schema/JLPTEI-3.md), the authoritative
  [ODD](../schema/jlptei.odd.xml), and the
  [URN scheme](SIDDUR_URN_SCHEME.md). Schema validation alone does not establish
  adherence to the prose guidelines or fidelity to the scan.
- Consult the book's specification and current source acceptance records before
  continuing. For Heidenheim–Marmorstein, use the [Day One specification](MARMORSTEIN_ROSH_HASHANAH_1.md)
  or [Day Two specification](MARMORSTEIN_ROSH_HASHANAH_2.md) and the corresponding
  source records under `sourcetexts/sources/`. The [Day Two checklist](MARMORSTEIN_ROSH_HASHANAH_2_CHECKLIST.md) supplies
  a batch-gate template. Historical entries explain decisions, but the latest
  acceptance record determines current coverage.
- Persist readings, corrections, alignment decisions, unresolved questions and
  adjudications in versioned source evidence. Keep large image caches outside
  Git. Do not leave decisions solely in chat or temporary QA scripts.
- Keep physical page readings distinct from rendered prayer fragments. A source
  extent can include a variant encoded in apparatus; retain its printed words in
  the page reading and record the disjoint prayer ranges. An empty expansion
  fragment must not erase its printed repeat cue. Preserve page-break hyphens
  and graphic note markers as source typography when they are absent from the
  logical prayer reading.
- Rebind current source, paratext and apparatus offsets after reading changes,
  including alternate locator schemas. Mark original-primary and draft offsets
  as historical. Preserve the original readers' provenance separately from the
  adjudicated page's review status; verify physical exceptions as well as the
  text-bearing spans before freezing the batch.
- Record reusable lessons here, edition rules in the book specification, and
  individual readings in source evidence. Do not generalize a confirmed mark
  from one occurrence to other occurrences of the same word.

## Documentary parallel row targets

- Verify alignment in the actual compiled parallel output. Shared caller milestones
  do not pair external calls whose target URNs differ between languages. A logical
  bilingual row may contain several speaker parts in Hebrew and one English
  translation. Give the complete documentary occurrence a shared row target;
  retain its internal role changes and all genuine missing counterparts.
- When deriving structural row renditions from verified pure-work files, preserve
  exact words, page markers, quotation provenance, notes, conditions and credits.
  Keep canonical work/stanza providers in the unchanged pure files; local row
  targets identify only documentary occurrences. Record ordered source-part
  membership, reject omissions/duplicates/reordering, remap local note IDs, and
  send reprise links to anchors actually displayed by the row rendition, including
  links already embedded in literal source repeat cues. Verify that these become
  internal PDF/HTML destinations; an unresolved `urn:` URI is not a usable in-book link.
  The expanded compilation continues to use canonical edition-independent selectors.
- Check a second build after apparatus transclusions have been written. A
  literal witness can transclude an alternate reading inside `tei:standOff`;
  that does not make it a service spine. Keep identity and ownership checks,
  and continue rejecting unintended transclusions in the recitation body.
- A source-span inventory that classifies a signed variant as paratext is not
  evidence that its words were encoded. Check every source variant against its
  actual apparatus note or transclusion, including parentheses split across
  physical lines. Remove both delimiters from the recitation when moving the
  reading into apparatus, and preserve punctuation outside them.
- Keep documentary row identities separate from pure-source paragraph numbers.
  A joined translation sentence can contain a call and response with distinct
  shared alignment boundaries. Split at independently verified clause extents,
  retaining punctuation and case, and repack only the documentary copy. Preserve
  quotations, conditional words, note anchors and page markers with their exact
  source parts; reject outer setting scopes that cannot safely be split.
- Before selecting or regrouping documentary rows, account for headings and
  annotations outside the prayer-word containers. Keep a place-specific heading
  at its actual service boundary, and retain biblical source captions as notes.
  Resolve both endpoints of a note against the original source extent before
  omitting rows; two surviving endpoints alone do not prove its interior survives.
  Preserve unrelated analysis and source attributes, or reject an unsafe regrouping.
- Determine prose or verse independently for each printed language. A prose
  translation of Hebrew poetry uses source paragraphs, even when its documentary
  rendition uses verse rows for bilingual alignment. Preserve continuous source
  paragraphs and poetic clauses across page breaks, with page markers and
  reference milestones inside them. Record the source grouping separately from
  documentary rows and verify exact words, canonical ranges and compiled-output
  equivalence after regrouping.
- A literal printed speaker caption need not define a globally substitutable
  instruction wording. Keep its exact abbreviation/expansion as a local
  description note. Omit a shared role `@corresp` from the
  caption when different printed forms (such as קו״ח and חו״ק) must remain distinct.
  The normative speaker convention is the description note in `JLPTEI-3.md`
  and its role correspondence in `SIDDUR_URN_SCHEME.md`. Do not invent a speaker
  use of `@ana` on prayer words or give those words an instruction-role `@corresp`.
  Check compiler warnings and the final captions, not only source XML.

## Inventory and documentary fidelity

- Account for every physical scan page, including covers, blanks, front matter
  and appendices. Distinguish inventoried, encoded, independently reviewed and
  accepted coverage. Do not count a partial excerpt as an accepted full page.
- Use the one-based PDF scan number when communicating with the reader. For
  Internet Archive, scan page `sN` corresponds to zero-based leaf `n(N-1)`.
  Keep printed page labels separately: they can repeat or restart.
- Put the unique Archive leaf URL in every source `tei:pb/@facs`; put the printed
  label in `@n` when present. Do not infer labels from arithmetic or mistake a
  numbered citation for a page label. Keep metadata corrections reproducible.
  For a genuinely unnumbered facing leaf, preserve its facsimile and pairing
  without manufacturing a printed label. When the words appear to jump, check
  the original PDF before recording a lacuna or blaming a derived image.
  Regenerate the page inventory from source metadata and versioned corrections.
  On a batch update, compare all out-of-scope rows, including printed labels,
  pairings and facsimile URLs. If regeneration drops previously verified metadata,
  preserve it in the corrections input rather than patching the generated map.
- Determine language and facing alignment from each physical opening, including
  mixed-language leaves and runs that reverse the usual facing order. A rubric in
  another language within one witness is not a parallel translation. Mark that
  rubric and any embedded change of script explicitly, such as a Hebrew term
  inside an English instruction, and check the rendered reading direction.
- Distinguish running heads, marginal signatures and instructions from body
  headings. A running head can identify a section without being a printed body
  heading. Credit any heading supplied for expanded navigation as editorial.
  A publisher's web page may reproduce matter from a different volume. Use it
  for bibliography or comparison, not as a witness to what this scan contains.
- Images settle readings. OCR, familiar prayer wording and other editions are
  discovery aids, not substitutes for reading the page. Preserve pointing,
  abbreviations, punctuation, defective spelling, language and source order.
- Preflight generated snippets before sending them for review. Fully decode
  image files before parallel cropping, or use independent decoded images;
  shared lazy decoders can corrupt crops. Inspect representative crops and
  their upper/lower margins, and exclude failed image preparations from approval.
  Approximate line coordinates do not establish page coverage. Check the first
  and last actual source lines; before accepting any claim that text is absent,
  inspect the complete page. Preserve rejected crop-based reviews as history.
- A large upscaled image can still be downscaled by the reviewer's image viewer.
  For disputed marks, supply a tight word or phrase crop with every upper/lower
  point and enough neighboring text, rather than enlarging a whole page or wide
  band. Verify the target itself is present. An empty mark inventory accompanied
  by a resolution limitation is incomplete review, not evidence that marks are
  absent; preserve it as such and repeat with suitable crops.
- Preserve immutable independent readings even after adjudication. Encode clear
  source mistakes with `tei:choice/tei:sic` and `tei:corr`, retaining the printed
  reading and an evidenced correction. Do not silently modernize archaic forms.
  A legitimate lexical or orthographic alternative is ordinary source text, not
  a mistake: difference from familiar prayer wording alone does not justify
  `sic/corr`. For example, retain this edition’s לַעֲשׂוֹק without correction;
  the user confirmed its sin spelling as a legitimate alternative.
- Encode both logical characters where one printed dot serves as shin dot and
  holam, following `BIRNBAUM_FROM_SCAN.md`'s combined-dot rule. User723 confirms
  that case in שָׁלֹשׁ; it does not authorize adding absent vowels to other words
  or to the Divine Name. Preserve a source Tetragrammaton without holam unless
  a separate, explicit authorization or source reconstruction applies.
- Distinguish an absent printed mark from an editorial normalization required by
  project conventions. Record the latter explicitly; do not describe it as a
  mark seen in the image. Preserve Divine Name semantics through transclusion.
- When an authorized comparison reconstructs illegible pointing, record the
  reconstruction, exact reference passage and witness. Keep the edition's
  independently verified neighboring readings; damage alone is not a sic/corr
  error, and a reconstructed mark must not be described as clearly printed.
- Credit source authorship, translation, scan preparation and digitization
  separately, with their respective bibliography and licences.

## References, alignment and source modules

- Search the canonical registry, aliases and existing projects before assigning
  identities. Differences of edition, pointing or placement alone do not create
  new prayer identities. Reuse the canonical URN in `@corresp`; distinguish the
  publication through edition-qualified URNs.
- Do not mint a duplicate text identity merely to improve a legacy canonical
  URN's namespace. Record the existing registry status and providers. If a
  coordinated rename is warranted, replace that identity and its providers
  together; preserve the rationale for any user-directed legacy exception.
- Shared identity does not authorize replacing this edition's wording with
  another edition's text. Record compatible external witnesses when a referenced
  text is not printed in the book.
- Encode repeated prayer parts, stanzas and biblical chapters/verses with
  correspondence milestones, independently of paragraphs, line breaks and page
  breaks. End a scope before unrelated text using a same-unit milestone without
  `corresp`. Preserve quotation semantics and exact transclusion endpoints.
- When a unit is exactly one printed paragraph or stanza, put its milestones
  outside the `tei:p`/`tei:lg` (a leading page break before the start milestone),
  so that a transclusion of the unit keeps the paragraph or stanza instead of
  running its words into the text around it. Units that start or end partway
  through a block keep their milestones inside it, and biblical verses and
  chapters are never moved for this. See `schema/JLPTEI-3.md`,
  "A unit that is a whole paragraph or stanza"; `scan/authoring.normalized_xml`
  applies it to generated documents.
- An excerpt is not a whole-chapter witness. Match its actual verses or
  subverses. Bounded quotations inside a stanza must not consume adjacent words
  or unnecessarily split a coherent bilingual stanza into many display rows.
- Determine translation alignment from layout, Hebrew cues and verified textual
  extent. Omit Hebrew linkage words from English prayer text; use milestones
  for linkage and retain the cues in reading evidence. Split modules at genuine
  omissions so neighboring translations cannot drift into untranslated text.
- Give responsive stanzas and each repeated response stable identities derived
  from their textual occurrence, not positions in language-specific arrays.
  A missing translated reader line must not shift later response identities or
  discard an extant translated response. Verify the compiler extracts the reader
  and response ranges separately, including their first words and page provenance.
  Bound spoken text where adjacent milestones would otherwise leave only a text
  tail for the range processor to extract.
- A complete responsive poem can stay in one source file while its service spine
  supplies shared stanza boundaries for paired rows. Check every row in both
  languages, including longer translations and Hebrew-only cues. Do not mix
  aligned and unaligned ranges in one row group or silently drop every part of
  an aligned row in one language.
- For responsive bilingual poetry, a stanza-level row can be too coarse when a
  translation wraps. Give each coherent call, response or refrain its own shared
  service alignment boundary, while retaining the complete source poem in one
  file and its stanza identities. Do not split a complete quoted response at a
  physical source line break. Check the actual PDF, including long English
  lines and page transitions; matching words in the compiled XML does not prove
  that their visible counterparts stay together. Reject alignment boundaries
  with missing language counterparts or colliding occurrence identities.
- A printed condition label governs its complete passage, including consecutive
  continuation files. Keep its scope open through those files when the condition
  is identical; do not print the closing rule after the first fragment alone.
  Keep scope markers outside sibling structural divisions.
- Align bilingual range boundaries by textual extent, not each language's page
  wrap. Preserve the original scan marker on any fragment moved into the coherent
  continuation. A below-rule alternative does not justify aligning half a clause
  against an unrelated translation; record how its documentary position is kept.
- Leave missing English absent. Do not supply another translator, placeholder
  prayer text or empty counterpart merely to make parallel output symmetrical.
  When a later batch adds a translation of the same canonical text, recheck earlier
  untranslated occurrences: global URN reuse must not fill their documented gaps.
- Put biblical citations in anchored citation notes, without enclosing
  parentheses in the generated links. Preserve their documentary forms in
  reading evidence. Citation notes are not recited prayer words.
- Identify instructions using wording, position and typography, including Rashi
  script. Do not add `rend` to instructions to imitate the scan: instruction
  styles follow the reader's selections.
- Keep place-specific role directions, variants and settings in the service or
  structural occurrence, rather than embedding them in reusable prayer words.
  Review both an abbreviation and its expansion, including combined speakers.
  If a witness-specific label cannot move outside a reusable stanza without
  harming order or alignment, gate just the label with the locally declared
  `opensiddur:paratext/performance-rubrics` feature. It defaults to false. Check
  both the source performance and standalone reuse without the label.
- Use edition-qualified URNs for documentary transclusions. Project/file pointers
  used in bibliography are not transclusion targets. Check actual resolved ranges,
  including the path-depth fallback for units outside the containment table;
  do not infer a prayer-part's endpoint solely from its next same-unit marker.
- Use `half-verse` and `verse-part` for registered subverses, with their own
  terminators. Repeated or adapted quotations may retain bounded `seg/@source`
  attribution without advertising another canonical verse witness. A prayer-part
  identity must retain its established introduction as well as the quoted words.
  A verse correspondence does not require a printed verse numeral: omit
  `tei:milestone/@n` where it would display a number that the source does not
  print. Treat a printed Psalm identifier as a citation, not a verse number.
- Preserve abbreviated reprise cues that fall between planned stanza spans; a
  word-span ledger must account for these directions and whole alternate prefaces,
  not just the spoken rows. Match repeated quotations by source coordinates, while
  giving corresponding Hebrew and English occurrences shared semantic identities.
- Put reusable alternate words with chapter/verse milestones in a source text
  module and transclude that module from apparatus. Milestone scopes in a
  `standOff` note do not have the same text-container boundaries as body text.
- If two printed occurrences differ in punctuation or page provenance, preserve
  both readings and select them with local declarations at their service places.
  Verify that the declarations close and do not change later repetitions.
- Derive or verify bibliographic end pages through nested quotations and optional
  spans. A span beginning with a page marker needs the following page's `facs`,
  even when selected without its preceding source paragraph.
- Check navigation against anchors in the compiled book, not just source URN
  resolution. If the service transcludes only a part, link a repeat cue to that
  displayed edition occurrence; the canonical whole may have no output anchor.
- Review a role label together with the response it introduces. Nested source
  poetry inside an arranged line must not force a break between them in HTML.
  Check prose-preface callers too: a single transcluded source paragraph can
  otherwise become a block below its label. Geometry checks must include both
  caller shapes; a passing inventory of poetry rows does not cover prose rows.
  Preserve standalone and multiple-paragraph boundaries when fixing this case.
  After removing inline apparatus from spoken words, remove its separator gap
  before punctuation without normalizing unrelated source spacing.
- Distinguish confirming a visible mark from deciding its editorial treatment.
  Before export, classify anomalous punctuation as intentional text, an obvious
  source error requiring `sic`/`corr`, or a printing blemish omitted from logical
  text. Preserve its physical evidence and the reason; a literal reading alone
  does not settle that classification.
- Put a condition's printed label inside its `j:conditional` note, so a decided
  condition suppresses the label. Combine bilingual labels in that one note.
  Keep speaker/how descriptions distinct from directives. In a shared expanded
  sequence, deduplicate identical same-language facing-page rubrics; preserve
  differing source roles. Omit scopes that have no counterpart content.
- When parallel text resumes after an untranslated stretch, bind its headings
  and opening rubrics to a paired structural transclusion. Loose material on
  the other witness can otherwise print before the Hebrew-only stretch in the
  PDF, even when HTML looks correct. Correspond multiple separately alignable
  blessing or preface paragraphs at their actual boundaries, and check the
  first row after Hebrew-only rubrics in both outputs.
- For a fully evidenced main sequence and a named local alternative, a reader
  setting can select the main order in the generic PDF while leaving the
  alternate selectable in HTML. Verify the default route and the override.
- If an undated combined book needs different witnesses for the same canonical
  prayer in different services, one global priority list cannot select both.
  Use separately selectable entry points with their own witness priorities.
  Check each shipped profile, especially older translation gaps, and retain the
  bibliography of any deliberately borrowed material.

## Page directions and expanded recitation

- Preserve original page-direction wording and printed numbers in transcription
  evidence. Follow Birnbaum's encoding conventions: navigational numbers become
  empty `tei:ref type="page"` elements targeting edition-qualified URNs.
- Wrap independently removable navigation clauses in
  `tei:seg type="optional-page-reference"`. Retain ritual actions, speaker
  directions and bibliographic citations even when a rubric also turns a page.
- Resolve each destination by meaning and images, including language and printed
  mistakes. Never assume a fixed Hebrew/English page-number offset. Required
  unresolved references fail validation; missing optional destinations suppress
  their navigation clauses.
- Keep documentary arrangement separate from the expanded structural spine.
  Give an expanded compilation its own canonical structural root so parallel
  selection cannot substitute the source book's whole arrangement.
- Use one shared bilingual sequence, bilingual headings and editorial rubrics.
  Prayer words transclude canonical, edition-independent URNs with explicit
  source priorities. Preserve transcluded credits and licences.
- Expand skips, resumptions, abbreviations and repetitions at their recitation
  positions. Repeated occurrences have unique structural identities but reuse
  the prayer's canonical identity. Confirm a direction's extent; familiar
  continuations or the abbreviation וכו׳ do not prove additional verses belong.
  An insertion printed after a complete prayer may belong inside it. Keep the
  printed sequence and cues in the documentary witness. In the expanded
  sequence, transclude the bounded opening, the insertion and the continuation
  exactly once, keeping role cues with the passages they govern. Verify all
  range endpoints resolve in the intended witness, not in another edition.
- Use the smallest coherent source ranges that exclude obsolete navigation.
  Preserve documentary text while exposing boundaries needed by the expansion.
- Encode complete alternative piyyutim continuously, one file per work, even
  when the print alternates their fragments across page bottoms. Select the
  complete alternatives conditionally instead of interleaving their fragments.
- Reuse calendar, rite, service, quorum and recitation settings. Close local
  declarations. Test true, false and undecided states: a resolved Shabbat
  insertion is included without selection brackets on Shabbat and excluded
  when definitely not Shabbat; an undecided choice retains its semantics.
- Do not declare a false calendar date or kind of day merely to select wording.
  Check preparation before sunset, twilight and the incoming festival separately.
  Headings and common rubrics must share the union of their content's gates.
  Gate the whole headed section when a false setting would otherwise leave an
  empty heading or Contents entry. Distinguish an explicit local omission or
  opt-in from the parent rite, and apply it only to the occurrence it governs.
- Check the entire selected service, including Torah service and Musaf. Avoid
  duplicate passages when a rite condition moves a block to another position.
- Treat parentheses by their evidenced function: variants, optional additions
  and calendar conditions differ. Do not make every parenthesis an alternative.

## Independent review and questions

- Have a second reader read the images independently before seeing the first
  transcription, OCR or suggested replacement from another edition. Record the
  actual model, effort, image scope and raw response. If a required reviewer is
  unavailable, use a previously authorized independent fallback or ask the user
  to select one. Preserve the failed or incomplete raw response and record the
  actual fallback model, effort, reason and exact leaves reassigned. A response
  missing requested marks is not a completed pointing review.
  If only the output format is malformed, preserve the raw response and document
  how the surviving readings were recovered. Re-read any missing or ambiguous
  part rather than quietly accepting or filling it from the primary text.
- After blind reading, review encoding-guideline adherence, canonical identities,
  alignment and expanded order independently as well. Provide the applicable
  guidelines and record their versions. A confident second reading does not
  settle a disagreement without image evidence.
- Compare consonants, vowels, cantillation, dageshes, mappiq, metegs, punctuation,
  omissions, repetitions and reading order. Separate textual, pointing and
  whitespace differences; distinguish printing blemishes from actual marks.
- For every pointing question, put the numbered question immediately before an
  enlarged source-image snippet. Include the entire word, all lower/upper marks
  and enough adjacent context. Do not ask from a crop that cuts off the vowels.
- If an image fails to display, redisplay it using a working inline method,
  individually and at a readable size. Do not repeatedly send the same broken
  image reference. On request, redisplay all still-open numbered snippets.
- Persist answers against their question IDs and exact occurrences immediately.
  Consult that record before asking again. A corrected answer supersedes its
  earlier value without erasing the history.
- When applying a reading, bind the occurrence to its verse or surrounding words
  as well as its word index. A search for a bare word can skip an earlier
  maqaf-linked occurrence and silently select a later one. Verify the indexed
  context against the source crop before recording the application.
- Give read-only reviewers the exact paths of adjudication records and complete,
  tightly enlarged source crops. Do not rely on directory discovery or assume a
  full-page image will display large enough to distinguish fine marks.
- For defective Jerusalem with two vowels under lamed, encode the source patah
  or qamatz, then meteg U+05BD, CGJ U+034F, hiriq U+05B4. If a printed yod carries
  the hiriq, encode lamed + its vowel/meteg, then yod + hiriq, without that CGJ.
  Read patah versus qamatz from each occurrence.
  Keep physical readings distinct from logical normalization: if the source has
  no visible meteg but the required encoding convention supplies one, record that
  addition as normalization rather than claiming the readers saw a printed mark.
- Choose cantillation codepoints by the printed sign and placement, not only
  Unicode character names. Postpositive zarqa uses U+05AE (named ZINOR);
  U+0598 (named ZARQA) is used for above-letter tsinnorit. See
  [Unicode's character-name anomaly note](https://www.unicode.org/notes/tn27/tn27-1.html#appA).
- Bind approvals to the exact reading, realization, structure, settings and
  artifact hashes they cover. Changed text invalidates its previous approval.
  A mechanically proven unchanged payload may retain its approval only with an
  explicit, reviewed record of what changed and what remained equivalent.
  These bindings belong in the review records in sourcetexts, which are the
  evidence of what was reviewed. The importer does not enforce them: it builds
  from the transcriptions alone, and never checks a review record, an approval
  status, or a hash of its inputs, its recipes, the settings or the projects.
  Checks like that stop the importer as soon as a later correction, rename or
  convention change touches a file, long after transcription has finished.
- Work in substantial batches when requested, but finish each batch's reading,
  encoding, order and presentation review before calling it accepted. Preserve
  unresolved uncertainty explicitly; do not turn low confidence into certainty
  to satisfy an acceptance counter.

## Export checks and acceptance

- Number notes in emitted reading order, including repeated transclusions and
  bilingual columns, rather than file creation order or source storage order.
- Preserve word boundaries across line breaks, except `break="no"`; do not add
  spaces inside a word or after a source maqaf. Verify quotation and verse
  boundaries without destroying coherent stanza alignment.
- A milestone range can extract words without their source paragraph wrapper.
  When a service recites that range as a complete paragraph, supply the paragraph
  at the caller; verify that consecutive works remain separate in both monolingual
  and parallel exports. Do not add nested source paragraphs to solve a caller issue.
- Check the paragraph direction of foreign-language conditional rubrics, not only
  their inline language spans. A block instruction needs its own paragraph direction.
  Inside running text, keep phrasing markup so the source paragraph and conditional
  scopes remain intact. Give an opposite-direction instruction its own wrapping
  display block when needed to preserve source order, and reset inherited poetry
  hanging indents. Check adjacent instructions at phone and desktop widths;
  `dir` on separate inline spans alone can still interleave their words.
- Check apparent punctuation-spacing defects against the source before normalizing
  them. A gap printed before a period may be documentary typography rather than an
  exporter-inserted space; record the image evidence and preserve the reading.
- Carry page-marker-only fragments into the next non-empty fragment in the
  same column while preserving order, facsimile identity and conditional scope.
  Do not discard leading markers or manufacture empty parallel rows. A marker
  inside a visible instruction must survive as part of that instruction.
- Emit scan backlinks when the source page changes, not at every paragraph or
  module boundary. Track the unique facsimile URL per edition/column, not the
  printed label. Returning to an earlier page must produce a link again; hidden
  conditional content must not suppress the next visible link.
  Full-width passages without a translation continue the primary source stream;
  changing between columns and full width is not a source-page change. Test a
  Hebrew-only gap between bilingual passages, including an optional page change
  followed by a required return to the previous page.
- When a physical page begins inside an optional clause, keep its marker at
  that exact word boundary. Repeat the same page event after the condition where
  necessary so unconditional following words retain their source when the clause
  is omitted. Do not move the original marker beyond the optional words. A
  resumption names the final page inside that scope, once; check true, false and
  undecided output. Redundant visible backlinks remain the exporter's concern.
- Use `typography.markers.scan_links.placement: margin` for marginal backlinks
  when desired. Check both PDF outer margins and HTML gutters, including RTL,
  LTR, narrow displays, link targets and annotation bounds. Preserve source
  markers even when a renderer suppresses a redundant link.
  Link counts alone cannot show that links are usable: distinct source pages
  can occupy identical clickable rectangles on one generated line. Check
  nonoverlap, full click-target size and page bounds in both output formats.
- In buffered PDF text, resolve page parity at shipout rather than while building
  paragraphs. Test multiple output pages, both margins, and whether each link
  rectangle contains its visible symbol and clears the text. Distinguish the
  normal PDF link padding from an actual glyph collision.
- Follow a generated PDF page reference to its named destination and verify it
  lands at the passage. A correct displayed number is not sufficient: a label
  can inherit an earlier heading's hyperlink even while printing the right
  page. Test both an intervening page break and a repeated displayed folio.
  In right-to-left rubrics verify the number is visibly in digit order, not just
  that clicking it goes to the correct page. Use a nonpalindromic two-digit number.
- A whole-text facsimile attribute does not necessarily supply a page marker to
  an independently transcluded subrange. Verify provenance within each borrowed
  range, preserve source anchors and text tails, and retain the donor's words,
  canonical scopes, credits and licence when exposing additional boundaries.
- Shared bilingual rubrics must follow the actual column geometry. Match writing
  direction, including Hebrew-script German, rather than exact language tags;
  preserve each language and role. Check paragraph direction, both column orders,
  indentation and left/center/right placement. Rubrics already inside a column
  must not become page-wide boxes.
- A structural heading must contain the text it titles, including transclusions.
  An empty heading-only division followed by a sibling prayer misleads contents
  and electronic navigation even if the printed page looks plausible.
- Check a canonical range's opening provenance as well as internal page breaks:
  its source page marker may live on a documentary heading outside the selected
  range. Do not reset backlink state at every file to conceal that problem.
  An ancestor's facs alone can be lost during extraction. Preserve the opening
  source on each reusable verse span, and probe an interior verse after a page
  break separately in each language.
- Keep related subsections under a structural parent for bookmarks, contents
  and electronic navigation. Editorial wrappers need proper credit; preserve
  source headings and canonical text identities inside them.
- Run schema, naming, feature, registry and reference-database checks, and
  synthetic regressions for reusable changes. Cover repeated page labels,
  missing/partial counterparts, conditional destinations, repeated transclusions
  and mixed ritual/navigation clauses. Test shared algorithms with invented data.
- Run the final registry check against the actual refreshed reference database
  and project tree. A registry-only `--no-refdb --no-projects` pass does not check
  emitted identities or contributor credits. Register documentary occurrence
  and alignment URNs as contexts, including their parents, without inventing
  canonical prayer identities. Reconcile merged upstream registry records
  when companion CI validates against a newer project tree, including newly
  registered text identities as well as contributors.
- Compare every new recitation range with its expected source words through the
  actual resolver and compiler, including inner performance parts and outer
  stanzas containing Bible quotations. Count the tails of returned sibling nodes
  as text. Nonempty output and a valid reference database do not prove complete
  extraction; recognized liturgical units must survive nested biblical milestones.
- After creating or renaming projects, refresh the reference database before
  exporting. Assert actual counterpart discovery and parallel output mode; a
  warning about fallback to per-transclusion parallels can hide missing English
  while a front-matter-only preview still looks correct.
- Run `opensiddur.exporter.books --check` for new book profiles. Each profile
  must declare `requires_processor`; passing feature validation alone does not
  verify the book-profile contract.
- Inspect documentary Hebrew, documentary parallel and expanded PDF/HTML.
  Verify actual links, direction, columns, notes, bookmarks and conditional
  alternatives. Record visual sampling separately from mechanical all-page QA.
  Check the resolved witness and its actual source links and bibliography
  separately. A bibliography entry inherited from the shared expanded project
  index does not prove that the selected route borrowed that witness. Record
  incidental entries without dropping any source the route actually uses.
  Open the electronic Contents panel and follow a nested entry. A heading in
  the DOM or a correct PDF outline does not establish that the menu exposes it
  or that its link lands correctly. Repeat with the relevant reader settings.
- Freeze complete reports and artifact hashes before final independent export
  review. A still-running test log or screenshots from an earlier artifact do
  not certify the current output. Re-render after relevant changes.
- Record processor/project commits and input/settings hashes before running
  acceptance checks, then verify unchanged inputs afterward. Keep reviewed
  inputs frozen during independent review. For a metadata-only or structural
  follow-up, preserve explicit before/after equivalence evidence and review its
  scope. Compare unaffected compiled text and routes separately from layout.
  Identical recited words do not certify changed PDF or HTML bytes.
  Name the exact review scope when full and standalone profiles finish at
  different times. Approve and bind each artifact separately, then check that
  the combined receipts cover every required profile before accepting the batch.
- After interrupted LaTeX builds, restore or rebuild a consistent auxiliary
  cache and rerun until references settle. PDF existence alone proves nothing.
- Report accepted coverage from current evidence, including blanks. Distinguish
  accepted explicit critical uncertainty from an unresolved reading dispute,
  and document any nonblocking rendering limitation honestly.

## Heidenheim–Marmorstein decisions to retain

These decisions describe this edition, not every Ashkenaz maḥzor. The book
specification and source records retain their detailed evidence and exceptions.

- Keep the first-day projects' shared title `prayerbook_for_the_new_year`, with edition
  fields `heidenheim-1965-he` and `marmorstein-1965-en`. Use the actual book title
  in presentation, never a historical “pilot installment” label. Volume two uses
  `prayerbook_for_the_new_year_second_day` for both languages, by user decision.
  Separate physical-volume projects keep scan provenance and missing translations
  distinct while reusing canonical prayer identities.
- The expanded project is `machzor_expanded-opensiddur-he`; its structural root
  is `urn:x-opensiddur:text:siddur:machzor_expanded`.
- Numeric-only biblical citations such as Ashrei's קמה refer to Psalms.
- Kedushah's קו״ח / קו׳ means קהל וחזן. Other occurrences include חו״ק
  (חזן וקהל), ח׳ (חזן) and ק׳ (קהל); read the actual printed abbreviation.
- Birnbaum supplies encoding examples, not authority to replace this edition's
  rite. Retain full Qabbalat Shabbat and Lekhah Dodi on festival Shabbat, gated
  at the higher transclusion level. The leading לכה cue repeats the opening
  refrain: this source's ten cues yield eleven full refrain recitations.
- Move Torah blessings through Eilu Dvarim conditionally on German rite. In that
  rite Elohai Neshamah follows Asher Yatzar directly; in other rites the Torah
  blessings block intervenes. Do not impose one sequence on every rite.
- Keep preparatory Minchah's actual seasonal context local. Do not import an
  unprinted Ten Days variant merely because the volume is for Rosh ha-Shanah.
- Preserve Frankfurt, Metz and Fürth distinctions. Transcribe Hebrew-script
  German with its printed vowels and rafe; translate as a sanity check without
  replacing uncertain letters with expected German. Keep low-certainty sigla
  explicitly critical rather than repeatedly guessing them.
- The post-shofar “אשרי העם וכו׳” directs only the printed Psalm 89:16. The
  cantor's “הוא אלהינו וכו׳” continues through the paragraph's end, including
  וידעת היום. These are separate adjudicated extents, not a general וכו׳ rule.
- Unsigned parenthesized appendix additions are independently optional in source
  order. The confirmed missing opening parenthesis on כנשר ירחף does not make
  that line ordinary mandatory text.
- Avinu Malkenu belongs under Shacharit, with its non-Shabbat condition. Group
  all seven Shir ha-Yichud day sections under one file/bookmark parent; keep
  Shir ha-Kavod a sibling rather than another day of that hymn.
- Day Two uses its own expanded evening and supplement entry points. Keep its
  Minḥah and Shabbat Teshuvah supplement in their proper contexts, and test both
  Shabbat Teshuvah Torah routes with the correct date and quorum. For second-day
  shofar, the printed Shehecheyanu rule depends on whether the first day was
  Shabbat. In the Musaf repetition, preserve the complementary Sunday
  Ansikhah Malki and non-Sunday Ahallelah Elohai tracks.
- Both days' appendices are printed by the documentary books, with their
  conditions in place: each Daily Psalm sits in a Hebrew-weekday conditional
  whose rubric is the printed Yiddish day heading, and its printed
  "היום … שבו הלויים היו אומרים במקדש" line is text (the canonical
  `chol/shacharit/psalms/<day>/intro` or `shabbat/musaf/shir_shel_yom/introduction`),
  not a note. The priestly order is gated by quorum and the birkat-kohanim
  practice from its laws (אין נשיאת כפים…) on; the supplication said at
  ומפני חטאינו before them, and the Kaddish, by quorum only. Do not append those supplements
  automatically to previously accepted services. In the final Kaddish, the study insertion comes after the opening
  and before Yehe Shelama and Oseh Shalom. Its English instruction belongs to
  the Hebrew documentary witness, not to a facing English translation.
- For this edition, normalize the printed two-dot verse ending to ASCII `:` in
  generated text. Keep raw reader characters in the source evidence and record
  the normalization separately from textual corrections.

## Engineering and closeout

- Reuse the shared scan utilities and Archive client. Keep reusable algorithms
  tested separately from edition recipes and data. Read/write text as UTF-8.
- Keep batch-specific material in source data and configuration. Extend the
  existing shared authoring, rendering, continuation and validation code when
  another batch needs a capability; do not copy these into competing batch
  implementations. Check earlier batch output equivalence when extracting a
  shared helper, as well as the new batch's behavior.
- Keep exporter fixes in separate focused PRs. For dependent registry/schema
  and project changes, follow the paired-branch merge order in AGENTS.md and
  rerun project validation after the processor dependency reaches main.
  For new common settings, add a fenced XML example in JLPTEI-3 and run the
  feature-registry documentation tests. Mentioning the feature in prose alone
  does not satisfy the registry check.
- Keep release submodule pins out of unrelated changes. Before archiving a
  managed worktree, preserve untracked QA scripts, needed ignored outputs and
  any unique submodule commits; distinguish changed pointers from changed files.
- Verify merge state, update the continuing checkout, and refresh the accepted
  artifact manifest before closeout. Use the managed archive operation and
  report remaining limitations without reopening settled source readings.

### Citation marker attachment

Inspect the position of every note marker beside its intended text anchor,
including full-width RTL paragraphs. Correct numbering and note order alone
do not prove attachment. When the default interlinear placement drifts, test
the existing `typography.notes.anchor: superscript` setting and independently
review the rebuilt configured outputs before accepting them. Record the chosen
book setting and preserve the rejected-output evidence. A variant of a final
word needs an anchor beside that word, rather than the containing paragraph's
start. When using a literal anchor, match a complete printed word and reject
absent or ambiguous occurrences; unprinted expansions and corrections are not
additional printed occurrences. Check trailing spaces at conditional brackets
in both PDF and HTML, including source page markers between the closer and the
following word. A separating space can belong after the conditional closer but
before the next canonical boundary: keeping it at the start of a separately
transcluded part can indent a new PDF row after its margin source marker. Check
both continuous prayer text and the independently selected parts.

### Dedicated readers before human pointing questions

For each unresolved pointing question, give its own dedicated agent reader the
preflighted enlarged source snippet and a neutral question. Do not supply the
proposed answer or other readers' conclusions. Record the reader identity,
image hash, answer, confidence and visible evidence for that occurrence.
Resolve confident image-supported answers without asking the user; return only
cases the dedicated reader cannot confidently settle, with the question before
its enlarged image. Offer an open reading when candidate choices may be wrong.
This question-level adjudication does not replace full-page independent reading,
guideline/alignment/order review or the remaining acceptance gates.

### Divine Name word boundaries

Check the semantic markup as well as concatenated text. A substring search for
two yods can wrongly mark an ordinary word such as בחיים without changing its
visible letters. Identify actual Divine Name tokens, inspect surrounding words
and legitimate attached prefixes, and review every generated `j:divineName`.
Exact-text comparison alone cannot catch this error.

Use the current “Special inline tags” instructions in `schema/JLPTEI-3.md` and
`opensiddur/importer/util/divine_names.py` for every batch, including regenerated
older material. Mark all names of the God of Israel in each language; keep
attached prefixes outside, suffixes inside, and use `type="circumlocution"` for
substitute spellings. For translated liturgy, decide ambiguous names from that
edition’s own translation. Keep edition-specific exceptions scoped to its project;
do not apply Scripture verse decisions globally to quoted liturgy. Reserve
`type="interpretation"` for the Scripture ambiguity described in the current
guidelines; do not use it to override an edition’s clear translation.
Leave pronouns, other gods, human judges, document titles,
and numerical abbreviations unmarked. Encode decided letter-numbers as
`tei:num/@value`; do not rely on the marker’s fallback vocabulary.

Review contextual epithets independently. Acrostic graphemes must not divide a
name into unmarked fragments: identify the whole name with the shared marker
before inserting the acrostic markup. Verify both the name and the acrostic
survive regeneration and transclusion. Run the shared name checker, then review
semantic exceptions; zero automatic findings alone is not semantic acceptance.
Audit nominal epithets in **both** languages, not only the literal names already
known to the checker. Compare Creator/Maker, Rock, Redeemer, Father, King and
functional titles against their Hebrew counterparts. Distinguish God from a
human office, Messiah, another god, ordinary metaphor, attribute or finite verb;
pointing can distinguish a noun from a verb with identical consonants. Keep a
reviewed positive inventory and explicit exclusions. Add ambiguous cases to the
shared bounded-context catalog only after independent semantic review; retain
word boundaries and exact source vowels. Never infer every occurrence of a bare
“King”, “Father” or “Redeemer” from its spelling. Recheck copied fragments and
transclusions as well as the complete source modules. Preserve existing inline
attributes when wrapping names; reject a crossing or conflicting annotation
rather than silently discarding markup.
Keep positive readings that depend on an edition's translation in the shared
catalog's `EDITION_CONTEXT_NAMES`, scoped to that project. Verify marking and
audit with inherited publication metadata, explicit fragment ownership and
nested processing-project changes; an edition exclusion still takes precedence.

Explicit edition and verse exclusions also take precedence over contextual
positive rules, in both marking and audit. Verify inline splits, neighboring
verse/project scopes, existing manual attributes and idempotence. When a shared
rule changes, regenerate earlier occurrences and compare the edition's own
translations rather than accepting an inherited name wrapper as evidence.

After adding name wrappers, compare the complete exported source-link URL sequence,
not only the number of links near the changed word. Moving several page markers
before an inline first word must preserve which source edition wins, including
on the following line. Compound epithets must wrap at ordinary word boundaries;
check each visible name against its own mobile column, not only the viewport.

After milestone hoisting, compare introductory rubrics in verse and prose
witnesses. A free-standing heading before a whole-stanza paragraph stays in the
paired preamble; an explicit conditional introduction stays with its stanza.
Correct the compiler's row association while retaining source correspondences.

When upstream normalization changes accepted files, retain the earlier receipts
and add a hash-bound convention amendment proving source words, points, page
provenance, identities and conditions are preserved.

### Small Rashi-script glyphs

Inspect the complete letterform and surrounding type before treating a detached
lower stroke as a vowel. A Rashi alef's detached lower limb can resemble a patah;
a tight crop alone can conceal that distinction. Give a dedicated reader the
enlarged word and wider font context. Resolve each occurrence independently and
keep genuinely uncertain marks for human review.

### Reused printings and electronic review

- When several documentary printings share a canonical identity, keep the canonical
  boundary outside the printing options, and select page provenance with the
  corresponding words. Expose interior verse ranges independently of printed
  paragraphs. Keep local printing declarations in the service that selects them.
- Adding a later translation must not fill an earlier edition's translation gap.
  Check earlier callers after adding shared providers, including a counterpart
  whose selected conditions leave no visible content. Inspect the complete
  generated correspondence graph, including contextual quotations and provider
  fallbacks, rather than just newly registered roots.
- In electronic-book QA, `content-visibility: auto` can omit off-screen rows from
  `innerText` while the rows remain correctly available to the reader. Verify
  conditional visibility through DOM nodes and computed styles, and scroll the
  relevant section into view before claiming text is missing.
- Preserve exact reviewed artifact hashes. A bounded correction after a review
  needs an explicit amendment and refreshed affected exports; a historical
  approval is not approval of a changed artifact.

- If one language has an untranslated section ending, give the next paired
  section an explicit shared transclusion boundary. Otherwise its English
  preamble can align ahead of the untranslated Hebrew remainder. Check the
  actual compiled and rendered transition in both column and mobile layouts.
- Marker-only paragraph tails retain their scopes and running-head markers but
  must not create a blank printed paragraph. Empty alignment carriers must not
  create mobile divider rows. Preserve targets, page links, conditions, graphics
  and unknown semantics; absence of text alone does not mean a node is disposable.
- Adjacent bilingual rubric labels need bidi isolation and visual spacing. Keep
  each language's source punctuation rather than changing the transcription to
  repair a display problem.
- A reviewer with read-only file access needs explicit screenshot filenames,
  not only a QA summary or directory path. Supply a frozen inventory binding
  PDFs, rendered pages, HTML, browser screenshots and reports to their hashes.

- Name `encoding="utf-8"` on every importer text read/write, including JSON and
  YAML settings. A locale default can silently corrupt Hebrew. Run the repository
  `test_text_encoding.py` guard with focused importer tests before publishing.

### Fine-mark absence and independent correction review

Full-width bands can hide thin marks when the display scales them down. Before
calling a vowel or meteg absent, inspect its complete word at a readable enlarged
size. Distinguish a detached holam above a vav head from the head itself. A rule
against supplying absent vowels is not evidence that the source omits them.
Keep occurrence-specific image inventories; review corrections as critically as
the initial readings, and retain rejected correction records.

Separate a mark’s physical position from its logical Unicode attachment. In
conventional Hebrew typography a holam belonging to the preceding letter may
be shifted above a consonantal vav. For the usual pointed Tetragrammaton, retain
the confirmed printed dot as `יְהֹוָה` (holam on the first he, qamatz on vav),
not `יְהוָֹה` merely because the dot appears above vav’s head. This does not
authorize supplying an absent dot or normalizing a demonstrated source anomaly.
When readers disagree, review mark presence and logical attachment separately,
and preserve the occurrence-specific evidence for both decisions.


## Same-setting comparisons and heading boundaries

- A clearer impression of the same body setting can settle a damaged mark.
  Establish that relationship from the surrounding glyph profiles, rule breaks
  and line endings. A matching liturgical passage from different typesetting
  does not establish what was printed. Record the exact comparison leaves and
  the independent reader's evidence. Even if an entire run shares the same
  setting, compare each target leaf for copy-level differences in pointing,
  punctuation, letters, marginalia and folios. Use the target copy's facsimile
  and exact reading. Do not treat an incomplete image download or contact sheet
  as evidence that a final leaf is blank.
- Track page changes inside continuing notes separately from body-page changes.
  A footnote spanning two scans can misassign surrounding body words in a
  flattened comparison. Verify both the physical body progression and the
  note's own continuation before reporting an omission or changing its facsimile.
- Keep the parent verse number with the half-verse text in one inline quotation
  container where independently aligned call and response would otherwise
  produce a separate number-only row. Keep their source and roles distinct.
- Put paired headings in a discrete structural range before opening rubrics.
  On narrow screens both headings must precede either column's preface.
  Exercise actual date-aware branches in the browser with a fixed time and
  place, separately from the volume's declared day and print defaults.


### Complete fine-mark and range-layout checks

- A blind transcription that omits a class of marks, such as metegs or
  cantillation, does not independently verify that class. Complete an explicit
  image comparison across the affected leaves, using enlarged word or half-line
  crops and the authorized replacement reader when necessary. Keep qualified
  or failed reviews alongside the supplement; do not relabel them as approval.
- Preserve the distinction between a chapter opener and an empty scope
  terminator before suppressing unprinted chapter numbers. A later bounded
  Scripture quotation must not turn a terminator into a new chapter scope.
- Inspect actual compiled range boundaries. A singleton verse can lose its
  source line container even when a longer range from the same poem preserves
  it. Supply a caller line group/line where necessary. Preserve explicit
  untranslated rows rather than joining them to neighboring translations to
  repair layout. A poetry flag alone is insufficient: check that the generated
  line structure represents the poem, rather than one line containing the whole
  work. Distinguish responsive logical verse lines from exact printed brickwork.
- The shared page inventory takes zero-based `facing_leaf` input and derives
  one-based `facing_scan_page` output. Record reciprocal source evidence, then
  regenerate and inspect the derived map. An unrecognized correction key can
  silently leave verified pairs unset. Keep metadata-only repairs to previously
  accepted leaves explicit and separate from changes to their words.


## Repeated printings and review reproducibility

- Preserve distinct printings under one canonical prayer identity, with local
  selection at every documentary occurrence. Keep each printing's words and
  facsimile. If just one printing is translated, gate that translation on its
  evidenced occurrence; do not invent an empty translated alternate or let it
  fill the other occurrence. Test the actual source under each selection.
- When consolidating an earlier provider, retain its complete quotation markup
  and reference scopes. Bind both the original provider and its earlier callers
  to immutable source snapshots. Before a full rebuild writes anything,
  regenerate both from their owning recipes with the same correction pipeline
  and compare them. Permit an apparent duplicate only when its relocated source
  is exactly the reviewed derivation; unrelated or edited providers still fail.
- Check normalized filenames against all earlier batches even in temporary
  preview scripts. Use the production isolation checks before writing a draft.
  Check structural correspondences across service files too: two installments
  must not compete for one whole-group reference. Give partial sections distinct
  identities and assemble their order explicitly.
- A separate printed role block and speaker metadata can describe the same
  physical label. Emit that label once, combining its source provenance with its
  role and abbreviation semantics. Preserve labels repeated at different places.
- Parse a transclusion range into its endpoint identities before registry lookup.
  The range expression itself and truncated range prefixes are not new identities.
- Give every external reader attempt a separate output file and explicit image
  filenames. Do not restart an interrupted attempt into a file an earlier child
  may still write. Preserve failed attempts; a failed image open is not a reading.
  If recovering a complete first result from overlapping output, retain the raw
  bytes and record the exact recovery and hashes rather than silently repairing
  its transcription.
- Preserve optional fields when preparing review extracts. An absent field and
  an explicit empty list can have different behavior. Freeze the extract against
  its full input and correct any review-only transformation errors explicitly.


### Reflowed words, roles and actual bilingual rows

- Preserve physical end-of-line hyphens in reading evidence, but join ordinary
  words when generating reflowed text. Retain genuine compound hyphens while
  removing the physical line-wrap whitespace. Audit every English fragment for
  letter-hyphen-whitespace-letter, including same-fragment breaks; checking only
  cross-page joins misses these. Do not use sic/corr for ordinary layout reflow.
- Bind each citation to its actual source phrase and bounded target. After
  export, check its occurrence count and visible attachment, not only that its
  target exists. A citation with no bounded anchor can repeat in every stanza;
  valid XML and consecutive note numbering do not establish correct ownership.
- A source block's speaker metadata can describe a label later inside the block.
  Do not automatically repeat it at the start of every extracted span. Bind
  printed labels to their actual positions. An unlabeled continuation does not
  justify another printed cue or an undocumented speaker analysis attribute.
  Column headings govern their own first utterances, rather than both preceding
  the first column's text. Regional prelude rubrics precede the role and its words.
- Verify actual compiled bilingual row membership for every shared performance
  part. Exact per-language words and valid shared URNs alone do not establish
  pairing. A one-sided continuation can disrupt later alignment; inspect the
  paired resumption and ensure each expected Hebrew/English part occupies the
  same actual parallel row. Recheck mobile role-to-words attachment separately.
- A selected installed font can still lack a source punctuation glyph. Inspect
  the rendered glyph and missing-character logs; font-family availability alone
  does not prove character coverage. Preserve documentary punctuation when
  addressing fallback, and verify the surrounding Hebrew face and pointing.

- Audit every abbreviated role cue, rather than only a sample of known failures.
  Verify its printed position and semantic speaker separately. At a mid-line
  speaker change, retain the inherited speaker before the cue, split both
  languages at the evidenced transition, and keep the outer stanza identity.
- A bare milestone can correctly end a reference range without starting a new
  parallel row. A heading-only extraction test therefore does not establish that
  both headings precede a one-sided preface. Give the following content a bounded
  shared structural container and test actual parallel compilation and mobile
  reading order. Preserve the enclosing section's full content range.
- Keep regional captions inside their conditions, and give each regional entry
  a shared structural boundary before its caption. Check all such captions at
  both widths: a caption correctly positioned on desktop can interrupt the
  preceding Hebrew/English pair on mobile.


### Performance turns, bounded reuse and acrostics

- A translated clause can reverse the order of two Hebrew performance turns.
  Align the complete coherent clause; retain the printed Hebrew speaker change
  at its exact lexical boundary. Strophes follow the poem's acrostic, rhyme and
  punctuation, independently of speaker turns and bilingual display rows.
- Test initial labels beside their words in the actual parallel output. A label
  outside a direct transclusion can become a separate row; wrapping that
  transclusion in an opaque inline element can instead disrupt later pairing.
  Where this demonstrably prevents keeping the label outside the source, use
  the documented local `performance-rubrics` exception for that literal label
  alone. Default it off for standalone reuse, select it locally in the source
  performance, and keep it outside any nested canonical Bible range.
- In Heidenheim–Marmorstein acrostic captions, the user superseded earlier
  readings of ע״ם with ע״ס (על סדר). Check current authoring inputs and generated
  output across volumes, and record a superseding adjudication beside immutable
  reading history. Preserve original OCR and independent-reader reports. This
  correction does not replace a genuinely printed ע״פ caption.
- Mark verified acrostic letters as complete graphemes, including their points.
  Bind repeated words to source offsets and exact fragments, preserving Divine
  Name and quotation markup. Record an undecoded closing signature honestly;
  retain its caption and do not invent letter selections from the author's name.
- Prefer known milestone units for repeated reference units. A bounded,
  nonrepeated canonical opening phrase can use an inline `seg/@corresp`.
  An unknown milestone unit can invoke path-depth fallback and truncate an
  enclosing source part. Test the enclosing part, stanza, phrase and quotation
  through the actual resolver and compiler, including root-level text tails.
- Audit a whole biblical verse across consecutive performance fragments, rather
  than rejecting each fragment separately as incomplete. If the containment
  hierarchy prevents a complete verse range across those turns, expose a
  separately verified canonical source projection from the exact same printing.
  Preserve its paragraphs, pointing, facsimiles and credits; do not transclude
  that projection into the service a second time. Reuse existing half-verse and
  subverse identities at their actual extents, not merely their incipit words.
- Check numbered Bible book identities against actual canonical providers.
  English display names such as “1 Kings” do not establish the URN spelling;
  the existing corpus uses `kings_1`, `samuel_2`, and analogous names.
- Standalone compiler checks must initialize the public default-settings path.
  Constructing a raw `LinearData` object alone does not apply static defaults.
  Distinguish that uninitialized state from a book's deliberately undefined
  reader setting when testing the three conditional states.
- Matching alignment markers do not prove that words are present or that labels
  share their actual row. Verify words, label attachment, link rectangles and
  final desktop/mobile geometry. Keep independently printed reprise blocks
  outside a long poetry line when their documentary structure permits it.

- Verify source-page provenance for every directly reusable range, including
  half-verses, subverses and bounded opening phrases. A page marker preceding
  the range is excluded when that range is extracted. Resume the same verified
  page inside the range before its first word, without duplicating visible
  backlinks when the page has not changed.
- Validate canonical provider uniqueness after all source amendments and
  projections have run, covering both earlier files and distinct files generated
  in the current batch. Include reused identities from translation collections
  such as Metsudah. A resolver can warn and discard one duplicate provider;
  resolving to one mapping therefore does not prove uniqueness.
- Give an independently printed closing reprise cue an explicit paragraph when
  it otherwise joins the following composition in export. Preserve its position,
  wording, destination and conditional ownership. Inspect the generated TeX and
  rendered page: a standalone note in source XML need not become a standalone
  printed paragraph.

- Put counterpart condition captions in their own shared alignment context.
  A caption-only `tei:div/@corresp` can contain the existing `j:conditional`,
  retaining its instruction note and the original explicit closer after the
  governed words. Verify true, false and undefined states through the actual
  compiler; the closing division must not shorten the conditional scope.
- Recognize Hebrew condition rubrics without their combining marks when testing
  wording, while preserving every mark in transcription. A literal unpointed
  substring such as שבת will not match the pointed שַׁבָּת and can misclassify
  a ritual instruction as explanatory commentary.
- A caller anchor before an external transclusion can remain in an empty
  parallel row even when it follows the alignment milestone. Use the existing
  standoff annotation mechanism to target the exact edition-qualified source
  range, keeping commentary in its annotation project. Verify every caption
  survives inside the intended lexical paragraph, appears in the correct
  language column and retains source order; do not silently broaden its target
  by dropping an edition qualifier.

- Test Contents landings against every visible counterpart heading, including
  the toolbar edge, rather than only the primary heading. An opening paired
  heading can use its shared row as the scroll target; later nested headings
  and ordinary word anchors must retain their own positions.
- Inspect decided caption scopes on mobile as well as desktop. Hiding rubric
  text alone can leave a grid gap and a translated-column divider. Pure
  marker-only rows must collapse when no undecided marker remains visible,
  while unknown closing rules, commentary and source controls stay intact.
  Include false outer scopes around unknown inner captions in the tests.

- A conditional's own instruction note describes when the passage is selected;
  it disappears when that condition is true. Keep ritual actions, speaker cues,
  reprise directions and other instructions that still apply inside the selected
  passage as ordinary notes at their exact source positions. Removing a redundant
  nested condition must not move an end instruction to the beginning, or turn an
  action into a condition caption. Test both the chosen and undecided routes.
- A transparent speaker wrapper around an external transclusion can change the
  compiler's parallel-stream boundaries when an untranslated paragraph intervenes.
  Where the printed paragraph contains one source call, keep its literal speaker
  description with that paragraph and the transclusion directly accessible. Do
  not add spoken-role `@ana` metadata. Verify every
  counterpart row through the actual compiler; shared identities alone do not
  prove that a long translated response stays beside its Hebrew counterpart.
- Evaluate scan-link repetition against the text actually displayed. Keep
  candidates needed by alternative electronic routes, then suppress repeats on
  the reader's visible route after every settings change. The static HTML
  fallback must also show only page transitions. For PDF, decide after instruction
  selection: a link inside an omitted instruction must not suppress a later body
  link. Keep edition and column histories separate, including full-width
  continuations, and preserve every documentary page marker in source XML.

- End a reusable stanza before the following line's page marker and conditional
  entry, rather than merely before its next prayer-part milestone. Check every
  page event in the compiled range, including empty trailing markers; correct
  words and word-bearing facsimiles alone do not exclude a later page leak.
- Equivalent caller and source conditions must not print nested copies of the
  same undecided delimiters. Inside a positive caller gate, a locally scoped
  declaration may assert only the predicate that gate already entails, allowing
  the source gate to resolve without removing its standalone behavior. Restore
  the declaration at the gate's end and test true, false and unset states,
  including unrelated conditions afterward and each printed language's marks.
- Review every signed source variant, including those no reader asked about.
  Keep independently optional phrases distinct from signed alternative readings.
  Put signed alternatives in anchored apparatus and preserve the main reading;
  do not leave an incidental second spelling among the recited prayer words.
- Where competing orders share a full refrain, select one order and recite the
  shared refrain and continuation once. Link a printed abbreviated reprise to
  that displayed full occurrence. Retain a second physical translation printing
  with its own provenance; collapse it in the service only with an explicit,
  verified equivalence record, never by assuming that two translations agree.
- Exact Bible projections must identify their enclosing chapter and verse before
  a half-verse or named subverse, without claiming missing words. Verify each
  continuation belongs to that same source identity; reject an explicitly
  foreign-source paragraph even when it lacks a new correspondence marker.
  Test the actual resolver and compiler across paragraph and page boundaries.

- Check later-service appends on both freshly rendered trees and parsed XML.
  Appending before versus after serialization can change otherwise unchanged
  predecessor files on the next full rebuild. Use the same serialization boundary
  before an absent call is added, preserve an existing valid call, and test exact
  bytes, scoped content, pointing and binding spaces on both paths. Retain failed
  equivalence records; do not hide a semantic change behind a formatting exemption.


### Hoisted units, source links and poetry rows

After whole-unit milestones move outside their blocks, verify enclosing canonical
stanza destinations still compile when a range starts at the first point of an
empty line carrier. Carry only a containing boundary through that empty entry
chain; never include preceding words or verse markers. Check the resulting PDF
link action: an internal canonical reference must retain a local destination,
not fall back to a `urn:` URI.

A complete source poetry line may be transcluded directly or inside a speaker
segment. Preserve both the source group boundary and the caller's authored row,
including its cues and attachments. Compare actual paragraph counts and group
spacing after upstream changes, then inspect page boundaries for stranded lines.
Do not repair reflow with page-specific breaks or by changing source words.

- Revisit paratext classification after source adjudication. A block originally read
  as a translation cue can turn out to be part of a performance caption. Bind all
  of its physical pieces to that caption and remove it from metadata-only coverage;
  a character ledger must verify the kind of coverage as well as its count.
- A narrowed projection bibliography must establish the opening page before the
  first selected word. A later page change cannot supply that opening page;
  preserve an evidenced leading marker or reject the projection until supplied.
- Audit new edition-wide Name contexts against every earlier occurrence in that
  edition. Identical Hebrew can have different grammatical readings in its own
  translations. Narrow a literal context to the evidenced nominal reading rather
  than extending it to predicate attributes in another occurrence.

- Verify real word spaces on both sides of run-in instruction and description
  notes, including a cue immediately after a closing quotation or colon. Adjacent
  rubrics need one separator. Test copied text as well as CSS appearance, and keep
  opening punctuation attached; do not change prayer words to repair export layout.
- Let virtualized browser rows finish painting before hit-testing source links.
  Recheck a failed first hit after layout and paint settle, without changing CSS.
  Preserve the initial observation and the stable result so a premature QA probe
  is not reported as a product regression.

- Search shorter incipits as well as complete normalized strings. A full-string
  search can miss an existing prayer because one witness prints a mater lectionis
  that another omits. Inspect the complete existing milestone extent, including
  its translations, before deciding that a hit is merely a shared phrase. Keep
  provisional registry additions out of an independent review's preexisting
  registry evidence; otherwise the review can circularly approve the proposal.
- A page marker's XML tail can contain prayer words. When copying a marker only
  to resume verified page context, clear the copy's tail and retain the original
  words in place. Verify exact word order and occurrence counts after adding
  captions, on every route that displays those captions and their prayer words.

- A canonical `@source` attribution does not make a resolvable canonical provider.
  Check providers separately in each language of the current project. A provider
  in another edition is no reason to suppress this edition's correspondence for
  a newly complete work. Expose the existing identity once; distinguish a complete
  prayer from an opening stanza, and an exact biblical half from a whole verse.
- Preserve logical paragraphs through scan-page boundaries. A physical reading
  block is not automatically a paragraph: check continuations that split a phrase
  and visible paragraph gaps within a single block. Keep reference and performance
  boundaries independent of those paragraphs.
- Bind an abbreviated repeat cue after the complete phrase it follows. A source
  part boundary inside that phrase must not move the cue between its words.
  Expand only evidenced repetitions in reusable compositions, using actual source
  text targets; speaker notes, citations and other annotations are not repeatable
  prayer parts. Keep the documentary cue and its source evidence separately.
- Before adding source citation notes, inventory the existing notes and their
  owners. A wrong-owner note needs relocation, not a second copy. Check exactly
  one rendered occurrence per physical source caption, and retain its raw wording
  separately when the generated reference normalizes chapter:verse punctuation.
- A dedicated reading question must name its precise target and occurrence in
  neutral unpointed text. An unnamed word pair or an enlargement of a neighboring
  occurrence is a locator failure, even when its reader supplies a confident
  answer. Preserve that failure and dispatch a separately preflighted repair.
- Exercise the complete documentary pipeline, including derived row construction,
  before final exports. A successful source renderer or intermediate view does
  not prove complete row membership, per-occurrence rubric ownership, or subverse
  handling. Rebuild range lists after splitting source units; keep different local
  directions in their service occurrences rather than a reused row.
- Check actual resolved ranges for edition-only words between canonical phrases.
  Use a known liturgical milestone unit such as `prayer-part` when local and
  canonical URI depths differ; an unknown unit can invoke the legacy depth
  fallback and enlarge the preceding range. Include XML root tails when comparing
  compiled fragment text, since a page marker can carry prayer words in its tail.
- A generated module must not overwrite another book's settings profile or root
  index, or introduce another filename for the same existing provider identity.
  Verify both XML and settings ownership and test atomic promotion across every
  project the importer owns, retaining unrelated files unchanged.
- Validate synthetic renderer outputs against the actual RelaxNG and compiled
  Schematron as well as checking their XML shape. A mapped `half-verse` requires
  `@n="a"` or `@n="b"` as its semantic discriminator; these values are not printed.
  Keep that required attribute while omitting unprinted chapter and verse numbers.
  Exact halves may use local chapter and verse contexts with canonical `@source`
  attribution, without claiming the missing whole verse as a provider.
- Review the writer's final XML, not only the renderer's in-memory preview.
  Shared normalization moves whole-unit milestones outside their blocks, marks
  Names, applies naming conventions and normalizes Unicode. Recheck actual
  compiled ranges from those final bytes and preserve their artifact hashes.
- Inspect untranslated service structure as well as prayer words. An English
  service with no source content needs neither an addressable empty file nor an
  index call; empty occurrence divisions in a partly translated service are not
  counterparts. Preserve real source headings, directions and later translations.
  Remove stale empty providers through checked ownership and the shared atomic
  writer, so a failed build cannot leave index changes or deletions behind.
- Verify links in the rendered artifacts, including literal references whose
  displayed occurrence overrides their semantic target. A pure-source identity
  can resolve in the reference database yet be absent from documentary output.
  Link that instruction to the surviving displayed occurrence, and check its
  actual landing words rather than accepting an unresolved URI or plain text.
- A printed instruction can span several source-reading blocks because English
  embeds Hebrew prayer titles. If their image coordinates and grammar form one
  sentence, encode one instruction with inline `tei:foreign` labels or language
  metadata on its links. Keep every block's exact provenance, wording, punctuation
  and source marker; do not turn each language fragment into a new paragraph.

- Align complete translation clauses with their corresponding Hebrew clauses.
  A common outer row does not prevent a one-sided internal paragraph separator
  from dividing an English word or sentence in the PDF. Split documentary rows
  at verified bilingual clause boundaries while retaining the continuous logical
  source paragraph and exact word sequence in reusable files. Inspect the actual
  parallel PDF, including row gaps and line-end hyphenation.
- A repeat cue consisting of a prayer title or incipit uses a named text reference
  with its printed wording. Empty `ref type="page"` elements replace printed
  navigational numbers; do not convert an entire lexical cue to a bare generated
  page number. Verify both the readable label and the actual internal landing.

- Reflow physical maqaf line wraps in the shared logical writer, after inline
  markup and serialization formatting have been accounted for. The preceding
  maqaf and following newline can occupy different XML fields around page or
  reference markers. Keep notes and setting values out of the main-text stream;
  preserve their own text and explicit paragraph, poetry and alternative-reading
  boundaries. Check selected links' earlier destinations as well as the new pages.
- Preserve the original paragraph grouping when assembling a canonical verse
  from several quoted pieces. A physical page turn must not create a paragraph
  or separator inside a maqaf-linked word. Inspect the actual resolved text with
  strict whitespace checks: a letters-and-points comparison alone misses this
  defect. Keep the page marker and identify same-word continuations explicitly.
- Re-query live navigation controls after opening a dialog. A reader can replace
  its Contents dialog on each opening; clicking an anchor retained from a removed
  dialog tests a detached element rather than the reader. Preserve that invalid
  attempt, then repeat against the newly attached dialog before classifying a
  landing or open-overlay observation as a product failure.
- After extracting an inline alternative into apparatus, check the punctuation
  that follows its closing delimiter. A colon-only continuation still belongs
  to the preceding phrase; use the existing explicit join boundary rather than
  adding a word space when adjoining physical source blocks.
- Verify that an approved boundary change is actually written over an existing
  file. XML equivalence checks must preserve meaningful whitespace between inline
  children; ignoring all blank text nodes can hide a word-space correction. Test
  the existing-file write path as well as a fresh in-memory rendering, while
  retaining a no-op check for harmless indentation between structural blocks.
- When a source-citation caller is stranded in an empty row, audit the entire
  book for that pattern in both languages before regenerating exports. Attach
  each note to its actual printing after chapter/verse boundaries. If the
  canonical verse belongs to an earlier printing, use the existing local verse
  correspondence with this edition's qualifier; do not send the note elsewhere
  or create a duplicate canonical provider.
- A note caller in the correct paragraph can still wrap onto a line alone.
  Check its actual lexical neighbor in desktop and mobile browser output across
  the whole book. Use the shared renderer to keep callers attached; a word joiner
  beside an atomic button alone may not prevent a browser break. Preserve native
  keyboard activation and focus, configured mark typography, conditional hiding
  without extra spaces, and print visibility in regression checks.
