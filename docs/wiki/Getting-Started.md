# Getting Started

## Run it (nothing to install)

```bash
git clone https://github.com/chambtai-sys/GitHub-CLI.git
cd GitHub-CLI
python gh.py repo list chambtai-sys
```

Needs Python 3.10 or newer. No packages, no virtualenv required.

## Add a token (optional, recommended)

Public data works without a token, but GitHub limits unauthenticated use
to 60 requests/hour, and your own repositories + the `inbox` command need
authentication:

1. Create a fine-grained or classic personal access token on GitHub
   (read-only permissions are enough for everything GitHub-CLI does).
2. Export it:

```bash
export GITHUB_TOKEN=ghp_...   # GH_TOKEN also works
python gh.py repo list        # your repositories
python gh.py inbox            # 📬 your notifications
```

The token is sent only to `api.github.com` as an `Authorization` header.
It is never printed, logged or stored by GitHub-CLI.

## Next

See [Commands](Commands) for the full reference, or the [FAQ](FAQ).
