# Heidenheim–Marmorstein: Rosh ha-Shanah, second day (1965)

Archive item: `mahzor-lyom-sheni-shel-rosh-hashanah-day-two-jenny-marmorstein-1965`.
Source record: <https://opensiddur.org/?p=69124> (CC0; arranged by Wolf Heidenheim,
translated by Jenny Marmorstein; imaging/document preparation by Aharon N. Varady).

All **385** physical scan pages are inventoried. Scan numbers are one-based;
Archive leaves are zero-based. Printed labels and facing-language relationships
remain unverified until supported by image evidence in `page_corrections.json`.
Regenerate `pages.json` through the processor importer, rather than editing it.

`ia/ocr/` contains machine candidates, not accepted transcription.

`readings.json` is the live source of scans 82–312, as day one's `readings.json` is
of day one. It uses the same unit schema and holds what were those batches'
`production_recipe.json` files: the units in book order, their corrections, the
module conventions, the `services` the assembly stage arranges with their
`service_rubrics`, and each batch's own review metadata under `history`. The
`batches/` directories keep the review evidence. Acceptance records that pinned a
batch's production recipe now pin `readings.json`.

It also holds the 47 evening excerpt units (scans 5–24) that were the
`batches/maariv_s5_s24/*_units.json` and `*_ranges.json` recipes of the retired
`draft_prayers` stage: they come first, in the evening sequence's order, under the
`excerpt_witness` module convention, with each recipe's review metadata under
`history.<recipe>`. Records in `batches/maariv_s5_s24/` and `independent/` that
pinned a recipe at its last hash now pin `readings.json`; pins of older recipe
versions are history and still name the deleted files.

`primary_opening_s1_s4.json` records the independent primary opening reading;
its uncertainties are explicit. `independent/opening_s1_s12/` holds the blind
second-reader prompt and raw response. `progress.json` records current coverage;
no scan is accepted merely because its metadata, OCR or image has been downloaded.
Images are cached outside Git in `output/marmorstein_rosh_hashanah_2/pages/`.

Preserve the day-one evidence separately. Both volumes belong to the existing
Hebrew/English edition projects. Day-two entry points must not overwrite the
accepted day-one indexes or witnesses. Follow processor
`specs/MARMORSTEIN_ROSH_HASHANAH_2.md` and `specs/SCAN_DIGITIZATION_INSTRUCTIONS.md`.

Current acceptance: **4/385 complete scans**, front matter1–4. All12 batch gates are closed or independently marked not applicable; see `batches/front_matter_s1_s4/acceptance.json`. The next batch starts at scan5. Original readings and preliminary-review limitations remain preserved as historical evidence.
