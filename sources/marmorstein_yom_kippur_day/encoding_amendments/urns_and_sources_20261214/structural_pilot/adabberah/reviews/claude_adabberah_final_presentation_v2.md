**Verdict: APPROVE_BOUNDED_ADABBERAH_PDF_HTML**

This covers only the PDF and HTML presentation of the Adabberah excerpt. It does not approve the whole volume, the Name-title policy, or any other URN work. I re-read no source text.

## Files read (all 28)
- `claude_adabberah_final_presentation_v2/input_manifest.json`
- `adabberah_preview_v9_review/png/hebrew-1` through `hebrew-6.png` (6 pages)
- `adabberah_preview_v9_review/png/parallel-01` through `parallel-11.png` (11 pages)
- `documentary_{hebrew,parallel}_cdp_{opening,middle,ending}.png` (6 browser captures)
- `presentation_qa.json`, `cdp_capture_report.json`
- `adabberah_caption_orphans_diagnosis_v1/review.json`, `adabberah_metadata_bounds_review_v1/review.json`

## Findings

**Speaker captions, Hebrew-only PDF:** captions sit at the start of each line, so they can't be stranded. Page 3 has 10 ח׳/קו״ח groups and page 4 has 7. That gives 17 ח׳ + 17 קו״ח = 34 captions. Page 3 ends at קו״ח מַצְדִּיקֵי and page 4 starts at ח׳ שֶׁקֶר, a clean break.

**Speaker captions, parallel PDF:** I checked every page break.
- **Page 3 → 4:** the page ends on the "וּסְגוֹר / Close their exit" row, and page 4 opens with קו״ח above הֲרוֹס.
- **Page 5 → 6** (V8 orphan 1, stanza 16): page 5 ends on the עֲנִיתָנִי row, and page 6 opens with קו״ח above וְעַתָּה מוֹשִׁיעִי. **Fixed.**
- **Page 6 → 7:** page 6 ends on the ח׳ שֶׁקֶר row, and page 7 opens with the תָּבוֹא row. That row has no caption, which is correct.
- **Page 7 → 8** (V8 orphan 2, stanza 27): page 7 ends on קו״ח לַבְּנֵם, and page 8 opens with ח׳ above יֶחְפְּרוּ. **Fixed.**
- **Page 8 → 9** (V8 orphan 3, stanza 33): page 8 ends on קו״ח מִזֶּה, and page 9 opens with ח׳ above קָדוֹשׁ כְּבוֹא. **Fixed.**

Supporting evidence: parallel-05 to parallel-09 have the same SHA-256 hashes as the diagnosis's causal-probe images (`tagged-page5`–`9`). So the shared exporter fix reproduces the probe's page layout exactly.

**Stanza/translation pairing:** in every row on pages 3–9, each Hebrew stanza sits beside its English paragraph. On page 4, the English for the ח׳ כֻּלָּנוּ row runs over the page ("in righ-" / "teousness…"). The Hebrew half finishes on page 4, and pairing resumes correctly on page 5. This is the column layout working normally, not a caption orphan. It doesn't block approval.

**Clipped or overlapping marks:** none in any PDF page. Vowel points, superscript footnote markers and margin arrows are all clear.

**Footnote 1:** appears once in each PDF, at the end of stanza 1 (Hebrew-only page 3, parallel page 3), with its text once at the page foot. Both HTML captures also show the marker once after stanza 1. Footnote 2, the editorial asterisk note, appears once with its marker on the expected page in both PDFs.

**Source-margin arrows** match `presentation_qa.json` exactly:
- **Hebrew-only PDF:** 3 arrows on page 3 (stanza 1, הֲרַמּוֹתִי, נַפְשִׁי) and 1 on page 4 (וְאֶחְיֶה). That is 4, each URL used once.
- **Parallel PDF:** pages 3, 5 and 7 each have 2 arrows, one per column. Page 3 also has 2 more at the הֲרַמּוֹתִי row, for 8 in total, each URL used once.
- **HTML:** the arrows appear at the same lines.

**Sources:** present in the Hebrew-only PDF (page 5), the parallel PDF (page 10), and both HTML ending captures (Heidenheim/Marmorstein 1965, archive.org link). The V8 bibliography gap is fixed.

**HTML captures:** all 6 are real rendered pages, none blank. Each is 1000 px tall. The scroll positions match the report:
- **Hebrew-only:** scroll 0, 743 and 1067. 1067 is the bottom, since the page is 2067 px tall.
- **Parallel:** scroll 0, 2070 and 3747. 3747 is the bottom, since the page is 4747 px tall.

The stanza_17 and stanza_34 targets appear where the report says. Text in the opening, middle and ending sections reads correctly, and nothing is clipped beyond the expected overlap under the sticky header.

## Minor issues (none block approval)
1. **Parallel page height changed between captures.** It was 5214 px at the opening capture and 4747 px at the middle and ending captures. The page reflowed after the first capture, possibly from late font or image loading or a scrollbar width change. The opening render still looks right, so this doesn't change the verdict.
2. **One parallel HTML anchor is empty.** `stanza_34` in parallel HTML points to an empty 7 px element, while the Hebrew-only HTML anchor holds text. This is cosmetic and only affects where the capture lands.
3. **The parallel HTML captures don't cover the whole page.** They miss roughly 1000–2070 px and 3070–3747 px, so the נַפְשִׁי arrow row isn't visible in HTML. The PDF covers that content. If full HTML coverage is needed, two more captures at those scroll positions would close it.
4. **Empty "Metadata" heading.** In both PDFs, a "Metadata" heading is followed directly by "Legal" with no body text. This looks like the existing back-matter layout and is outside this review's scope.
