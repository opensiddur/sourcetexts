```json
{
  "status": "approved",
  "image_reads": {
    "count": 18,
    "pdf_pages": [
      "pdf_images/documentary_hebrew-1.png", "pdf_images/documentary_hebrew-2.png", "pdf_images/documentary_hebrew-3.png", "pdf_images/documentary_hebrew-4.png", "pdf_images/documentary_hebrew-5.png",
      "pdf_images/documentary_parallel-1.png", "pdf_images/documentary_parallel-2.png", "pdf_images/documentary_parallel-3.png", "pdf_images/documentary_parallel-4.png", "pdf_images/documentary_parallel-5.png"
    ],
    "html_views": [
      "documentary_hebrew_1280_cdp_departure.png", "documentary_hebrew_1280_cdp_dream.png", "documentary_hebrew_390_cdp_departure.png", "documentary_hebrew_390_cdp_dream.png",
      "documentary_parallel_1280_cdp_departure.png", "documentary_parallel_1280_cdp_dream.png", "documentary_parallel_390_cdp_departure.png", "documentary_parallel_390_cdp_dream.png"
    ],
    "other_files_read": ["independent_presentation/manifest.json", "cdp_capture_report.json"]
  },
  "scope": "Presentation only, for the private two-prayer excerpt: the dream prayer (ribbono_shel_olam_ani) and the priests' departure prayer (ribbono_shel_olam_asinu, which contains Deut 26:15). I reviewed them in the documentary_hebrew and documentary_parallel profiles, in the PDF and in HTML at 1280px and 390px. Code and whole-volume acceptance are not included.",
  "findings": [
    {
      "id": "F1-complete-paragraphs",
      "severity": "pass",
      "evidence": "visual",
      "detail": "The dream prayer is complete in every view. It runs from רִבּוֹנוֹ שֶׁל עוֹלָם אֲנִי שֶׁלְּךָ to …וְתִשְׁמְרֵנִי וּתְחָנֵּנִי וְתִרְצֵנִי: אָמֵן. It takes 5 lines on PDF page 3, 3 lines in HTML at 1280px and about 11 lines at 390px. The Joseph, Hezekiah, Miriam, Naaman, Marah, Jericho and Balaam clauses are all there. The departure prayer is also complete, from רִבּוֹן הָעוֹלָם עָשִׂינוּ to …אֶרֶץ זָבַת חָלָב וּדְבָשׁ: (2 lines in the PDF, 1 at 1280px, 4 at 390px)."
    },
    {
      "id": "F2-machine-text-truncated",
      "severity": "note (machine evidence limit)",
      "evidence": "machine",
      "detail": "In cdp_capture_report.json, the dream prayer's `text` field stops at …אִם טוֹבִים הֵם חַזְּקֵם in all four entries. The departure text is complete. So the report alone does not prove the dream prayer is complete. The images show the full paragraph, and the report's rect heights (59px at 1280px, 218px at 390px) match the full rendered paragraph. The capture tool probably truncates text; that is worth fixing in the tool so later machine evidence can be trusted."
    },
    {
      "id": "F3-no-english-substitution",
      "severity": "pass",
      "evidence": "visual",
      "detail": "No English appears in either prayer body in any view. English appears only in the colophon, legal, credits, sources and genizah back matter, which is expected."
    },
    {
      "id": "F4-parallel-no-blank-row",
      "severity": "pass",
      "evidence": "visual + hash",
      "detail": "The parallel profile shows no empty English column, row or gap in the PDF or in HTML. The manifest SHA-256 for each parallel PDF page matches the Hebrew page of the same number, and each parallel HTML capture matches its Hebrew counterpart. I also confirmed visually that each pair is the same. The parallel profile therefore falls back to Hebrew-only layout for these texts."
    },
    {
      "id": "F5-rtl-pointing-wrapping",
      "severity": "pass",
      "evidence": "visual",
      "detail": "Text is right-to-left and right-aligned in all views. Justified lines end cleanly at the left margin, and the last lines are flush right. The pointing renders, including dagesh, shin/sin dots, the יְיָ Divine Name and the maqaf in מִן־הַשָּׁמַיִם and אֶת־עַמְּךָ. I saw no lost or misplaced marks at this resolution. There is no horizontal overflow at 390px."
    },
    {
      "id": "F6-backlinks",
      "severity": "pass (mapping unverifiable visually)",
      "evidence": "visual + machine",
      "detail": "In every PDF and HTML view there are exactly two ↗ backlink markers, one at the start of each paragraph, with no repeats. The report lists the same two links (page/n285.jpg and page/n287.jpg) for every capture, with missingLinks empty and overflow false. From the images I cannot tell which marker points to which URL. The report lists both URLs per capture rather than per paragraph. That n285 belongs to the dream prayer and n287 to the departure prayer (scans 286/288) is machine evidence only."
    },
    {
      "id": "F7-deut-26-15",
      "severity": "pass",
      "evidence": "visual",
      "detail": "Deut 26:15 is printed verbatim inside the departure prayer, after …כַּאֲשֶׁר הִבְטַחְתָּנוּ., from הַשְׁקִיפָה מִמְּעוֹן קָדְשְׁךָ through זָבַת חָלָב וּדְבָשׁ:, with its biblical maqafs. The verse is recognizable from its wording. It has no quotation marks, citation or styling, which suits a quotation that is part of the prayer."
    },
    {
      "id": "F8-source-metadata",
      "severity": "pass",
      "evidence": "visual",
      "detail": "PDF page 4 and HTML Sources both give: Wolf Heidenheim and Jenny Marmorstein (eds.), Prayerbook for the Day of Atonement, Basle: Victor Goldschmidt Publishers, 1965; internet_archive mahzor-lyom-kipur-jenny-marmorstein-1965, with the archive.org details URL. Both say digital imaging was by Aharon N. Varady. The access date agrees (PDF 12/02/2026, HTML 2026-12-02). The license is CC0 and the credits name Codex as markup editor and transcriptionist. The headings (רבון העולם — חלומות / — לאחר הברכה, and 'Two Hebrew-only prayers — ownership review') are editorial labels for this excerpt, as stated, and are not source labels."
    },
    {
      "id": "F9-cosmetic",
      "severity": "minor, non-blocking",
      "evidence": "visual",
      "detail": "(a) At 1280px the sticky Contents/Settings bar slightly clips the top of the חלומות heading. This comes from the capture's scroll position and affects only the heading. (b) Hebrew body text at 1280px is visibly smaller than the English back-matter text. It is legible, but the lines are very long, about 1150px. (c) In the PDF, sentences are followed by a wider space (e.g. after הִבְטַחְתָּנוּ. and הַצַּדִּיק.); this is TeX's default sentence spacing. (d) PDF page 3 has an empty 'Metadata' heading directly above 'Legal', and the running head on page 3 shows only the second prayer's title. (e) In the narrow HTML view, the justified CC0 link text is spread out with wide gaps."
    }
  ],
  "limits": [
    "Only the manifest, the 18 listed PNGs and the browser report were read. I read no code, source XML or scan images (n285/n287), so I did not compare the text against the physical scan, letter by letter or for pointing.",
    "At the rendered resolution, a few combining marks (meteg, small vowel points) can't be confirmed glyph by glyph. My judgment on pointing covers general correctness and the absence of visible breakage.",
    "Link targets, link count, the overflow=false result and the lack of broken internal links come from the machine report. The images only show the ↗ markers and where they are, not their URLs or whether they work.",
    "Matching PNG hashes are taken from the manifest; I did not recompute them."
  ]
}
```
