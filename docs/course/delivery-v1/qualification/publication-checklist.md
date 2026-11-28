<!-- SPDX-License-Identifier: MIT -->
# Public-release licensing and privacy checklist

Verdict: **PUBLICATION_HOLD**. Prepare a course candidate locally; do not publish this inherited repository or its history. No root license was selected or applied.

| Check | Status / evidence |
| --- | --- |
| Existing first-party scope | MIT license exists for `src/memlife/nlip/`; `docs/course/LICENSE` covers its stated course documents/scripts. It explicitly excludes inherited files. New audit/build files carry the existing MIT SPDX convention; they do not extend a license to inherited history. Owner review must settle a complete release scope. |
| Root repository license | Absent. Course permits MIT, Apache 2.0 or BSD, but the full tree cannot be presumed permissively licensed. HOLD. |
| Dependencies | All 19 course distributions have installed license/NOTICE material with hashes, inventoried in publication-scan.json. Authlib/httpx/httpcore use BSD-3-Clause; most others use MIT or related permissive identifiers; cryptography is dual Apache-2.0/BSD-3-Clause. Certifi records MPL-2.0: retain its separate terms and notices and resolve actual redistribution obligations before bundling. No assertion that all third-party material is MIT. |
| Wheels and binaries | No wheels, TeX packages or dependency distributions were added. Build cache remains outside the package. Keycloak's Apache-2.0 evidence is historical; no container redistribution or startup here. |
| Data rights | Demo/study inputs are synthetic. No annotation was fabricated. This package includes citation metadata rather than copies of standards/papers. Do not include the unavailable course handout or inherited external datasets under the scoped MIT license without rights review. |
| Current privacy scan | Existing scanner checked 685 tracked paths: 58 private-host-path findings; no credential/key-pattern findings in that bounded scan. Its historical 65-file scoped candidate had zero findings. That scope omits new qualification files, which receive a separate final package scan. Zero pattern hits is not exhaustive secret clearance. |
| Inherited Git history | Reachable object/path inventory: 2,426 entries, zero sensitive-filename pattern candidates. Historical blob contents and contributor redistribution rights remain NOT_CLEARED. No history rewrite or secret removal was attempted. |
| Private absolute paths | Present in inherited infrastructure/phase records. Preserve scientific records locally; design a separately reviewed sanitized export or cleared history before publication. |
| Tokens and credentials | No API credentials, OAuth tokens, JWKS private keys or runtime sessions intentionally packaged. Fixtures use synthetic values; binary PPTX relationships and PDF metadata are checked. Broad history-secret clearance remains unresolved. |
| Runtime artifacts | No tracked `.venv`, `.local`, environment files, database/key/log/wheel suffixes in the base inventory. Ignored environments, private JUnit/logs, annotation work and temporary databases remain excluded. |
| Generated sizes | New PDF is approximately 100 KiB; PPTX about 54 KiB. One inherited source-closure manifest exceeds 1 MiB (1,199,312 bytes); unchanged, not a new release asset. No large generated cache added. |
| Reproduction | Existing hash-locked 19-wheel Intel macOS demo passed from a clean checkout. Cold-cache acquisition and Linux remain unqualified. PDF build and raw-receipt reconciliation are documented in qualification/README.md. |
| Final public repository | NOT_PUBLISHED; required at actual final submission. Release scope, rights, notices, privacy clearance and explicit publication approval remain open. |

License metadata and installed notice hashes are inventory evidence, not a legal determination that the inherited repository may be redistributed. Keep third-party notices with any future approved distributed artifacts. Preserve original evidence while planning any sanitized release. No push, merge, public repo, release or message to others was performed.
