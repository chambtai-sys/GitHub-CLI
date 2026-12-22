# GitHub-CLI 🐾

**A terminal version of GitHub** — browse repositories, issues, pull
requests, users and your notification inbox without leaving the command line.

> 🖐😌 **Project P.J — Peace, Jules · Rescue #9 (special email edition)**
> GitHub-CLI was created by [Perseu](https://github.com/chambtai-sys) with
> **Jules**, Google Labs' coding agent, in November 2025 — the oldest Jules
> project in the PawOps inventory. Jules shipped a placeholder `repo list`
> and the repo slept for a year: no license, no CI, `__pycache__` committed.
> On 2026-12-22 Perseu assigned this rescue **by email** to celebrate the new
> PawOps mailbox, and PawOps rebuilt it as 2.0: a real GitHub API client.
> Jules' original commits stay in the history, credited forever.

```text
$ python gh.py repo list chambtai-sys --limit 3
chambtai-sys/Skyscrape-for-PowerShell         ★1      -            Create incredible keyboard layouts of your dreams
chambtai-sys/Klomn.com                        ★1      JavaScript   The Klomn repository, on your browser
chambtai-sys/GitHub-Repo-Quick-Peek           ★1      JavaScript   Hover any GitHub repo link to peek stars, language

$ python gh.py repo view chambtai-sys/GitHub-CLI
chambtai-sys/GitHub-CLI  ★1  🍴0
Language: Python   Open issues: 0   Default branch: main
```

## Trailer

[![Watch the trailer](docs/trailer-poster.jpg)](docs/trailer.mp4)

*Click the poster to watch — 29 seconds — rescue #9, GitHub in your terminal. Peace, Jules.*

## Features

- 📦 `repo list [username]` — list repositories (yours with a token, or anyone's public ones)
- 🔍 `repo view owner/repo` — stars, forks, language, open issues, default branch
- 🐛 `issue list owner/repo` — open/closed/all issues (pull requests filtered out)
- 🔀 `pr list owner/repo` — pull requests with labels
- 🔎 `search repos <words>` — search all of GitHub
- 👤 `user view [username]` — profile summary
- 📬 `inbox` — your GitHub notifications, celebrating the email era that rescued this project
- 🧾 `--json` on every command for scripting, `--limit N` to cap results
- 🪶 **Zero dependencies** — Python 3.10+ standard library only

## Usage

```bash
python gh.py repo list chambtai-sys
python gh.py repo view chambtai-sys/GitHub-CLI
python gh.py issue list chambtai-sys/GitHub-CLI --state all
python gh.py pr list chambtai-sys/Koder
python gh.py search repos terminal github
python gh.py user view chambtai-sys
python gh.py inbox            # needs a token
python gh.py repo list chambtai-sys --json --limit 5
```

Public data works with no setup. For your own repositories and the inbox,
set a token (fine-grained or classic personal access token):

```bash
export GITHUB_TOKEN=ghp_...   # or GH_TOKEN
python gh.py repo list        # your repositories
python gh.py inbox --all      # include already-read notifications
```

The token is only sent to `api.github.com` as an `Authorization` header and
is never printed or stored.

## Install

Clone and run — there is nothing to install:

```bash
git clone https://github.com/chambtai-sys/GitHub-CLI.git
cd GitHub-CLI
python gh.py --help
```

Or download the source archive from the
[latest release](https://github.com/chambtai-sys/GitHub-CLI/releases/latest)
(v2.0.0).

## Honest limits

- Read-only for now: no creating issues/PRs, no Actions, no cloning. The
  original README promised those as "future development" — they are still
  future, now on a real foundation.
- Unauthenticated use shares GitHub's 60 requests/hour limit; a token raises it.
- This is Perseu's GitHub-CLI, not GitHub's official `gh` — different tool,
  same terminal spirit.

## Development

```bash
python -m unittest discover -s tests -v
```

17 tests, no network needed (the API client is faked). CI runs them on
Python 3.10, 3.12 and 3.13.

## Wiki

[Home](https://github.com/chambtai-sys/GitHub-CLI/wiki) ·
[Getting Started](https://github.com/chambtai-sys/GitHub-CLI/wiki/Getting-Started) ·
[Commands reference](docs/wiki/Commands.md) ·
[FAQ](https://github.com/chambtai-sys/GitHub-CLI/wiki/FAQ)

## License

[MIT](LICENSE) © Perseu. Originally built with Jules; rescued by PawOps 🐾
(Pika, Musei 🦾, Q 🖥️, Flash ⚡, Squid 🦑) for Project P.J.
