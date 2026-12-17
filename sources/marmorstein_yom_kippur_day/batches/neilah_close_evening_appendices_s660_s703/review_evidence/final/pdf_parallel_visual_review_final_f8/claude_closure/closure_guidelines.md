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

Focused independent closure of contact-sheet concerns, within one combined final PDF gate. Seven assignments split the required56images; each reviewer was responsible only for its assigned images. No single contact assignment needed to review fullpages assigned elsewhere. All image Read receipts are preserved. Do NOT assume other findings are resolved: independently use the following actual evidence.

ASSIGNED BATCH 2 SHA 7265e019582baea7376965e5d058cf13c669db31b7eb82f58361a7a48c3090c1
{
  "status": "approved_visual_review",
  "findings": [
    {
      "id": "B02-INFO-1",
      "severity": "info",
      "pdf_pages": [
        522,
        524,
        528
      ],
      "issue": "Re-check of the F3 faults in the current pages: none of them is present on pages 522–529.",
      "evidence": "p.522: the זכור ברית אברהם row has its whole English sentence in one cell. No 'covenant of / the patriarchs' split and no Thirteen Attributes 'great in / kindness' row appear on these pages. p.528: 'ap-pear' is hyphenated inside a single cell paired with ועתה יגדל נא, not across a row gap. p.524: the repeat cue reads 'סדר דוכן as on page 396' with a readable label. No bare 513 cue appears anywhere on pages 522–529."
    },
    {
      "id": "B02-LOW-1",
      "severity": "low",
      "pdf_pages": [
        526,
        527,
        528,
        529
      ],
      "issue": "The parallel-column pages stop about 1.9–2.3 in above the bottom margin, while the full-width Hebrew pages (522, 525) run lower. Text continues correctly across the page breaks; this is a matter of page density, not lost content.",
      "evidence": "Page 527 ends at about y≈1245 px and page 528 at about y≈1255 px out of roughly 1584. The full-width text on p.522 reaches about y≈1500. No text is missing at the breaks: כהיום הזה continues from 525 to 526, and the Kaddish continues from 528 to 529 in both columns. No before images were supplied, so I cannot tell whether this is a new regression or unchanged earlier layout. It looks systematic, so I do not treat it as blocking."
    }
  ],
  "limits": [
    "This batch's scope had only 8 new full-page images (522–529). It supplied no before images, no prefix or contact sheets, and no rejected_f3_comparison images, so for B02-LOW-1 I could not tell a new regression from unchanged earlier layout, and no flow check against contact sheets was possible.",
    "The concluding colophon does not appear on pages 522–529, so I could not assess it. Page 529 ends with the Shema row. The next row (presumably ברוך שם) is on a page outside this scope, so I could not see the continuation after Shema or any later installment boundary.",
    "The F3 faults I checked for may originally have been on pages before 522 (such as the Thirteen Attributes rows). This review only shows they are absent from pages 522–529. It does not certify earlier pages.",
    "I did not compute the PDF and image SHA-256 hashes myself, because I was limited to the Read tool. The pdf_sha256 above is copied from scope.json.",
    "The images are about 1224 px wide, which fits 144 dpi on letter paper. Hebrew pointing was readable but not checked for transcription; this was a presentation review only.",
    "This approval covers only the eight documentary_parallel PDF pages listed. It does not cover any other PDF or HTML artifact."
  ]
}

ASSIGNED BATCH 3 SHA 19e85540273f8e794bc876a69bc60f34b68854728d5a0707144e387cfa1d0d47
{
  "status": "approved_visual_review",
  "findings": [
    {
      "id": "F1",
      "severity": "info",
      "pdf_pages": [
        530,
        531,
        532,
        534,
        535,
        536
      ],
      "issue": "On full-width pages the margin for the source arrows switches sides with page parity, and it is always the side opposite the folio. Even pages have the folio on the right and arrows on the left; odd pages have the folio on the left and arrows on the right. If the folio marks the outer edge, as it does in a right-to-left-bound book, the arrows are in the gutter.",
      "evidence": "Page 530: folio 522 on the right, arrow on the left. Page 531: folio 523 on the left, arrows on the right. Same pattern on pages 532–535. None of the arrows touch the text. No before image was supplied, so I can't say whether this is a new regression or unchanged earlier layout. It does not block approval, but it should be checked against the book's intended binding direction."
    },
    {
      "id": "F2",
      "severity": "low",
      "pdf_pages": [
        533
      ],
      "issue": "In the English instruction, the colon after the linked Hebrew title is drawn at the left edge of the Hebrew word, inside the link box. A reader of the English line may see ':עלינו' as if the colon came first.",
      "evidence": "'At the close of the Sabbath the following is said before :עלינו' — the red link box encloses both the colon and עלינו. The source punctuation is kept, which the guidelines prefer, but the guideline about adjacent bilingual labels also asks for bidi isolation. Cosmetic only; no before image, so I can't tell whether it is new."
    },
    {
      "id": "F3",
      "severity": "info",
      "pdf_pages": [
        533,
        536
      ],
      "issue": "The rendered page images show coloured link borders: red around internal cross-references and cyan around footnote source links.",
      "evidence": "Red boxes around קדיש שלם / עלינו / קדיש יתום and יהא שלמא רבא וכו׳.; cyan boxes around footnote references. All labels are readable and none is a bare cue. Whether these borders print depends on the viewer, so this is not a layout defect."
    }
  ],
  "limits": [
    "The scope manifest assigns only the eight new full-page images, pages 530–537. No before images, prefix contact sheets or rejected_f3_comparison images were listed, so none were read. I can't separate new regressions from unchanged earlier layout, and I did not reuse any earlier approval.",
    "None of the four earlier F3 faults could be checked here, because none of the passages appears on pages 530–537: the English text 'great in / kindness' for the Thirteen Attributes, the 'covenant of / the patriarchs' split in Zekhor, the 'ap-/pear' split in Numbers 14, and the bare 513 repeat cue. Their status is unverified in this batch, not shown as fixed. The repeat cues on these pages (pages 533 and 536) all have readable labels.",
    "The concluding colophon and the rest of the memorial service are on pages 538–541, which were not assigned. I can't verify the colophon, or whether the blank lower part of page 537 is a normal page break or missing continuation.",
    "The 'new installment boundary' is not marked in the scope. The pages read flow continuously: end of Ne'ilah → evening service → havdalah instructions → Kiddush Levana → Kaddish → memorial service. I found no break in the recited text across the transitions I could see.",
    "Read at the supplied resolution, which was enough to read the words. I did not compare the text against the source; this was a presentation review only.",
    "Approval covers only these eight page images of this PDF hash. It does not approve any other PDF pages, profiles or HTML artifacts, and it relies on no machine-QA results."
  ]
}

ASSIGNED BATCH 4 SHA 3b4c83988bc88be1149268f401a966123e6d411b55b23420fe406f289200bd21
{
  "status": "approved_visual_review",
  "findings": [
    {
      "id": "F-1",
      "severity": "minor/informational (non-blocking)",
      "pdf_pages": [
        539
      ],
      "issue": "A full-width horizontal rule appears near the bottom of the last liturgical page with no footnote or source label under it.",
      "evidence": "page-0539.png: a rule runs the full width of the text block at about y≈1195 px, and the space below it is empty. On other pages in the contact sheets, the footer rule is shorter and has a source label under it. It may be an intentional end-of-text divider or an empty footnote separator. It does not hide or displace any text. No before image was supplied, so I can't tell whether this is a new regression or the earlier layout."
    }
  ],
  "limits": [
    "No before images and no rejected_f3_comparison images were included in this batch. So I couldn't sort any concern into new regression vs unchanged layout, and I didn't use any earlier approval.",
    "I could not check the four F3 faults in this batch. None of the assigned full pages (538–541: end of Yizkor, back matter, colophon) contain the 13 Attributes, Zekhor, the Numbers 14 'appear' row or the bare 513 repeat cue. The contact sheets cover pages 1–80 only and are reviewed for flow alone, which doesn't let me verify word-level row splits. Those checks must be done by the batch that holds those pages; this report says nothing about them.",
    "Contact sheets were reviewed for flow, columns and page ends only, not word-level typography, as instructed.",
    "I did not check link targets, PDF annotation rectangles or bookmarks/outline. This was a visual review from PNGs only, with no PDF interaction.",
    "I did not recompute image or PDF hashes. The SHA256 values are copied from scope.json.",
    "The guidelines file contains excerpts only (scan instructions lines 335–369, 427–461, 490–529, 740–752, 990–1007). I applied the visual-presentation items from those excerpts.",
    "This approval covers only the eight images in this batch for documentary_parallel book.pdf. It does not approve any other PDF profile, HTML artifact or page range."
  ]
}

ASSIGNED BATCH 5 SHA 3e98d40605c2013d66e5e907296b710776b47fc7183cd1dd2aa8e36d224257d5
{
  "status": "approved_visual_review",
  "findings": [],
  "limits": [
    "This assignment contains only 8 contact sheets ('unchanged' scope, PDF pp.81-240). No full-page 144 dpi renders and no before images were assigned in this batch, so no regression-versus-prior comparison was possible and none is claimed.",
    "At contact-sheet resolution I checked only page flow, column direction, page ends, headings/footnote placement, blank-space anomalies and gross overlap. Word-level typography was not and could not be assessed.",
    "The four F3 faults cannot be confirmed fixed or absent from these images: (1) 13 Attributes English 'great in/kindness' split across the wrong Hebrew rows; (2) Zekhor 'covenant of/the patriarchs' split; (3) Numbers 14 'ap-/pear' split across a row gap; (4) bare '513' repeat cue without a readable label. Pp.167-204 (Selichot) and 224-238 contain many small red boxed labels and litany rows that may include these passages, but their text is unreadable at this scale. I have not assumed the faults are fixed. They must be checked on full 144 dpi page renders in another assignment.",
    "The red label contents, marginal source-arrow targets/link rectangles, linked Hebrew titles and exact Hebrew/English row correspondence were seen only as presence/position, not read.",
    "The recitation-continuity check at the new installment boundary and the concluding colophon are outside pp.81-240 and were not in this batch.",
    "The PDF sha256 is copied from scope.json. I did not recompute it (Read-only). I didn't verify the image file hashes either.",
    "This approval covers only the overview scope of these 8 contact sheets. It does not approve full-page review, other PDF profiles or HTML artifacts, and it does not draw on machine-QA results or earlier approvals."
  ]
}

ASSIGNED BATCH 6 SHA 039433606d7ccdb57c35475c2d04aa570ad4a6502cbb9f9743b0823608782f5b
{
  "status": "incomplete",
  "findings": [
    {
      "id": "B06-1",
      "severity": "medium",
      "pdf_pages": [
        281,
        325,
        376,
        377,
        383,
        385
      ],
      "issue": "Red horizontal lines and outlines that seem to run past the Hebrew column into the gutter or the English column. These could be overlap, misplaced link or annotation rectangles, or rule collisions.",
      "evidence": "Contact thumbnails: on 281 there is a red box at mid-left with a line extending right. On 376 and 377 red lines cross the left column at the height of red-outlined English spans. On 383 and 385 red lines start at the left margin and continue into the right column. The scale is too small to tell intended red rubric styling from a collision. The pages are in 'unchanged' scope and no before images were supplied, so I can't classify this as a regression or as unchanged prior layout."
    },
    {
      "id": "B06-2",
      "severity": "low",
      "pdf_pages": [
        288,
        289,
        358,
        359,
        360,
        361,
        364,
        366,
        368,
        370,
        373,
        374,
        379,
        380,
        382,
        397
      ],
      "issue": "Recurring red-outlined spans inside the Hebrew column. They are probably intended refrain or cue styling, but not verified.",
      "evidence": "Small red rectangles appear at consistent positions inside the left-column text. I can't tell at contact scale whether they are styled text, PDF link borders made visible, or highlight artifacts. No before images were supplied."
    },
    {
      "id": "B06-3",
      "severity": "low",
      "pdf_pages": [
        256,
        262,
        264,
        265
      ],
      "issue": "Teal or cyan highlighted boxes at the bottom of the columns, possibly visible link-annotation highlights.",
      "evidence": "I see light-teal filled rectangles at the foot of the left column on 256, 262, 264 and 265, and at the foot of the right column on 262. I can't read their text at this scale."
    }
  ],
  "limits": [
    "I was assigned only contact sheets. No full-page 144 dpi renders and no before images came with this batch, so word-level typography, row pairing within lines, clipping and corrupt glyphs couldn't be checked. The scope also forbids judging those from contact sheets.",
    "I couldn't confirm or rule out the four rejected-F3 faults from these images: the 13 Attributes 'great in / kindness' split, the Zekhor 'covenant of / the patriarchs' split, the Numbers 14 'ap-/pear' split, and the bare 513 repeat cue. That needs word-level reading, and none of the rejected_f3_comparison images were in this scope. I don't treat them as fixed.",
    "I didn't compute the PDF SHA-256 myself. The value above is copied from scope.json, and only the Read tool was used.",
    "Column orientation (Hebrew left, English right) is consistent across pages 241-400. The provided guideline excerpt doesn't say which side is intended, so I can't certify orientation against a specification.",
    "The new installment boundary, the recitation continuity across it and the concluding colophon are outside pages 241-400 and weren't reviewed in this batch.",
    "To settle B06-1 through B06-3, I recommend full 144 dpi renders of pages 256, 262, 264, 265, 281, 288, 289, 325, 358-361, 364, 366, 368, 370, 373, 374, 376, 377, 379, 380, 382, 383, 385 and 397, plus before images if any exist.",
    "This review doesn't approve any other PDF or HTML artifact, and no visual approval was inferred from machine QA."
  ]
}

ASSIGNED BATCH 7 SHA 4c17052c77e59604df3cb0089f6f7da9ea44d6276d74a9f31f6eb894dffb8ca1
{
  "status": "incomplete",
  "findings": [
    {
      "id": "F8-B07-01",
      "severity": "blocking-for-approval",
      "pdf_pages": "518-541",
      "issue": "This batch contains no full-page 144 dpi renders of the changed/new pages, so the required word-level checks cannot be done.",
      "evidence": "scope.json lists only contact sheets: contact-changed_new-01 for 518-537 and -02 for 538-541. Without full pages I cannot check whether any of the four rejected-F3 faults still appear: the 13 Attributes English 'great in / kindness' split across wrong Hebrew rows; the Zekhor 'covenant of / the patriarchs' split; the Numbers 14 'ap-/pear' split across a row gap; and the bare 513 repeat cue without a readable label. Linked Hebrew titles, bilingual small-print directions and the recitation continuity at the 517/518 installment boundary are also unreadable at contact-sheet scale. I have not assumed these are fixed."
    },
    {
      "id": "F8-B07-02",
      "severity": "needs-verification",
      "pdf_pages": "540-541",
      "issue": "The last page, 541, appears to hold only two short note-like lines on an otherwise empty page.",
      "evidence": "On contact-changed_new-02, page 541 shows two small text lines at about mid-height and nothing else. These may be source or footnote text continued from the colophon on 540, which could make it an orphaned tail page. Whether this is intended (for example, notes to the colophon) or a stray overflow can only be decided from a full-page view. No before image was supplied, so I cannot say whether this is new."
    },
    {
      "id": "F8-B07-03",
      "severity": "needs-verification",
      "pdf_pages": "405, 423, 434, 481, 494, 518, 521, 524",
      "issue": "There are red and cyan highlighted marks inside the text area.",
      "evidence": "Small red boxes or highlights are visible at contact scale on these pages, and 481 also has a cyan-red label bar. They may be intentional link or annotation styling, such as linked Hebrew titles or page references, or they may be warning/overflow markers. They cannot be identified at this scale. 518, 521 and 524 fall in the changed range."
    }
  ],
  "limits": [
    "All eight assigned images and the guidelines file were read with Read. No assigned image was unreadable or left out.",
    "All images are contact sheets. Per the instructions they were judged only for flow, columns and page ends, not word-level typography.",
    "No before images were supplied, so I cannot tell new regressions from the unchanged prior layout for any concern.",
    "No rejected_f3_comparison images were assigned in this batch, so I made no comparison with them and reused no prior approval.",
    "The PDF sha256 is copied from scope.json. I did not compute it, because only Read was allowed.",
    "Machine-QA results were not used as evidence of visual approval.",
    "This review does not approve any other PDF or HTML artifacts or profiles."
  ]
}

INDEPENDENT decodedRGB baseline equality evidence /tmp/yk-day/next_s660/pdf_parallel_visual_review_final_f8/prefix_pixel_equivalence.json SHA 4cdbbfded543a6af1f61c01eff4873402f8abd5189c05fc191ffc3d6e54fdbc0
{
  "status": "PASS",
  "method": "Independent PIL decoded RGB pixel comparison, all517prefix pages",
  "current_pdf_sha256": "44272c8e33c3b68b0a4686bc1d389e7bcad07c6fb80e49eaaf82162b54bb5cd5",
  "baseline": {
    "path": "/tmp/yk-day/next_s602/final_presentation_final2/exports/documentary_parallel/book.pdf",
    "sha256": "4ebab0457c72e44d9625f52a6baebad9a08b63ac686e0ad1bb3b353ad718fef9",
    "pages": 521
  },
  "pages_equal": [
    1,
    2,
    3,
    4,
    5,
    6,
    7,
    8,
    9,
    10,
    11,
    12,
    13,
    14,
    15,
    16,
    17,
    18,
    19,
    20,
    21,
    22,
    23,
    24,
    25,
    26,
    27,
    28,
    29,
    30,
    31,
    32,
    33,
    34,
    35,
    36,
    37,
    38,
    39,
    40,
    41,
    42,
    43,
    44,
    45,
    46,
    47,
    48,
    49,
    50,
    51,
    52,
    53,
    54,
    55,
    56,
    57,
    58,
    59,
    60,
    61,
    62,
    63,
    64,
    65,
    66,
    67,
    68,
    69,
    70,
    71,
    72,
    73,
    74,
    75,
    76,
    77,
    78,
    79,
    80,
    81,
    82,
    83,
    84,
    85,
    86,
    87,
    88,
    89,
    90,
    91,
    92,
    93,
    94,
    95,
    96,
    97,
    98,
    99,
    100,
    101,
    102,
    103,
    104,
    105,
    106,
    107,
    108,
    109,
    110,
    111,
    112,
    113,
    114,
    115,
    116,
    117,
    118,
    119,
    120,
    121,
    122,
    123,
    124,
    125,
    126,
    127,
    128,
    129,
    130,
    131,
    132,
    133,
    134,
    135,
    136,
    137,
    138,
    139,
    140,
    141,
    142,
    143,
    144,
    145,
    146,
    147,
    148,
    149,
    150,
    151,
    152,
    153,
    154,
    155,
    156,
    157,
    158,
    159,
    160,
    161,
    162,
    163,
    164,
    165,
    166,
    167,
    168,
    169,
    170,
    171,
    172,
    173,
    174,
    175,
    176,
    177,
    178,
    179,
    180,
    181,
    182,
    183,
    184,
    185,
    186,
    187,
    188,
    189,
    190,
    191,
    192,
    193,
    194,
    195,
    196,
    197,
    198,
    199,
    200,
    201,
    202,
    203,
    204,
    205,
    206,
    207,
    208,
    209,
    210,
    211,
    212,
    213,
    214,
    215,
    216,
    217,
    218,
    219,
    220,
    221,
    222,
    223,
    224,
    225,
    226,
    227,
    228,
    229,
    230,
    231,
    232,
    233,
    234,
    235,
    236,
    237,
    238,
    239,
    240,
    241,
    242,
    243,
    244,
    245,
    246,
    247,
    248,
    249,
    250,
    251,
    252,
    253,
    254,
    255,
    256,
    257,
    258,
    259,
    260,
    261,
    262,
    263,
    264,
    265,
    266,
    267,
    268,
    269,
    270,
    271,
    272,
    273,
    274,
    275,
    276,
    277,
    278,
    279,
    280,
    281,
    282,
    283,
    284,
    285,
    286,
    287,
    288,
    289,
    290,
    291,
    292,
    293,
    294,
    295,
    296,
    297,
    298,
    299,
    300,
    301,
    302,
    303,
    304,
    305,
    306,
    307,
    308,
    309,
    310,
    311,
    312,
    313,
    314,
    315,
    316,
    317,
    318,
    319,
    320,
    321,
    322,
    323,
    324,
    325,
    326,
    327,
    328,
    329,
    330,
    331,
    332,
    333,
    334,
    335,
    336,
    337,
    338,
    339,
    340,
    341,
    342,
    343,
    344,
    345,
    346,
    347,
    348,
    349,
    350,
    351,
    352,
    353,
    354,
    355,
    356,
    357,
    358,
    359,
    360,
    361,
    362,
    363,
    364,
    365,
    366,
    367,
    368,
    369,
    370,
    371,
    372,
    373,
    374,
    375,
    376,
    377,
    378,
    379,
    380,
    381,
    382,
    383,
    384,
    385,
    386,
    387,
    388,
    389,
    390,
    391,
    392,
    393,
    394,
    395,
    396,
    397,
    398,
    399,
    400,
    401,
    402,
    403,
    404,
    405,
    406,
    407,
    408,
    409,
    410,
    411,
    412,
    413,
    414,
    415,
    416,
    417,
    418,
    419,
    420,
    421,
    422,
    423,
    424,
    425,
    426,
    427,
    428,
    429,
    430,
    431,
    432,
    433,
    434,
    435,
    436,
    437,
    438,
    439,
    440,
    441,
    442,
    443,
    444,
    445,
    446,
    447,
    448,
    449,
    450,
    451,
    452,
    453,
    454,
    455,
    456,
    457,
    458,
    459,
    460,
    461,
    462,
    463,
    464,
    465,
    466,
    467,
    468,
    469,
    470,
    471,
    472,
    473,
    474,
    475,
    476,
    477,
    478,
    479,
    480,
    481,
    482,
    483,
    484,
    485,
    486,
    487,
    488,
    489,
    490,
    491,
    492,
    493,
    494,
    495,
    496,
    497,
    498,
    499,
    500,
    501,
    502,
    503,
    504,
    505,
    506,
    507,
    508,
    509,
    510,
    511,
    512,
    513,
    514,
    515,
    516,
    517
  ],
  "machine_qa_sha256": "2129640a20c157de08a5d81b6c414191b240bc6466ef287a0fb69b697256e506"
}


NATIVE ACTUAL GoTo and repaired-row independent inspection /tmp/yk-day/next_s660/pdf_parallel_visual_review_final_f8/link_review.json SHA 6f70ca134529f66e39b1985aab58b0aab8f66eb91cd36bd823e733fc6e986713
{
  "status": "PASS_NATIVE_FINAL_PDF_LINKS_AND_OLD_BLOCKERS",
  "pdf_sha256": "44272c8e33c3b68b0a4686bc1d389e7bcad07c6fb80e49eaaf82162b54bb5cd5",
  "machine_qa_sha256": "2129640a20c157de08a5d81b6c414191b240bc6466ef287a0fb69b697256e506",
  "method": "Actual PDF GoTo dictionaries/named destinations via pypdf; fresh144dpi complete source and destination page inspection via native view_image. No claim of viewer click automation.",
  "links": [
    {
      "source_pdf_page": 521,
      "rect": [
        228.902,
        381.249,
        286.776,
        392.478
      ],
      "destination": "section*.57",
      "target_pdf_page": 521,
      "target_xy": [
        "110.161",
        "510.701"
      ],
      "label": "זכור ברית וכו׳",
      "visual_landing": "Opening complete Zekhor Berit stanza on521; named cue itself visible, no bare page numeral",
      "status": "PASS"
    },
    {
      "source_pdf_page": 524,
      "rect": [
        164.543,
        679.484,
        224.172,
        692.371
      ],
      "destination": "section*.58",
      "target_pdf_page": 524,
      "target_xy": [
        "73.441",
        "647.949"
      ],
      "label": "אנא תבא לפניך",
      "visual_landing": "Opening Ana Tavo on524, Hebrew link in English direction readable RTL",
      "status": "PASS"
    },
    {
      "source_pdf_page": 524,
      "rect": [
        481.359,
        215.845,
        500.173,
        227.088
      ],
      "destination": "section*.47",
      "target_pdf_page": 404,
      "target_xy": [
        "73.441",
        "230.259"
      ],
      "label": "396",
      "visual_landing": "Duchan/Vetearev instruction on404 printed396",
      "status": "PASS"
    },
    {
      "source_pdf_page": 533,
      "rect": [
        498.308,
        261.929,
        539.556,
        274.812
      ],
      "destination": "section*.29",
      "target_pdf_page": 243,
      "target_xy": [
        "285.702",
        "447.046"
      ],
      "label": "קדיש שלם",
      "visual_landing": "Full Kaddish opening and Titqabbal on243",
      "status": "PASS"
    },
    {
      "source_pdf_page": 533,
      "rect": [
        472.39,
        261.929,
        494.156,
        274.812
      ],
      "destination": "section*.60",
      "target_pdf_page": 534,
      "target_xy": [
        "73.441",
        "425.708"
      ],
      "label": "עלינו",
      "visual_landing": "Actual Aleinu paragraph on534",
      "status": "PASS"
    },
    {
      "source_pdf_page": 533,
      "rect": [
        426.799,
        261.929,
        468.237,
        274.812
      ],
      "destination": "section*.63",
      "target_pdf_page": 536,
      "target_xy": [
        "73.441",
        "551.698"
      ],
      "label": "קדיש יתום",
      "visual_landing": "Kaddish heading and full text on536",
      "status": "PASS"
    },
    {
      "source_pdf_page": 533,
      "rect": [
        380.168,
        245.583,
        404.634,
        258.536
      ],
      "destination": "section*.60",
      "target_pdf_page": 534,
      "target_xy": [
        "73.441",
        "425.708"
      ],
      "label": "עלינו (Saturday direction)",
      "visual_landing": "Actual Aleinu paragraph on534, one occurrence in source order",
      "status": "PASS"
    },
    {
      "source_pdf_page": 536,
      "rect": [
        423.979,
        417.441,
        502.835,
        427.988
      ],
      "destination": "section*.64",
      "target_pdf_page": 536,
      "target_xy": [
        "73.441",
        "415.71"
      ],
      "label": "יהא שלמא רבא וכו׳",
      "visual_landing": "Complete Yehe Shelama paragraph after rabbinic insertion on536",
      "status": "PASS"
    }
  ],
  "old_f3_blockers": [
    {
      "page": 519,
      "status": "CLOSED",
      "evidence": "Attributes English through kindness/truth/purifies stays in matching HE Attributes row; next Therefore forgive matches וסלחת."
    },
    {
      "page": 521,
      "status": "CLOSED",
      "evidence": "covenant of the patriarchs within one English row opposite זכר לנו, distinct from following וזכרתי."
    },
    {
      "page": 528,
      "status": "CLOSED",
      "evidence": "ap-/pear is normal adjacent line hyphenation within same Num14 paragraph; no row gap or unrelated text intervenes."
    },
    {
      "page": 521,
      "status": "CLOSED",
      "evidence": "Readable זכור ברית וכו׳ link replaces former bare513; actual target opening Zekhor paragraph."
    }
  ],
  "native_viewed_images": [
    {
      "path": "/tmp/yk-day/next_s660/pdf_parallel_visual_review_final_f8/target243.png",
      "sha256": "519a3f100094687f7b735f4bd72796026c950c43444401a2e3821601bbac7abe"
    },
    {
      "path": "/tmp/yk-day/next_s660/pdf_parallel_visual_review_final_f8/target404.png",
      "sha256": "9599d4a342565ba1740f0daefa5580d26949a2b662c6cdd26149ed072cedf5ba"
    },
    {
      "path": "/tmp/yk-day/next_s660/final_presentation_v8/qa/pdf/documentary_parallel/full/page-0519.png",
      "sha256": "080b3905c6d9858f2e9af6d4cd6a81e1757fb99487dc660fae39730817e9ee5b"
    },
    {
      "path": "/tmp/yk-day/next_s660/final_presentation_v8/qa/pdf/documentary_parallel/full/page-0521.png",
      "sha256": "23ac57b3de15a73af2ac6e8acfae4bd63a50a2c0338229398571c53f85307586"
    },
    {
      "path": "/tmp/yk-day/next_s660/final_presentation_v8/qa/pdf/documentary_parallel/full/page-0524.png",
      "sha256": "4ee1ef72e2cdc0e9dab21fa5b5557427f60aacac1030d12c5e4b0de691a2ca5e"
    },
    {
      "path": "/tmp/yk-day/next_s660/final_presentation_v8/qa/pdf/documentary_parallel/full/page-0528.png",
      "sha256": "467e8460093462f995b7a8413d965868826885f40ff48df085a6a7f6b8ca965d"
    },
    {
      "path": "/tmp/yk-day/next_s660/final_presentation_v8/qa/pdf/documentary_parallel/full/page-0533.png",
      "sha256": "fd2ebe0526c0fb2702323bf3cdf50f2bda30373c8581cc6352722ea66594f993"
    },
    {
      "path": "/tmp/yk-day/next_s660/final_presentation_v8/qa/pdf/documentary_parallel/full/page-0534.png",
      "sha256": "f2b9c7d01290a9dfeed99b1b7dcc80ab8d3877b7d08ee41f553e8f56c5bc6d0a"
    },
    {
      "path": "/tmp/yk-day/next_s660/final_presentation_v8/qa/pdf/documentary_parallel/full/page-0536.png",
      "sha256": "56650b282ee062ef31e9f530eafbb72a96ce9ef5ba9197d4a24e13fcefddeff6"
    }
  ],
  "blockers": []
}

Return a bounded judgment resolving ONLY prior contact findings B06-1..3 and F8-B07-01..03, with actual fullpage confirmation of541 and repairedF3 faults. All517oldpages were independently decoded-pixel EXACT baseline; identify inherited styling limits separately, not as newly introduced failure. The5 known preexisting out-of-page red annotation rectangles281376377383385 remain inherited limitations. Page325 also exactlymatchesacceptedbaseline; red/cyanlinkborders are global existing styling. Contacts are overview, never tinyword-proof. Fullpages provided here allow direct judgment of repaired faults and sparse541; other fullpages are reviewed bytheir assignedbatch. If concern actually persists identifyit specifically. Do not demand allotherbatchesimages inyour ownscope. No source/word/editorialchanges permitted.
