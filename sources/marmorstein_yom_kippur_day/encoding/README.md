# Encoding decisions of the retired build

The importer no longer reads these files. They were the authoring inputs of the
daytime build (its section builders and amendment passes), retired in #416:
the volume is now written from `readings.json` (the `modules` stage) and from
`assembly.json` with `assembly/` (the `assembly` stage), both read once from the
files this build wrote. They stay as the record of how those files were made.

These files were authoring inputs to the daytime importer. Historical reading and
review evidence remains under `batches/` and `encoding_amendments/`; the importer
does not inspect approval statuses, review hashes, archived XML or expected
postimages. A correction does not require changing a historical receipt.

The current transcription for each later batch is `resolved.json`. The early
morning and Pesuqei batches keep their separate layout and current transcription
in `encoding_recipe.json`; the four final batches, beginning with
`musaf_close_minchah_s486_s541`, also use `encoding_recipe.json` and have no
required `resolved.json` copy. Each renderer and its collision checks use the
same authoritative file. Old duplicate recipe content and approval files are
not alternative sources of words.

- `managed_outputs.json` explicitly lists generated XML files. Unlisted files,
  including the expanded maḥzor's other volumes, are dependencies and remain
  unchanged. The build captures current destination bytes and checks for
  concurrent edits before publishing its staged output.
- `identity_sources.json` selects association attributes that are not quotation
  provenance. Genuine quotations, adaptations, and Bible sources cannot be
  removed by that operation.
- `scripture_ownership.json` selects redundant self-attributions only where
  existing, explicit canonical Bible scopes cover the complete selected text.
- The caption files identify reusable instruction labels, corrections and
  punctuation callers. The `caption` key retains the label's letters and
  numbers while allowing pointing, case and punctuation changes. Changing the
  actual speakers or actions requires a new explicit encoding decision.
- `structural_references.json` supplies structural spelling mappings; it does
  not infer text identities or alter prayer words.
- `canonical_factors.json` supplies semantic work, stanza and prayer-part
  contracts. It does not turn paragraphs, pages or alignment rows into canonical
  parts. Ownership, incoming references, notes, conditions and complete ranges
  are checked before any generated files are published.

Metadata XPaths refer to a structural view in which `j:divineName` wrappers are
transparent. They are documentary metadata selectors, not alignment identities.
The selector must resolve uniquely and its expected source, role or canonical
owner must still match. The importer preserves the actual current tree's Name
wrappers, children, text and tails. Canonical milestone correspondences provide
alignment independently of these selectors and the physical layout.

Review records separately bind the files and exports that were inspected. They
remain evidence, including superseded readings and failed attempts; they are
never refreshed merely to make a build succeed.

`scripture_factors.json` defines complete biblical witnesses and their occurrence
spines after the source amendments. The extent comes from the current canonical
Bible corpus; wording, paragraphs, page transitions and intrinsic apparatus come
from this edition. Source-title citations remain at their individual occurrences.
Subordinate layout aliases retire only after incoming-reference checks across
the current corpus. These are live semantic authoring bindings, not review gates.

`composition_factors.json` uses the same shared semantic factoring contracts for
compositions that must be extracted after source, caption and quotation amendments.
It preserves genuine embedded quotations and untranslated witnesses; it neither
changes the earlier current-source recipe nor depends on historical review files.
