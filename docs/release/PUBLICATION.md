# Academic publication review

The release is held for the file-level decision in [LICENSING](../../LICENSING.md).
The [inventory](LICENSE_INVENTORY.csv) and [proposed MIT text](ROOT_MIT_LICENSE.proposed)
separate existing third-party rights from the listed project materials.
Publication also requires explicit approval for the exact commit. The
[previous source identities](PROVENANCE.md) and
[publication dispositions](../../data/historical/PUBLICATION_DERIVATIVES.json)
provide the audit trail.

All 99 carried-forward privacy flags were classified. Seventy-nine required
path or infrastructure generalization. Twenty were retained as examples,
standard platform ranges, or false positives. A targeted follow-up found
12 other files with the same infrastructure identifiers and generalized
those too. Four affected historical artifact files have distinct derivative
paths. The archived originals and frozen scientific hashes remain available
through their provenance records.

A high-confidence credential-pattern scan of the existing public main
ancestry found no matching private-key body, provider token or JWT literal.
Already public Git history still contains the original infrastructure
metadata. The proposed publication preserves that ancestry. Any historical
remediation requires a separate owner-approved decision.

The target is [IanJ332/Memo](https://github.com/IanJ332/Memo) main. Publish
only the reviewed `release/memo-final-v1-public` commit after verifying the
remote base and the exact approved SHA. Open a PR, obtain final owner
acceptance, and tag the verified merge commit as `v1.0.0`. The approval
package records the exact commands outside the release tree.
