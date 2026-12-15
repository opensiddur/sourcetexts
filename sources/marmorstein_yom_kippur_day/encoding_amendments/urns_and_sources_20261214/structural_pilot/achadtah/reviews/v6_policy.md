**Status: `approve_bounded_code_and_pilot_presentation_under_documented_policy`**

This approves only the code delta and the Achadtah pilot presentation. It is not acceptance of the final volume.

I read the files only. I didn't run, hash or render anything, and I didn't take any instructions from the sources.

## Files read
- **Images:** `actual_pre_amendment_parallel.png`, `final_parallel.png`, `final_parallel_html.png`.
- **In full:** `previous_review.txt`, `actual_baseline_comparison.json`, `actual_settings.yaml`, `caller_before.xml`, `caller_after.xml`, `independent_policy_review.json`, `independent_replay_review.json`, `full_replay.json`, `private_registry_check.json`.
- **In part:** `exporter_README.md` lines 430–519 (parallel texts and the start of typography). I read no other part of it.

## M1: what the evidence shows

**1. The column order follows the documented setting; the amendment didn't cause it.**
- `actual_settings.yaml:34-36` has no `column_order`, so the default `primary_first` applies.
- `exporter_README.md:476-479` says `primary_first` puts the primary stream on the left page or column, and `primary_last` swaps it.
- So Hebrew on the left in the PDF is the documented behavior, not a bug in this change.
- The HTML puts Hebrew on the right. That difference between PDF and HTML already existed and is a project-wide setting question.

**2. The top captions are unchanged from the accepted baseline.**
- The difference bbox starts at y=949. Everything above it is pixel-identical, including "סוגרים הארון. ע״ס א״ת ב״ש." sitting over the English column. I checked this by eye in both PNGs.
- The two caption `note`s at `caller_before.xml:5-6` and `caller_after.xml:5-6` are identical, and so is the ח׳ note at line 43. The only XML changes are the seven transclude targets and the removed `seg` at lines 44–46.
- So the amendment added nothing to the ownership or attachment of these notes.

**3. The ח׳ row is a real visual change, and it is an improvement, not a regression.**
- **Before:** the final row was broken.
  - The Hebrew couplet ran across the full width, with ח׳ inline at its start.
  - The English came out as one full-width line in reversed character order ("stnavres yhT rebmemer…").
  - The last pair wasn't paired at all.
- **After:**
  - ח׳ is its own full-width line, right-aligned (`exporter_README.md:472-474`: a block with text on one side only is set at full width between column blocks).
  - Row 7 is correctly paired in both columns.
  - The English reads correctly, and the source links are in their expected places (Hebrew rows 1 and 6, English rows 1 and 7).
- So the baseline you could call "correct" for ח׳ was itself a defect. You can't regress from it.
- ח׳ now gets the same treatment that the accepted top captions already had.

**4. My own view on the policy.** I'm not just accepting the earlier ruling.
- All three notes are service context: an action (closing the ark), a description of the acrostic, and the reader label. None is a prayer word or an English translation.
- They apply to the following *row* (the passage both columns render), not to a physical column. The `xml:lang="he"` marks the language of the rubric, not which column owns it.
- A right-aligned full-width Hebrew line is typographically normal and stands apart from the English paragraph.
- In the HTML (`final_parallel_html.png`) the same structure lands over the Hebrew, which shows the compiled attachment is the same in both formats. Only the physical column order differs.
- One thing still bothers me a little: ח׳ printed right above "remember Thy precious son" invites a quick wrong reading. But the cause is the global order setting combined with a generic rule for one-sided blocks. Neither is in the scope of an identity amendment.
- Fixing it here would mean reversing the columns globally, inventing English captions or moving source notes. Any of those is a larger and riskier change that nobody has asked for.

**Disposition:** M1 is downgraded from a blocker to a **recorded Low design note** about existing exporter policy. It isn't a new defect. Keeping the policy is safe for this amendment's scope.
- Possible later work, each with its own review: a project decision on `column_order: primary_last` for this right-bound book, or a generic rule that aligns one-sided rubric rows to their language's column.

## Corrections to earlier records
- `independent_policy_review.json:49` mentions an earlier report that the old and new parallel pixels were identical. That claim was wrong. `actual_baseline_comparison.json` shows `PIXEL_DIFFERENCE`, and the difference is confined to the final row.
- The policy review's `parallel-3.png` hash (`8d466dd…`) matches the comparison's `after_png_sha256`. So both reviews looked at the same candidate image. I'm relying on that hash binding without having checked it myself.

## Supporting evidence I relied on but didn't verify
- The full two-pass replay passed twice: 3024 cold-validated hits, 56 fresh validations, 0 failures, 0 postimage differences, 24,286 corpus files, 0 drift (`full_replay.json`, `independent_replay_review.json`).
- The private registry check reports PASS (8 added, 22 removed), but the change isn't installed.

## Remaining gates
Accepting M1 under the documented policy doesn't close any of these:
1. Tests L1–L3 (fixtures for preserved row + note + `seg`, and for `p`/`ab`; a row-count assertion; a strict-bool flag recorded in the receipt), plus the earlier L1–L4 and the L4 nested-`l` design note. All still open.
2. Installing the registry change, then running `urn_registry --check` (including `kind: "couplet"`) and `validate_urn_references` against the installed state.
3. The production hook, plus activating the manifest, ledger and data, which hasn't been done.
4. The audit of role-URN and speaker-caption collisions. Duplicate `urn:x-opensiddur:instruction:role/reader` ids can change where compiled captions appear to come from.
5. The project-level `column_order` decision and alignment of one-sided rubrics, if the owner wants either.
6. Review of the final full volume: layout, links and sources. **The final book remains pending.**
