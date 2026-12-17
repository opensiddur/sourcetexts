**Verdict: approved.** I read all 60 images in the manifest and the browser report. The visual check shows the full body, the three ritual directions, the opening-title citations and the יתיר א׳ note in place. I found nothing that blocks release. One mobile glyph gap in Jonah 2:4 still needs a closer look before release (finding F1).

```json
{
  "status": "approved",
  "scope": "Complete Leviticus 18 and Jonah 1–4 excerpt only: Hebrew-only and parallel PDF, desktop (1280) and mobile (390) HTML. Not a review of the whole volume, the code or the architecture.",
  "image_reads": {
    "total": 60,
    "pdf_documentary_hebrew": ["-1", "-2", "-3", "-4", "-5", "-6", "-7"],
    "pdf_documentary_parallel": ["-01", "-02", "-03", "-04", "-05", "-06", "-07", "-08", "-09", "-10", "-11", "-12", "-13"],
    "html_hebrew_1280": ["lev1", "lev6", "lev20", "lev30", "jonah1", "naki", "jonah2", "jonah3", "jonah4", "ending"],
    "html_hebrew_390": ["lev1", "lev6", "lev20", "lev30", "jonah1", "naki", "jonah2", "jonah3", "jonah4", "ending"],
    "html_parallel_1280": ["lev1", "lev6", "lev20", "lev30", "jonah1", "naki", "jonah2", "jonah3", "jonah4", "ending"],
    "html_parallel_390": ["lev1", "lev6", "lev20", "lev30", "jonah1", "naki", "jonah2", "jonah3", "jonah4", "ending"],
    "other_reads": ["manifest.json", "cdp_capture_report.json"]
  },
  "observed_visual_evidence": {
    "body_coverage": "Counted verse by verse in both PDFs. Leviticus 18:1–30 is complete: Hebrew PDF p.1 has 18:1–26 and p.2 has 18:27–30. Jonah 1:1–16, 2:1–11, 3:1–10 and 4:1–11 are complete. The parallel PDF (pages 1–9) has every verse in both columns with no gaps or duplicates. Desktop HTML for both variants and mobile Hebrew HTML are fully covered by overlapping frames.",
    "ritual_directions": "All three Hebrew Leviticus directions appear in all six renditions: 'ע\"כ כהן.' after 18:5, 'ע\"כ לוי; ולשלישי קוראים לאמר הפטרה וקורא:' after 18:21, and '(אין אומרים קדיש.)' after 18:30. They run inline in the Hebrew-only outputs, in brown in the HTML. In the parallel outputs they are full-width and Hebrew-only, with no English equivalent invented. This matches the stated policy.",
    "title_citations": "Each language has one citation, attached to its first words. Hebrew PDF: note 1 'ויקרא י\"ח.' on וַיְדַבֵּר and note 2 'ספר יונה הנביא.' on וַיְהִי. Parallel PDF: note 1 in Hebrew and note 2 'Leviticus Ch. 18.' on 'The'; note 3 in Hebrew and note 4 'The Book of Jonah.' on 'And'. There are no duplicates. The HTML note markers sit in the same places.",
    "yatir_note": "The Hebrew note 'יתיר א׳.' is attached to נָקִיא in Jonah 1:14: note 3 in the Hebrew PDF, note 5 in the parallel PDF, and the same marker in all four HTML variants. The English 1:14 has no note marker in any rendition.",
    "language_columns": "Parallel PDF has Hebrew on the left and English on the right, rows aligned, consistent with primary_first. The English subtitles 'Leviticus 18' and 'Jonah' sit under the Hebrew headings. Desktop HTML rows align (vertical positions match per verse). Mobile HTML interleaves each Hebrew verse with its English.",
    "page_source_links": "The ↗ margin links appear at 18:1, 18:18, Jonah 1:1, 1:7, 1:16, 3:3, 4:2 and 4:11. They are in matching positions in the Hebrew and English columns of the parallel PDF and in every HTML variant. The 4:2 link sits on an inner line in the parallel outputs, which fits a source page break inside the verse.",
    "wrapping_bidi": "Hebrew stays right-to-left in every frame, with sof pasuq at the left end of the line and no reversed English, no lines cut off and no overlapping text. Verses that wrap are aligned correctly in the PDFs and the mobile HTML.",
    "page_boundaries": "The only split verse is the English of Leviticus 18:9, which continues from parallel p.1 to p.2 while its Hebrew row finishes on p.1. That is acceptable for this row model. Back matter (Metadata, Legal, Contributors, Sources and the genizah notice) is complete in both PDFs."
  },
  "machine_qa_evidence_not_independently_verified": [
    "The browser report has 40 entries, all visibility 'visible', overflow false and missingLinks empty. Those flags describe each targeted verse element, not the whole page.",
    "The document height changed during capture: parallel 390 went from 10818 to 13757, and parallel 1280 from 6061 to 5363 and then 5327. Layout was probably not settled (font or lazy loading) when the earlier frames were taken.",
    "Schema validity of the 12 source XML files was not visually checkable. I am taking it as stated."
  ],
  "findings": [
    {
      "id": "F1",
      "severity": "verify_before_release",
      "evidence": "observed, low confidence",
      "where": "documentary_parallel_390_cdp_naki.png (bottom) and documentary_parallel_390_cdp_jonah2.png, Hebrew of Jonah 2:4",
      "detail": "There appear to be gaps inside words, roughly 'יַמִּ ים' and 'יְסֹבְבֵנִ י', at the accent positions. The same verse looks intact in the Hebrew-only 390 HTML and in the PDFs. This could be justification in the mobile parallel Hebrew column spreading out a combining-mark cluster, or it could just be the low capture resolution. A zoomed (2x DPR) capture of that line would settle it."
    },
    {
      "id": "F2",
      "severity": "minor",
      "evidence": "observed",
      "where": "All HTML parallel frames, especially at 390",
      "detail": "Hebrew in the parallel HTML looks noticeably smaller than the English beside it, so the vowel points and accents are hard to read on mobile. The Hebrew-only HTML is a little better but still small at 1280."
    },
    {
      "id": "F3",
      "severity": "minor",
      "evidence": "observed",
      "where": "Hebrew PDF p.2 and parallel PDF p.4",
      "detail": "The running header says 'יונה' while the page opens with Leviticus 18:27–30 (or 18:29–30). It appears to take the last heading on the page instead of the first. This is a known convention, but it can confuse readers."
    },
    {
      "id": "F4",
      "severity": "note",
      "evidence": "observed",
      "where": "HTML colophon in all four variants",
      "detail": "The book title prints as 'Complete Scripture ownership review'. That looks like a review-build title; confirm it is intended. The colophon also includes the pyluach and calendar boilerplate."
    },
    {
      "id": "F5",
      "severity": "note",
      "evidence": "observed",
      "where": "Desktop parallel HTML",
      "detail": "The HTML puts Hebrew on the right and English on the left, the reverse of the PDF. The 'Jonah' and 'יונה' headings are also offset vertically by about 25px. This is not a defect under the stated PDF policy; it is listed so the policy explicitly covers the HTML too."
    },
    {
      "id": "F6",
      "severity": "note_out_of_scope",
      "evidence": "machine text plus visual",
      "where": "Jonah 1:1 and 1:14, and some other Jonah verses",
      "detail": "The browser text shows an ASCII ':' instead of sof pasuq '׃' at the end of Jonah 1:1. Some verses, including 1:14, have vowels but no cantillation. These look like features of the source transcription, not rendering problems."
    }
  ],
  "limits": [
    "The mobile parallel (390) frames do not cover every verse continuously. These verses were not seen in any mobile parallel frame: Leviticus 18:12–19 and 18:27–29, Jonah 1:7–13, 2:8–11, 3:8–10 and 4:7–10. They were seen in the PDFs and the other HTML variants.",
    "No HTML frame shows the opening heading 'ויקרא יח' or 'Leviticus 18' (the first capture is scrolled to y≥315), and none shows the note text for the HTML footnote markers. HTML note text and placement were checked only through the markers and the PDF.",
    "Images were read at their captured resolution with no zoom, so judgments about vowel points and accents are approximate (see F1).",
    "The PDFs, HTML and DOM were not opened directly, and links were not clicked. Link integrity comes only from the machine report."
  ]
}
```
