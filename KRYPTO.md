# KRYPTO.md – Crypto inventory (All-Time Peak)

Status 2026-12-11. No secrets or key values here, only methods.
The project has no own signatures, tokens, JWT, encryption or key handling. It is a static page plus offline Python scripts.

| Place (file or service) | Method | Purpose | Quantum-safe? | Plan until 2030 |
|---|---|---|---|---|
| `scripts/rebuild_all.py`, `data/raw/CHECKSUMS.sha256`, `results/FROZEN.sha256` | SHA-256 (hashlib) | Integrity check of raw data and frozen results (reproducibility) | Yes (256 bit) | None needed |
| `scripts/build_site.py`, `build_hub.py`, `build_economy.py` | SHA-256, first 10 hex characters | Cache-busting version string (`?v=`) for `data.js` and `app.js` | Yes; no security purpose | None needed |
| Cloudflare Workers (static assets, `wrangler.jsonc`) | TLS (HTTPS) by Cloudflare | Delivery of the page | Depends on the provider (key exchange not yet post-quantum for all clients) | Follow Cloudflare; nothing to do in the repo |
| GitHub (git over HTTPS/SSH, repo hosting) | TLS, SSH keys of the session by the platform | Pushing code | Depends on the provider | Follow GitHub |

Findings: 4 places, 0 own implementations that are not quantum-safe, 0 weak methods (no MD5, SHA-1, DES, RC4). Nothing to fix now.
Not used: JWT, OIDC of our own, RSA, ECDSA, Ed25519, ECDH, WebCrypto, `secrets` in code. No `.github/workflows`.
Re-check when a workflow or secret is added.

