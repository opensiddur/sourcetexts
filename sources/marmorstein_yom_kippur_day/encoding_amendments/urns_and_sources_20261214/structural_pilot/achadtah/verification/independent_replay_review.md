# Final v4 replay/activation-data review — approved

Historical v2/v3 reviews remain unchanged. This approval covers exact replay/data readiness; independent core and presentation approvals remain separate. No production promotion was performed.

- Both complete passes succeed: 3,024 schema-bound cold hits + 56 fresh validations each, 0 failures, 0 postimage differences, 7 protected files byte-equal and 24,286 corpus XMLs checked.
- Independently rehashed all 59,169 execution inputs: 0 differences. Current core, adapter, build and both test files match the recorded run hashes.
- Independently reran the final synthetic suite: 21 tests and 29 subtests pass.
- Rechecked all 3,031 book XML files: exactly 4 reviewed row-preserving-v3 images differ from active P; all other 3,027 are byte-identical. The ledger only appends those 4 images and retains the same 3,024 managed paths. No stale v2 image is added.
- The current schema-bound cold receipt, full linked-project enumeration, original transaction preimages and unchanged private registry proposal remain bound. No recipe/witness/preimage guard was bypassed.
- The actual live source has no optional factoring manifest; without one the hook remains a no-op.

Activation of these exact images/manifests is data-ready subject to the separately owned core/presentation gates. This review does not issue those approvals.
