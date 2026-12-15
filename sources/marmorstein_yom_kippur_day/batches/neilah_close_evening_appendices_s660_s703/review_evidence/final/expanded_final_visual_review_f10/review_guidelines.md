Applicablepresentationguidelines. SourcefileSHA256 24bf0094a7ed7e10ee539074bfbfd14c61b5b0b0b44b78b6b3dd2db12acd259e
## Scan instructions lines335–369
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
## Scan instructions lines427–461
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
## Scan instructions lines490–529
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
## Scan instructions lines740–752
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

## Scan instructions lines990–1007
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

Expanded closing is a bounded Hebrew-only module, not wholeYomKippurexpandededition. Actualsequence: ordinarypostfastFullKaddish(singleleila)+Titqabbal; conditionallyMotzaeiShabbatVeyittenLekha+Psalm128; AleinuONCE; YatomKaddish. Inspect actual legibility/continuity/headings/pagearrows/notes/colophon/intentionalblankverso and closingdisposalnotice. Do not demand inventedEnglish. Source/Biblewordacceptance andsettingstruthroutes remain separategates. InheritedcanonicalURNcitations/barearchiveidentifierURI actions mayneedexternalhandler; actualdirectscanbacklinks separatelychecked. No newlayout failure maybewaved as inherited withoutpixelproof.
