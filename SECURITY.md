# Security and privacy / Segurança e privacidade

AgroFinBR is experimental; no warranty of complete security or suitability for a financial decision is provided. Use a current release and review data-source metadata and calculation assumptions.

## Reporting a security problem

Use [GitHub private vulnerability reporting](https://github.com/ViniciusNCorazza/agrofinbr/security/advisories/new) if it is enabled. If unavailable, request a private channel without publishing vulnerability details. Do not include exploit details, credentials, private financial records or personal data in a public issue. Provide a minimal synthetic reproduction and affected version.

## Controls in the 0.5.1 source tree

- No third-party runtime dependencies; calculations run locally.
- Official public HTTPS data endpoints only; redirects rejected, request ranges and JSON response sizes bounded. Default certificate validation remains enabled.
- Browser calculators use a restrictive Content Security Policy (including exact inline script hashes, no network connections, and no form submission), do not use external scripts, and do not persist user inputs. Static HTML reports disable scripts entirely. See [PRIVACY.md](PRIVACY.md) for provider and exported-file limitations.
- CI workflows use read-only repository permissions except for the isolated, manually dispatched PyPI job, which requests an OIDC token. Action versions are pinned to reviewed commit references from their upstream repositories and checkout does not persist credentials.
- The privacy guard checks tracked text files and builds against selected secret patterns and a release-member allowlist. It reports categories, not matching values. This is a preventive heuristic, not full secret scanning.
- Local credentials and common exported financial files are excluded from new untracked files and source distributions. This does not protect already tracked files or replace manual review.

## Maintainer responsibilities

Enable GitHub secret scanning and push protection where available, protect main and workflow changes, enforce multi-factor authentication, review dependency and action updates, and restrict the PyPI environment to trusted release branches. Do not store long-lived PyPI tokens or passwords in source. No automated check can guarantee the absence of vulnerabilities or exposure in historical commits, accounts, external services or local machines.
