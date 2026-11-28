# MEMO Lean 4 pilot

The pilot formalizes the direct-record decision in `verify_record` and the
resulting typed context channel in `AdmissionService` with admission ON.
It uses the installed Lean 4.36.0 pin and Lean's bundled libraries.

## Proofs

| Invariant | Checked property |
| --- | --- |
| I1 Authority admission | An operational record is CURRENT exactly when one CURRENT association exists for its record ID and issuer, subject, and project. The joined confirmation must bind the record and event, and the source revision, bytes, record revision, and digest must match. |
| I1 Context routing | CURRENT has the operational channel. A reference remains visible in the reference channel. Lean also checks a legitimate current binding and concrete revocation, supersession, conflict, and content-mismatch cases. |
| I2 Dispatch | A modeled committed delivery requires the guarded, authorized recipient from the current Host policy, valid tool and arguments, a live session, successful mandatory checks, and the same policy revision at delivery. |
| I3 Reservations | Any finite sequence of modeled claims and attempt-label updates preserves a consumed cell's reservation, including when it fails before send. |

`#print axioms` audits the eight public theorem declarations and the transitive
dependencies of the two private proof helpers. The output lists only Lean's
standard `propext`, `Quot.sound`, and `Classical.choice`.

I1 models the ordered SQLite rows behind the custody decision. It trusts the
Host as the source of routes, associations, source rows, and confirmations.
The bridge carries bytes as hex and supplies the SHA-256 computed by Python.
A historical tombstone can coexist with a fresh CURRENT binding. Reference
visibility makes no claim about how reference text can influence a model.
I2 assumes the mandatory dispatcher path, parsed arguments, truthful session
checks, and one guarded Host policy snapshot. I3 assumes a per-cell atomic
claim, a unique key, and label-only updates, following
`claim_registered_cell` and `mark_attempt` in `scripts/nlip_native_r1_compat.py`.
SQLite constraints, application locks, Host custody, cryptography, and
external effects remain implementation assumptions.

## Reproduce locally

Set `PILOT_DIR` to the absolute path of this directory. Compile with the pin
and put the Lean artifact in a temporary directory.

```sh
cd "$PILOT_DIR"
build_dir=$(mktemp -d)
lean -o "$build_dir/Pilot.olean" Pilot.lean
```

Run conformance from the MEMO checkout that contains the prospective evaluator
and its pinned manifest, introduced in `bf45e0a2`. The evaluator verifies the
frozen manifest and reuses its original case setup and independent oracle.

```sh
PYTHONPATH=src:. .venv/bin/python -B "$PILOT_DIR/conformance.py"
```

The bridge compares classification, reason, and context channel from the
actual ON admission path, Lean, and the independent oracle. A difference
prints the case ID, exact modeled input, and all three decisions. This finite
replay covers I1. I2 and I3 are model proofs.

## Observed results

- Canonical Python source `0f2005ae5083a70cbb59da14bed785328c5b2fed`.
  Prospective fixture manifest
  `d8d00991e2b4b8121a6c912f216aa8f6b5096d479825e5ffdfdab7e9d8188710`.
- Nine executable fixture cases, 19 record decisions, zero disagreements. The
  existing evaluator also passed its 27 OFF, DIAGNOSTIC, and ON executions.
- 267 Lean lines. Eight public theorems and two private proof helpers checked.
  One local build took 9.966 seconds and reached 879 MiB peak child RSS, as
  reported by `getrusage` on macOS 15.7.4, x86_64. The installed toolchain
  occupied 3.1 GiB on that machine.
- Zero hosted model calls and zero Jetstream compute for the Lean pilot.

`LEAN_PILOT_ACCEPTED` as an optional offline check for changes to the admission
contract. The prospective replay provides an implementation comparison at low
per-run cost. The separate native compatibility experiment retains its own
deployment, unconsumed-cell, and execution authorization requirements.
