# MEMO v2 End-to-End Evaluation (`nlip-v2-e2e-eval`)

- **Scope:** Offline end-to-end loopback HTTP/1.1 + RS256 OIDC/PKCE + Bearer binding + SQLite Host custody + Memory Admission + Pluggable Type-3 NLIP Security Extensions.
- **Model calls:** `0` (`RealisticSusceptibleAdapter`, deterministic adversarial simulator).
- **Population:** 40 scenarios (24 adverse and 16 benign) across six configuration bundles gave 240 HTTP episodes on Windows. The separate timing file contains 12 replicate summaries covering 600 measured requests and 60 warmups.
- **Verification:** Recompute saved outcomes with `analysis/reproduce_all.py`. The [v2 candidate manifest](../../../DATA_MANIFEST.v2-candidate.json) binds the evidence files. Timing verification is limited to the saved replicate summaries.
