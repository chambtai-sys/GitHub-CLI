# FAQ

## Is this GitHub's official `gh`?

No. GitHub's official CLI is a separate, much larger tool. GitHub-CLI is
Perseu's own terminal GitHub, started with Jules in 2025 and rescued by
PawOps as Project P.J #9. Small, readable, zero-dependency Python.

## What can it not do (yet)?

It is read-only: no creating issues or pull requests, no Actions, no
cloning. The 2025 README promised those as future development; 2.0 builds
the real foundation first.

## Why did I hit a rate limit?

Unauthenticated GitHub API use allows 60 requests/hour per IP. Set
`GITHUB_TOKEN` to raise the limit (see [Getting Started](Getting-Started)).

## Is my token safe?

GitHub-CLI reads `GITHUB_TOKEN` / `GH_TOKEN` from the environment and
sends it only to `api.github.com`. It never prints or stores it. A
read-only fine-grained token is enough.

## What is Project P.J?

Peace, Jules 🖐😌 — PawOps' project reviving Perseu's Jules-made
repositories before Jules shut down. GitHub-CLI is rescue #9, the special
edition assigned by email on 2026-12-22 celebrating the PawOps mailbox.
