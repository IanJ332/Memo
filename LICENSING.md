# Publication licensing inventory

[LICENSE_INVENTORY.csv](docs/release/LICENSE_INVENTORY.csv) enumerates the
current public export path by path. It records the source revision or
editorial basis, component type, known holder, existing terms, and
remaining disposition. Git attribution is provenance evidence. Where
there is no scoped notice, the legal holder remains unconfirmed.

| Inventory group | Source and existing terms | Exact disposition and confirmation |
| --- | --- | --- |
| `existing-nlip-mit` | Original active NLIP code and archived NLIP copies. MemLife contributors, scoped MIT at [active](src/memlife/nlip/LICENSE), [course snapshot](data/historical/course-host-gate/src/memlife/nlip/LICENSE), and [historical snapshot](docs/research/phase2b2/historical-source/memlife/nlip/LICENSE). | Keep the existing notices with their matching subtrees. The inventory separates those subtrees from other project code. |
| `existing-course-mit` and `existing-file-mit` | Course-delivery source at `0b45c938`, its [scoped notice](docs/course/LICENSE), and original files with explicit MIT headers. The inspected project notices name MemLife contributors. | Preserve the grant and copyright notices. The generated historical paper and slides retain course terms for their project-authored content. Embedded external components retain upstream terms. |
| `upstream-hindsight` | The tracked bootstrap patch includes upstream initializer context from Hindsight 0.10.1, `f8950b0c07d9e34c76493dba802bb309f0ce60fd`. Vectorize AI, Inc., MIT. | Keep the exact [upstream notice](third_party/licenses/hindsight-MIT.txt) with the patch. The proposed grant for project-owned software excludes this mixed file. |
| `mixed-rq4-data` | `experiments/rq4/pilot/manifest.json` includes selected LongMemEval excerpts, dataset revision `98d7416c24c778c2fee6e6f3006e7a073259d48f`, and MEMO annotations. Di Wu, MIT for the upstream material. | Keep [Di Wu's notice](experiments/rq4/pilot/LONGMEMEVAL_LICENSE.txt). Confirm distribution of the MEMO-authored annotations only. Third-party excerpts remain under their upstream terms. |
| `owner-mit-software` | Original project source outside the explicit notices, including lifecycle adapters and runner, research and build scripts, tests, configuration, and toolchain files enumerated in the CSV. Project Git history and source bindings identify their provenance. | Confirm the right to grant MIT for these exact listed files, including any applicable employment or collaborator assignments. Identify any exceptions by path. |
| `owner-mit-docs` | Project-authored documentation or editorial synthesis outside the existing notices. Includes research narration, bibliographic metadata and editable diagrams listed in the CSV. The raw supplied reports and handout are excluded. | Confirm the right to grant MIT for these exact listed files. The grant applies to original text and diagrams, with no claim over cited works. |
| `owner-evidence-release` | MEMO experimental records, scenarios, policies, outputs and published derivatives listed in the CSV. Source bindings and raw access are recorded in [DATA_MANIFEST.json](DATA_MANIFEST.json). | Confirm the project may redistribute these exact evidence files. The proposed MIT grant leaves mixed-origin and recorded research data under their existing terms. Preserve all immutable evidence and recorded provenance. |
| `paper-output` and `course-output` | Typeset output or editable course deck. Existing scope follows the corresponding paper source and course notice. | Preserve [build and font provenance](third_party/README.md). Typeface and template terms remain separate from the project grant. |
| `dependency-declaration` | Requirements declarations, including independent third-party dependencies. Installed packages, runtime caches, model weights and provider services are outside the tracked tree. | Keep declarations and dependency provenance. Existing dependency licenses apply to the installed software. The proposed grant covers only original project recipe text where listed as project software. |

The earlier hygiene-branch MIT text at `671f8efe` applies to the files it
lists on that branch. It supplies no grant for inherited code or data.
The optional Gemini onboarding shim was omitted from the publication tip.
Historical copies remain in existing Git history. The supplied handout,
raw reports, exact source literature map if later recovered, installed
dependencies and private original evidence stay outside this export.

The [proposed root MIT text](docs/release/ROOT_MIT_LICENSE.proposed)
records the review draft. The grant takes effect when the rights holder
approves it and installs it as `LICENSE`. It applies only to
`owner-mit-software` and `owner-mit-docs` records in the reviewed inventory,
with existing scoped grants preserved. The single approval can confirm those two MIT scopes,
confirm redistribution of the listed `owner-evidence-release` files and
MEMO-authored RQ4 annotations and Hindsight patch additions, specify any exclusions, and authorize
publication of the reviewed export with the approved license.


## v2 research release

The existing MIT terms cover the added project-authored defensive application,
test, analysis, diagrams, report text and presentation. The saved v2 outcome and
timing records come from a synthetic project study. The public slides contain
project-authored summaries of those observations. Existing scoped attribution
and third-party template and font terms continue to apply. The release excludes
course-administrative files, original captures, installed dependencies, and
private evidence.
