#!/usr/bin/env python3
"""GitHub-CLI 2.0 — a terminal version of GitHub.

Originally created by Perseu with Jules (Google Labs' coding agent) in
November 2025 as a placeholder `repo list` command. Rescued and rebuilt by
PawOps as Project P.J (Peace, Jules) rescue #9 — the special rescue
celebrating the PawOps email era, assigned by email on 2026-12-22.

Zero dependencies: Python 3.10+ standard library only. Talks to the real
GitHub REST API. Public data works without a token; set GITHUB_TOKEN (or
GH_TOKEN) for your own repositories and the `inbox` notifications command.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

__version__ = "2.0.0"
API_BASE = "https://api.github.com"
USER_AGENT = f"GitHub-CLI/{__version__} (PawOps Project P.J)"

_USERNAME = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")
_REPO_PART = re.compile(r"^[A-Za-z0-9._-]{1,100}$")


class GitHubError(Exception):
    """A friendly, user-facing GitHub API error."""


class GitHubClient:
    """Minimal GitHub REST client built on urllib."""

    def __init__(self, token: str | None = None, base_url: str = API_BASE, opener=None):
        self.token = token or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        self.base_url = base_url.rstrip("/")
        self._opener = opener or urllib.request.urlopen

    def get(self, path: str, params: dict | None = None):
        url = self.base_url + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": USER_AGENT,
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        request = urllib.request.Request(url, headers=headers)
        try:
            with self._opener(request) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raise GitHubError(self._http_message(exc)) from exc
        except urllib.error.URLError as exc:
            raise GitHubError(f"Could not reach GitHub: {exc.reason}") from exc

    def _http_message(self, exc: urllib.error.HTTPError) -> str:
        detail = ""
        try:
            detail = json.loads(exc.read().decode("utf-8")).get("message", "")
        except Exception:
            pass
        if exc.code == 401:
            return "GitHub rejected the token (401). Check GITHUB_TOKEN / GH_TOKEN."
        if exc.code == 403 and "rate limit" in detail.lower():
            return (
                "GitHub API rate limit reached (403). "
                "Set GITHUB_TOKEN to raise the limit, or try again later."
            )
        if exc.code == 404:
            return "Not found on GitHub (404). Check the username or owner/repo spelling."
        return f"GitHub API error {exc.code}" + (f": {detail}" if detail else "")

    def require_token(self, what: str) -> None:
        if not self.token:
            raise GitHubError(
                f"{what} needs a token. Set GITHUB_TOKEN (a fine-grained or classic "
                "personal access token) and try again."
            )


# ---------------------------------------------------------------- validation

def check_username(name: str) -> str:
    if not _USERNAME.match(name or ""):
        raise GitHubError(f"Invalid GitHub username: {name!r}")
    return name


def check_repo(full_name: str) -> tuple[str, str]:
    parts = (full_name or "").split("/")
    if len(parts) != 2 or not _USERNAME.match(parts[0]) or not _REPO_PART.match(parts[1]):
        raise GitHubError(f"Expected owner/repo, got: {full_name!r}")
    return parts[0], parts[1]


# ------------------------------------------------------------------ printing

def emit(data, as_json: bool, render) -> None:
    if as_json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        render(data)


def _stars(repo: dict) -> str:
    return f"★{repo.get('stargazers_count', 0)}"


def render_repos(repos: list) -> None:
    if not repos:
        print("No repositories found.")
        return
    for repo in repos:
        lang = repo.get("language") or "-"
        desc = (repo.get("description") or "").strip()
        print(f"{repo['full_name']:<45} {_stars(repo):<7} {lang:<12} {desc}"[:160])


def render_repo(repo: dict) -> None:
    print(f"{repo['full_name']}  {_stars(repo)}  🍴{repo.get('forks_count', 0)}")
    if repo.get("description"):
        print(repo["description"])
    print(f"Language: {repo.get('language') or '-'}   "
          f"Open issues: {repo.get('open_issues_count', 0)}   "
          f"Default branch: {repo.get('default_branch', '-')}")
    print(f"URL: {repo.get('html_url', '-')}")
    if repo.get("homepage"):
        print(f"Homepage: {repo['homepage']}")


def render_issues(items: list, kind: str) -> None:
    if not items:
        print(f"No {kind} found.")
        return
    for item in items:
        labels = ",".join(label["name"] for label in item.get("labels", []))
        suffix = f"  [{labels}]" if labels else ""
        print(f"#{item['number']:<6} {item['state']:<7} {item['title']}{suffix}"[:160])


def render_user(user: dict) -> None:
    name = user.get("name") or user["login"]
    print(f"{name} (@{user['login']})")
    if user.get("bio"):
        print(user["bio"])
    print(f"Public repos: {user.get('public_repos', 0)}   "
          f"Followers: {user.get('followers', 0)}   "
          f"Following: {user.get('following', 0)}")
    print(f"URL: {user.get('html_url', '-')}")


def render_inbox(notes: list) -> None:
    if not notes:
        print("📬 Inbox zero. No notifications.")
        return
    print(f"📬 {len(notes)} notification(s):")
    for note in notes:
        repo = (note.get("repository") or {}).get("full_name", "-")
        subject = (note.get("subject") or {}).get("title", "-")
        kind = (note.get("subject") or {}).get("type", "-")
        unread = "●" if note.get("unread") else "○"
        print(f"{unread} [{kind}] {repo} — {subject}"[:160])


# ------------------------------------------------------------------ commands

def cmd_repo_list(client: GitHubClient, args) -> None:
    if args.username:
        repos = client.get(
            f"/users/{check_username(args.username)}/repos",
            {"per_page": args.limit, "sort": "updated"},
        )
    else:
        client.require_token("Listing your own repositories (or pass a username)")
        repos = client.get("/user/repos", {"per_page": args.limit, "sort": "updated"})
    emit(repos, args.json, render_repos)


def cmd_repo_view(client: GitHubClient, args) -> None:
    owner, repo = check_repo(args.repo)
    data = client.get(f"/repos/{owner}/{repo}")
    emit(data, args.json, render_repo)


def cmd_issue_list(client: GitHubClient, args) -> None:
    owner, repo = check_repo(args.repo)
    items = client.get(
        f"/repos/{owner}/{repo}/issues",
        {"state": args.state, "per_page": args.limit},
    )
    # The issues endpoint also returns pull requests; keep real issues only.
    items = [item for item in items if "pull_request" not in item]
    emit(items, args.json, lambda data: render_issues(data, "issues"))


def cmd_pr_list(client: GitHubClient, args) -> None:
    owner, repo = check_repo(args.repo)
    items = client.get(
        f"/repos/{owner}/{repo}/pulls",
        {"state": args.state, "per_page": args.limit},
    )
    emit(items, args.json, lambda data: render_issues(data, "pull requests"))


def cmd_search_repos(client: GitHubClient, args) -> None:
    query = " ".join(args.query)
    data = client.get("/search/repositories", {"q": query, "per_page": args.limit})
    emit(data, args.json, lambda d: render_repos(d.get("items", [])))


def cmd_user_view(client: GitHubClient, args) -> None:
    if args.username:
        data = client.get(f"/users/{check_username(args.username)}")
    else:
        client.require_token("Viewing your own profile (or pass a username)")
        data = client.get("/user")
    emit(data, args.json, render_user)


def cmd_inbox(client: GitHubClient, args) -> None:
    """GitHub notifications — the email-celebration command. 📬"""
    client.require_token("The inbox")
    notes = client.get(
        "/notifications",
        {"all": "true" if args.all else "false", "per_page": args.limit},
    )
    emit(notes, args.json, render_inbox)


# ----------------------------------------------------------------------- CLI

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gh",
        description="GitHub-CLI — a terminal version of GitHub (PawOps Project P.J rescue #9).",
    )
    parser.add_argument("--version", action="version", version=f"GitHub-CLI {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", help="print raw JSON from the GitHub API")
    common.add_argument("--limit", type=int, default=30, help="max items to show (default 30)")

    sub = parser.add_subparsers(dest="command")

    repo = sub.add_parser("repo", help="manage repositories")
    repo_sub = repo.add_subparsers(dest="subcommand")
    p = repo_sub.add_parser("list", parents=[common], help="list repositories")
    p.add_argument("username", nargs="?", help="GitHub username (default: you, needs a token)")
    p.set_defaults(func=cmd_repo_list)
    p = repo_sub.add_parser("view", parents=[common], help="view one repository")
    p.add_argument("repo", help="owner/repo")
    p.set_defaults(func=cmd_repo_view)

    issue = sub.add_parser("issue", help="manage issues")
    p = issue.add_subparsers(dest="subcommand").add_parser(
        "list", parents=[common], help="list issues")
    p.add_argument("repo", help="owner/repo")
    p.add_argument("--state", choices=["open", "closed", "all"], default="open")
    p.set_defaults(func=cmd_issue_list)

    pr = sub.add_parser("pr", help="manage pull requests")
    p = pr.add_subparsers(dest="subcommand").add_parser(
        "list", parents=[common], help="list pull requests")
    p.add_argument("repo", help="owner/repo")
    p.add_argument("--state", choices=["open", "closed", "all"], default="open")
    p.set_defaults(func=cmd_pr_list)

    search = sub.add_parser("search", help="search GitHub")
    p = search.add_subparsers(dest="subcommand").add_parser(
        "repos", parents=[common], help="search repositories")
    p.add_argument("query", nargs="+", help="search words")
    p.set_defaults(func=cmd_search_repos)

    user = sub.add_parser("user", help="view users")
    p = user.add_subparsers(dest="subcommand").add_parser(
        "view", parents=[common], help="view a user profile")
    p.add_argument("username", nargs="?", help="GitHub username (default: you, needs a token)")
    p.set_defaults(func=cmd_user_view)

    p = sub.add_parser("inbox", parents=[common],
                       help="📬 your GitHub notifications (needs a token)")
    p.add_argument("--all", action="store_true", help="include already-read notifications")
    p.set_defaults(func=cmd_inbox)

    return parser


def main(argv: list[str] | None = None, client: GitHubClient | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not hasattr(args, "func"):
        parser.print_help()
        return 0
    try:
        args.func(client or GitHubClient(), args)
    except GitHubError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
