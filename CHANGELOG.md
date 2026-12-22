# Changelog

## 2.0.0 — 2026-12-22 · Project P.J rescue #9 📬

The special rescue celebrating the PawOps email era — assigned by Perseu
over email to pawops@muse.ai, coordinated by Musei 🦾.

- Rebuilt from a placeholder into a real GitHub REST API client,
  zero dependencies (Python 3.10+ standard library only).
- Commands: `repo list`, `repo view`, `issue list`, `pr list`,
  `search repos`, `user view`, and the new 📬 `inbox` notifications
  command honoring the email mission.
- `--json` and `--limit` on every command; `--version`.
- Optional `GITHUB_TOKEN` / `GH_TOKEN` auth for your own repos and inbox;
  friendly errors for 401 / rate-limit / 404.
- 17 unit tests (no network), CI on Python 3.10 / 3.12 / 3.13.
- MIT license added (the repo had none), committed `__pycache__` removed,
  wiki published (Home / Getting Started / FAQ; Commands reference in docs/wiki/).

## 1.0 — 2025-11-17 · by Jules

- Original version created by Perseu with Jules (Google Labs):
  `python gh.py repo list` printing a placeholder, plus a README
  promising issues, pull requests and Actions in the future.
