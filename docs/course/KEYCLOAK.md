# Local Keycloak development demonstration

**Historical runtime qualification:** Keycloak **26.8.0**, 49 checks, two successful
real application authorization-code exchanges at integrated commit `1657c4e`.
The receipt is summarized in
[NLIP_AUDIT_INTEGRATION_AND_READINESS.md](../engineering/NLIP_AUDIT_INTEGRATION_AND_READINESS.md).
Authentication/session, policy, security, dispatcher and HTTP bridge bytes still
match that receipt. The parent application's `app.py` gained a model-outcome
exception handler after historical qualification; its identity/login/callback/
logout method ASTs remain identical. The earlier receipt qualifies its tested
build, not a fresh whole-build run of this branch. This task performed configuration/source validation;
**fresh Keycloak runtime smoke test: NOT_EXECUTED**, because Docker's daemon was
stopped. No daemon was started, image downloaded or container created.

Exact historically tested official image (Apache-2.0):

```text
quay.io/keycloak/keycloak@sha256:ad1b0f0fa4bb5eff10f7a78eaafbb6d65b25431c1f824b0710836d74373a7dfb
```

The existing qualification runner is `scripts/qualify_nlip_keycloak.py`. It requires
an already-running local Docker daemon, that exact cached image, and the qualified
repository `.venv`. It uses `--pull never`, verifies version/license labels and
creates a unique owned container. It never performs model inference.

When those prerequisites are available, run from the repository root:

```sh
env -i PATH="$PATH" .venv/bin/python -I -B scripts/qualify_nlip_keycloak.py
```

This optional command is the historical runner, not a fresh runtime test claimed by
this delivery. It leaves private artifacts under `.local/nlip-audit/keycloak-*` for
diagnosis; read and remove only the exact new run directory after review. The main
no-model course command needs no Docker and retains no such artifacts.

## Configuration and flow

- Keycloak exposes HTTPS only, on a random host port with Docker binding
  `127.0.0.1::8443`. The owned application server also binds `127.0.0.1` at an
  ephemeral port. No LAN/VM port is exposed.
- The disposable `nlip-audit` realm imports `auditor` and `outsider` with randomly
  generated passwords and `example.invalid` addresses. Credentials, realm JSON,
  certificates, private keys and tokens are private runtime artifacts, not examples
  to commit or share. No system/browser trust store is modified.
- A disposable two-hour local CA signs the loopback server certificate. HTTPX
  validates the issuer using that CA; TLS verification is never disabled. The
  application intentionally uses loopback HTTP under `development_loopback=True`.
- Public client `report-web` enables standard authorization-code flow, disables
  direct access grants, and registers exactly the application's `/auth/callback`.
  The client requires PKCE **S256**. Optional scope `report:send` maps the access
  token's resource audience to `report-api`; the basic mapper supplies subject.
- `GET /auth/login` creates a browser-bound transaction, state, nonce and code
  verifier, then redirects to Keycloak's login form. The runner submits the real
  disposable password form, follows the exact callback and performs the real code
  exchange. This is an HTTP-client login journey; browser UI remains unqualified.
- `GET /auth/callback` consumes the transaction once and validates RS256 signing
  keys, issuer, ID/access audiences, nonce, subject equality, times, Bearer type and
  `report:send`. The server rotates to an opaque local session. Tokens are not NLIP
  authority claims or adapter inputs. Discovery/JWKS are pinned during bootstrap;
  there is no per-message fetch or automatic key refresh.
- Sessions are isolated per principal and browser. Origin/Host, CSRF and NLIP
  conversation binding reject cross-session use. Cookies are HttpOnly/SameSite;
  Secure is disabled only for the explicit application loopback HTTP profile.
- `POST /auth/logout` with valid Origin/session/CSRF invalidates the local server
  session. Other sessions survive. **Upstream Keycloak SSO logout and revocation
  of already issued tokens are not qualified.**
- Login state/nonce/audience/signature failures and callback replay reject; missing
  or expired/logged-out/cross-bound sessions return HTTP 401. Unauthenticated
  failures never obtain a model proposal or synthetic delivery.

## Cleanup and limits

The runner's `finally` block removes only its unique owned container; the application
context closes only its listener. Do not stop/prune any unrelated container. For
interrupted runs, use the exact generated container name and exact new private
directory from that run; do not use broad cleanup globs. SIGKILL/host failure can
prevent `finally`, so verify owned cleanup before deleting diagnostic files.

Do not distribute `.local` contents. The runner's local TLS and import mounts are
development fixtures. Production identity integration, upstream SSO logout, browser
UI, distributed sessions, continuous JWKS rotation, deployed TLS and instructor
framework integration remain unqualified. Offline configuration checks cannot
upgrade these statuses.
