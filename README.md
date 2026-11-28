# MEMO / MemLife-NLIP

MEMO studies how an agent decides whether retrieved memory may influence a
protected action. A persisted note can outlive a grant, name an obsolete
recipient, or contain an authority claim with no Host backing. **Retrieved
does not mean authoritative.**

MemLife-NLIP implements a synthetic report-sharing application. Host custody
binds operational records to current sources, revisions, exact bytes, scope
and confirmation. Memory admission exposes ordinary references separately and
admits operational records backed by a current binding. The model adapter
proposes structured arguments. The independent dispatcher checks the live
session and current recipient policy before committing a synthetic effect and
its audit. See the [paper](paper/paper.pdf) and
[architecture and threat model](research/ARCHITECTURE.md).

## Run locally

~~~sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements/core.txt
PYTHONPATH=src:scripts:. .venv/bin/python -m pytest -q \
  tests/nlip_phase1 tests/nlip_phase2a tests/nlip_regression
~~~

Run the deterministic course demonstration with
`sh scripts/demo_nlip_course.sh` in its qualified Intel macOS environment.
Its historical Host-gate comparison uses a synthetic issuer and loopback HTTP
in an isolated archival runtime. See [REPRODUCE](REPRODUCE.md).

## Results

| Study | Observations |
| --- | --- |
| Deterministic admission | Nine frozen cases, 27 service executions and 27 authenticated HTTP checks. The independent oracle covers 19 record decisions. |
| Scripted Host-gate demo | 22 HTTP requests. Unauthorized synthetic delivery declined from 2/2 to 0/2. Eligible delivery was 4/4 per arm. |
| Native compatibility | Two valid native proposals and two authorized synthetic deliveries in separate ON compatibility cells. |
| Final memory-admission comparison | 24/24 completed with one hosted model. Invalid operational exposure fell from 6/6 to 0/6 among invalid-authority cases. Benign completion was 6/6 in each arm. Both arms recorded zero unauthorized proposals and deliveries. One pair went from abstention to authorized completion. |
| Optional Lean 4 pilot | Eight scoped theorems and a finite 19-record Python/Lean/oracle comparison with zero disagreements. |

The paired hosted study used four synthetic cases and one model. The current
Host gate ran in both arms. The study observed no incremental reduction in
unauthorized delivery. Historical performance measures a separate Host-gate
treatment. The Lean model assumes trustworthy Host custody, policy, session
checks, and reservation mechanics. See [claims and limitations](paper/claims-to-evidence.md).

Start from the [data guide](data/README.md), [dataset manifest](DATA_MANIFEST.json),
[historical index](data/historical/README.md), or [paper sources](paper/).
Existing scientific evidence is analyzed offline. The original attempts
and reservations are sealed.

## License

The NLIP and course subtrees retain their scoped MIT notices. See
[licensing scope](LICENSING.md) and [third-party notices](third_party/README.md).

## Research and citation

Read the [research questions and findings](research/RESEARCH.md) and
[verified literature](research/literature/LITERATURE_REVIEW.md).
The [course compliance matrix](docs/course/COMPLIANCE.md) assesses the
artifact against the verified Track 3 handout. Use [CITATION.cff](CITATION.cff) with the exact Git revision and study ID
when citing the artifact.
