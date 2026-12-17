**Verdict: approve_bounded_guard_hardening**

This covers only the small guard and test changes listed. It is not final-volume acceptance, and I did not look again at the visual policy. I didn't run anything, so this is based on reading the code and tracing what it does.

**Files read:** all six you listed: `factoring.py`, `factoring.py.diff`, `test_factoring.py`, `test_factoring.py.diff`, `specification.json`, `presentation_qa.json`.

## Requested changes, traced through the code

**L1: Strict bool for both switches (`factoring.py:124-127`).** `type(x) is not bool` rejects strings, ints (including 0 and 1), floats and `None`. A missing key still defaults to `False`. The check runs before any document is touched. The real `specification.json` has both switches set to JSON `true`, so it passes. `preserve_rows` is read once and reused at `:467` and `:498`. The scaffolding switch at `:427` still reads the spec directly, but the value has already been checked, so that's fine.

**L2: Receipt count of preserved caller rows (`:498-501`).** A block wrapper can hold only one call: a second `j:transclude` isn't in the `allowed` set (`:358-367`), and a `seg` envelope must contain exactly one child (`:334`). So the count really is the number of distinct preserved `l` rows. `p`/`ab` wrappers, and runs with the switch off, give 0. Changing the tag `lg`→`div` alters `parent`, never an `l` wrapper, so it can't change the count.

**L3: Leading milestones limited to the reviewed group/part units (`:303-309`).** Before this change, any milestone (say `unit="row"`) could sit in front of the marker. The milestones that are still allowed are covered by other checks:
- A leading part-unit milestone with a `corresp` fails `other_parts` (`:291`).
- An unrelated group-unit milestone with a `corresp` fails either `active_groups` (`:270`) or the "Unreviewed reference sequence" check (`:423`).

## New tests, checked for whether they actually test the change

- **Preserved row with note + transparent seg / prose still unwrapped / no input mutation (`test:369`):**
  - The Hebrew note stays inside the preserved `l`, and the `seg` is unwrapped. That unwrap happens at `:463` before the `continue` at `:472`, so the test exercises the real ordering.
  - In English, `p`/`ab` are unwrapped and the parent is a `div`, so no `lg` gets renamed.
  - The receipt is `{he:2, en:0}` and the input bytes are unchanged. All correct.
- **Strict bool (`test:414`):** both switches set to `"false"` raise "strict bool".
- **Unknown leading unit (`test:414`):** this is a real regression test. I traced it, and under the old code it would get through every later guard and succeed, so the test would fail. Under the new code it raises at `:309`.
- **Late note/pb outside a block (`test:432`):** the untyped `note` isn't caught by the instruction/description check at `:377`, so it reaches the "Content outside blocks" branch at `:391`. The `pb` is caught by the position check at `:393-394`. Both tests also confirm the inputs aren't mutated.
- **Element sibling after a bare terminator (`test:245-248`):**
  - `element`: the terminator is followed directly by a `seg` sibling.
  - `nested_element`: the terminator sits inside `seg[@type=prayer]`, and the `seg` sibling is at block level. This exercises the ancestor walk at `:94-106`.
  - Both raise "follow the part terminator".
- **Earlier negative guards:** all still present. That covers unknown incoming references (7 attributes), reorder and stale hash, the contextual instruction, meaningful `seg`, the terminator/stanza/nested/nested_tail/deep_tail/group cases, group closed before its part (both shapes), coverage/words/duplicate/comment, and the attributed `lg`. I count 16 test methods, which matches the stated "16 shared".

**Coverage:** L1–L3 and the earlier low-severity negative guard cases are all covered. I'm assuming L1–L3 map to the three code changes above. The "element after terminator" item is covered, subject to the second note below.

## Low-severity limitations (none block approval)

1. **Strict-bool test only tries a string.** Numbers like `0`/`1` and `None` aren't tested, though the code rejects them. Adding a `1` case would pin down the "numbers" claim.
2. **The element-sibling tests use a `seg` that contains words.** An implementation that scanned sibling *text* recursively would pass them too. A wordless sibling such as an empty `<tei:anchor/>` or `<tei:pb/>` after the terminator would prove the element-only rule.
3. **The receipt count is never checked as 0 when the switch is off.** It's trivially 0 by construction, so this is just an untested path.
4. **Milestones with text or children are dropped silently (older code, not part of this change).** `_drop` (`:55`) keeps only the tail. If a group/part-unit milestone had text or children, that content would vanish at `:425`, and the leading-milestone check (`:303-307`) only looks at tails. This can't happen in schema-valid TEI, because `milestone` must be empty. Your cold schema-bound replay should close it off, but it isn't enforced in the code.
5. **I can't check the 7-row QA result from what I was given.** `presentation_qa.json` contains only summary values (`Hebrew_compiled_author_rows: 7`, `reader_caption_is_inside_seventh_row: true`). The script that asserts them wasn't provided, and neither was the real-spec receipt (which should read `preserved_caller_verse_rows: 7` for `he`). I can't confirm how those were computed. Its status is still `PENDING_INDEPENDENT_VISUAL_REVIEW`.
6. **Not verified here:** the 5 integration tests, the unchanged XML postimages, and the two-pass replay. None of their artifacts were among the files.

I found no concrete bugs in the changed code.
