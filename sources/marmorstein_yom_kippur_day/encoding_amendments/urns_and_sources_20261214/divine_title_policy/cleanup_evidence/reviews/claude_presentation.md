**Verdict: APPROVE_BOUNDED_TITLE_CLEANUP_PDF_HTML**

This approval covers only how the Adabberah excerpt looks in the PDF and HTML. It is not a review of all 143 files, not acceptance of the whole volume, and not a new reading of the source.

## What I read
- `input_manifest.json`, `presentation_qa.json`, `cdp_capture_report.json`, `compiled_preview_comparison.json`.
- `data_review.json`: only lines 1–1077 of 3499 (the summary, the noted policy gap, and about the first 35 file entries).
- All 17 PDF page images: `hebrew-1`…`hebrew-6` and `parallel-01`…`parallel-11`.
- All 6 browser captures: Hebrew and parallel, each at opening, middle and ending.

I didn't recompute the manifest hashes, since I couldn't use the shell. The manifest lists the same hash for `hebrew-1`/`parallel-01` and for `hebrew-2`/`parallel-02`. That fits what's on those pages: the same front matter and a blank page.

## Checks
- **Speaker labels and page breaks:** No label (ח׳ or קו״ח) is left alone at the bottom of a page in either PDF. Each page that continues a section starts with its label (parallel PDF pages 4, 6 and 8). The Hebrew PDF pages 3–4 run all the way through to stanza 34 and the closing קו״ח line.
- **Bilingual rows:** In the parallel PDF, every Hebrew row I checked sits next to its matching English row, from stanza 1 through "O God and King, enthroned…". The browser captures show the same pairing.
- **Footnotes:** Note 1 (ע״ס א״ב…) and note 2 (the asterisk after רטפושי) each appear on the same page as their marker: Hebrew PDF page 3, and parallel PDF pages 3 and 5.
- **Hebrew vowels, right-to-left and clipping:** The vowel points look intact, right-to-left alignment is correct, and I saw no text cut off in any image.
- **Source links in the margin:** Hebrew has 3 on PDF page 3 and 1 on page 4. Parallel has 2 pairs on page 3, 1 pair on page 5 and 1 pair on page 7. These match the page numbers in `presentation_qa.json` (4 and 8 links, each counted once).
- **Sources section:** Present in both PDFs (Hebrew page 5, parallel page 10) and in both HTML endings, with the archive.org link.
- **Machine comparison:** All 4 compiled outputs have identical text, and their XML matches once the name markers are removed. Name-marker counts: Hebrew 18→18, parallel 40→38.
- **New layout problems:** I saw none. However, I had no images from the earlier accepted V9 build, so I couldn't compare side by side. This conclusion leans on the machine comparison above.

## Findings that don't block approval
1. **Parallel PDF pages 4→5:** The English row "…in righ-/teousness" is split across the page break, while its Hebrew is complete on page 4. The text itself is unchanged from V9, so this is most likely old behaviour, not something this change caused.
2. **Parallel browser ending capture:** The capture's target, `stanza_34`, measured as an empty element (no text, 7.3 px tall). The screenshot still shows the closing rows correctly.
3. **Parallel browser page height:** The recorded page height was 5214 at the opening capture but 4747 at the middle and ending captures. The opening capture was probably taken before the page finished laying out, though the opening image looks fine.
4. **Sticky header in the middle and ending captures:** The bar at the top partly covers the first line, and in the parallel ending it hides the ח׳ label. This is just where the page was scrolled, not a layout fault.

## Limitations
- **I couldn't tell which two English name markers were removed.** None of my inputs name them, and the rendering doesn't show the markers. Some English phrases in this excerpt read as forms of address: "and now, my helper", "O our hope", "Our law giver, respond", "O Gracious One", "the Holy One". If either removed marker is one of these, it would break your policy. The likeliest pair is "judge" and "law giver" in "the Lord is our judge, the Lord is our law giver", which are descriptive and fine to unmark, but I'm inferring that, not confirming it.
- **Footnote text in the HTML:** The captures show the footnote markers but never the footnote text. I couldn't confirm how the notes display in the browser (pop-up or otherwise).
- **Out of scope:** I didn't check the source images, didn't click the archive.org links, and didn't look at any of the other 142 affected files.
- **Separate policy gap:** `data_review.json` itself records one in `minchah_repetition_al_tavo_574.xml`: אָבִינוּ in "אבינו אתה" is still marked while the matching words are unmarked. It falls outside this patch, but it is still open.
