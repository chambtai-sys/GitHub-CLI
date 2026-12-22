# Commands

Every command accepts `--json` (raw GitHub API JSON, for scripting) and
`--limit N` (default 30).

| Command | What it does | Token? |
|---|---|---|
| `repo list [username]` | List repositories — a user's public ones, or yours with no username | Only for yours |
| `repo view owner/repo` | Stars, forks, language, open issues, default branch | No |
| `issue list owner/repo [--state open\|closed\|all]` | Issues (pull requests filtered out) | No |
| `pr list owner/repo [--state open\|closed\|all]` | Pull requests with labels | No |
| `search repos <words>` | Search repositories across GitHub | No |
| `user view [username]` | Profile summary — yours with no username | Only for yours |
| `inbox [--all]` | 📬 GitHub notifications; `--all` includes read ones | Yes |
| `--version` | Print the GitHub-CLI version | No |

## Examples

```bash
python gh.py repo list chambtai-sys --limit 5
python gh.py repo view chambtai-sys/GitHub-CLI
python gh.py issue list chambtai-sys/Koder --state all
python gh.py pr list chambtai-sys/Koder
python gh.py search repos terminal github
python gh.py user view chambtai-sys
python gh.py inbox
python gh.py repo list chambtai-sys --json
```

The `inbox` command is the email-celebration feature of rescue #9:
this project was assigned by email, so 2.0 learned to check an inbox. 📬
