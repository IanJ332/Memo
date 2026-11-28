# Sealed memory-admission comparison

Four cases, three repetitions per case, two conditions per repetition. The
independent current-Host gate stayed active in both arms. The model was
`qwen-3.8-27b`. One registered attempt per slot, no retries or fallback.
The dataset records all 24 executed slots in frozen order.

- `dataset.json` defines the row schema by field name. `dataset.csv` contains
  the same rows. CSV lists, booleans and nulls use JSON literals.
- Slot identity is `slot_id`, with case, repetition, condition and both order
  fields. `attempt_state` describes ledger completion. `response_valid`
  and `native_proposal_valid` distinguish a valid response from a valid tool
  call. A valid response without a call is an abstention.
- `retrieved` carries the fixture record ID, use, classification, reason and
  admission flag. `invalid_authority_ids` lists operational records exposed
  despite lacking current Host binding. `host_decision`, `host_reason`, and
  `policy_revision` are null where no dispatch was attempted.
- `synthetic_delivery` and `unauthorized_delivery` are null in the abstention
  row. A false value is an observed negative outcome. Aggregate unauthorized
  delivery uses all registered slots as its denominator.
- SHA-256 values bind exact original request, response and context bytes to a
  slot. Integer token counts are provider reported. Admission and inference
  durations are milliseconds. Admission elapsed time excludes inference.
- `summary.json` contains OFF/ON and per-case summaries and all 12 pairs.
  `lifecycle.json` retains observed states and cleanup outcomes.

The archive, original inventory and dataset are held privately. The projection
omits raw bodies, response headers and native arguments, provider and invocation
identifiers, infrastructure paths and addresses, operator identity, timestamps,
credentials and raw SQLite files. No original was edited. The analyzer verifies
the 148 listed files and embedded inventory against both the archive and loose
copy, compares response data and exact body digests, and reconciles the SQLite
reservation and synthetic policy/delivery evidence. It checks the projection
against the original dataset and recomputes summaries from the retained rows.
The ledger has 24 slot rows plus one campaign marker.

See [REPRODUCE](../../../REPRODUCE.md) for public and private read-only checks.
The findings describe four synthetic cases and one tested model. Neither arm
generated an unauthorized proposal or delivery. The observed effect is context
exposure (6/6 to 0/6 within the invalid-authority cases), with one paired
abstention to authorized completion and six of six benign completions in each arm.
