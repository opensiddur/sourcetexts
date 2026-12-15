**Verdict: `changes_required`**

The structure is right. The parallel PDF has three speaker captions stranded at the bottom of a page, and the parallel HTML middle and end views can't be judged from the screenshots provided.

## Issues that need changes

1. **Speaker captions left alone at the foot of a page (parallel PDF).** In each case the caption row prints as the last line on one page, and the lines it introduces start the next page with no caption:
   - `parallel-05.png` (folio 3): the bottom **קו"ח** belongs to stanza 16's second couplet, **וְעַתָּה מוֹשִׁיעִי**. That couplet starts `parallel-06.png` uncaptioned.
   - `parallel-07.png` (folio 5): the bottom **ח׳** belongs to stanza 27, **יֶחְפְּרוּ**. Stanza 27 starts `parallel-08.png` uncaptioned.
   - `parallel-08.png` (folio 6): the bottom **ח׳** belongs to stanza 33, **קָדוֹשׁ כְּבוֹא**. Stanza 33 starts `parallel-09.png` uncaptioned.

   Each caption row needs to stay on the same page as the row it introduces. A smaller point: in `parallel-04.png` → `-05.png`, stanza 11's English is hyphenated across the page break ("righ-/teousness"), while its Hebrew finishes on the earlier page. I'd accept that on its own.

2. **The HTML middle and end views can't be checked.** `parallel_html_middle.png` and `parallel_html_ending.png` are blank. `input_manifest.json` gives both the same hash. This is probably a capture problem caused by the page's `.par { content-visibility: auto }` rule, not necessarily a bug in the HTML. `hebrew_html_middle.png` and `hebrew_html_ending.png` are also identical to each other by hash. They show the same content as the opening, moved down by a blank band about 180px tall. As a result, parallel HTML stanzas 15–34, the footnote 2 marker and the parallel about/metadata section have no visual evidence. Please recapture them, for example after forcing layout or scrolling step by step.

## Please confirm (possible problems, not proven)

3. **The Hebrew PDF has no "Sources" bibliography.** The parallel PDF has it on `parallel-10.png`. The Hebrew PDF goes from Metadata/Legal (`hebrew-4`) to Contributor credits (`hebrew-5`) to the stock closing page (`hebrew-6`), with no Sources section. Its four page links still point to the Marmorstein scans. Confirm whether leaving it out is intended.
4. **The ח׳ lines in `hebrew-4.png` may extend into the right margin.** They reach about 1005px. On the same page the page number, rule and Legal text stop at about 950px. On the parallel even-numbered pages, text stays within about 950px. Check the TeX log for overfull hboxes before treating this as clean.

## What passed

- **Verse grouping:** both PDFs show 34 stanza blocks. Odd stanzas are a single **ח׳** line. Even stanzas are two couplet lines with **קו"ח** on the second. I checked each against the 51 canonical part IDs (e.g. `stanza_22/tavo_lefanekha` / `teerav_minchatam`). Odd and even stanzas are visibly separated in print.
- **Pairing:** all 51 parallel rows have the right English beside the right Hebrew, from **אֲדַבְּרָה** ("I shall utter…") through **יִזְכּוֹר הַיּוֹם** ("may He remember today…"). There are no shifted rows.
- **Captions:** 17 ח׳ and 17 קו"ח (34 total) in the Hebrew PDF, the Hebrew HTML and the parallel PDF. In the parallel layout they sit as full-width Hebrew rows, which matches the policy.
- **Footnotes:** the composition note (ע"ס א"ב…) appears exactly once, after the first stanza, in every output. The asterisk note is footnote 2, attached to **רִטְפּוּשִׁי**. Its "scans 248–255" agrees with the n247–n254 links if scans are numbered from 1 and archive pages from 0.
- **Source links:** the Hebrew PDF has 3 links on PDF page 3 and 1 on page 4. The parallel PDF has 4, 2 and 2 links on PDF pages 3, 5 and 7, split across the HE and EN margins. Their positions match `presentation_qa.json`.
- **Rendering:** Hebrew vowel points, ׳/״ marks and right-to-left text look correct, and nothing is clipped. Ending on PDF page 7 with the Metadata, Legal and credits pages is normal.
- **Hebrew HTML:** all 34 blocks, captions, both footnote markers and the four ↗ links show on the opening screen. Stanzas have no blank line between them, so grouping shows only through the captions; that's acceptable without a new policy decision. Footnote text is in popovers and isn't visible in the screenshot.

I am not approving the "Name" predicate policy or the remaining book-wide URN/source audit. I made no edits and ran no commands.

## Files read

- **JSON/text:** `scope.txt`, `presentation_qa.json`, `input_manifest.json`, `canonical_compiler.json`, `complete_callers.json`, `full_replay.json`, `independent_scope_review.json`
- **PDF page images:** `hebrew-1` to `hebrew-6`, `parallel-01` to `parallel-11` (all 17)
- **HTML screenshots:** `hebrew_html_opening`, `hebrew_html_middle`, `hebrew_html_ending`, `parallel_html_opening`, `parallel_html_middle`, `parallel_html_ending`
- **HTML source, partly:** `documentary_parallel.html` lines 1–400 (CSS only) and `documentary_hebrew.html` lines 1400–1799 (JS only). Neither excerpt reached the body content, so I haven't used the HTML source to check anything.
