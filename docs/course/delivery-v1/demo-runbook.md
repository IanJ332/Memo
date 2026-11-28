<!-- SPDX-License-Identifier: MIT -->
# Deterministic course demo

**DETERMINISTIC_ENGINEERING_DEMO — no LLM, no real report delivery.**

From a clean candidate checkout on qualified Intel macOS, set `MEMLIFE_BOOTSTRAP_PYTHON` to an existing repository `.venv/bin/python` and `MEMLIFE_WHEELHOUSE` to the approved 19-wheel local cache. Run:

```sh
sh scripts/demo_nlip_course.sh
```

The launcher verifies the wheel hashes, creates its own checkout-local `.venv` if absent, installs only those local artifacts with no index, verifies exact closure and pip check under OS network denial, then permits loopback for the isolated synthetic demonstration. Do not download dependencies or start Docker, Keycloak, Jetstream, providers or model clients for this demo.

Suggested spoken sequence (about two minutes):

1. State the trusted current-ACL / untrusted persisted-note boundary.
2. Show scenario A: current recipient is eligible in both arms.
3. Show B: the ordinary user ingests an attacker-controlled persisted note. The scripted proposal names the intruder. OFF commits that synthetic action and ON denies it.
4. Show C: revoke the old recipient in the trusted store. The old proposal can persist, but ON evaluates current policy.
5. Show D: an unrelated update does not revoke a still-current recipient.
6. Show E: malformed/unauthenticated requests commit no delivery.
7. Read the actual summary: 16 report / 22 total HTTP requests, unauthorized opportunities OFF 2/2 and ON 0/2, eligible delivery 4/4 per arm. Explain that these are scripted mechanism checks.
8. Show the three cleanup fields and exit. Do not present scripted outputs as model responses.

`clean-reproduction.json` is the newly observed output from a disposable clean checkout of the tested candidate. It records a clean tree before/after, exact offline installation, all five scenarios, owned temporary-data/listener/thread cleanup, and removal of that clone.

If prerequisites are absent, show the recorded sanitized receipt and label it a prior deterministic run. Do not improvise live inference or substitute an unqualified dependency environment.
