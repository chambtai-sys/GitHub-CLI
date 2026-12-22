"""Tests for GitHub-CLI 2.0. No network: the API client is faked."""

import io
import json
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import gh  # noqa: E402


class FakeClient(gh.GitHubClient):
    """Records requested paths and returns canned API payloads."""

    def __init__(self, payloads, token="test-token"):
        super().__init__(token=token)
        self.payloads = payloads
        self.calls = []

    def get(self, path, params=None):
        self.calls.append((path, params or {}))
        return self.payloads[path]


REPO = {
    "full_name": "chambtai-sys/GitHub-CLI",
    "stargazers_count": 1,
    "forks_count": 0,
    "language": "Python",
    "description": "A terminal version of GitHub",
    "open_issues_count": 0,
    "default_branch": "main",
    "html_url": "https://github.com/chambtai-sys/GitHub-CLI",
}


def run(argv, client):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = gh.main(argv, client=client)
    return code, out.getvalue(), err.getvalue()


class TestRepoList(unittest.TestCase):
    def test_list_user_repos(self):
        client = FakeClient({"/users/chambtai-sys/repos": [REPO]})
        code, out, _ = run(["repo", "list", "chambtai-sys"], client)
        self.assertEqual(code, 0)
        self.assertIn("chambtai-sys/GitHub-CLI", out)
        self.assertIn("★1", out)

    def test_list_own_repos_needs_token(self):
        client = FakeClient({}, token=None)
        client.token = None
        code, _, err = run(["repo", "list"], client)
        self.assertEqual(code, 1)
        self.assertIn("GITHUB_TOKEN", err)

    def test_list_own_repos_with_token(self):
        client = FakeClient({"/user/repos": [REPO]})
        code, out, _ = run(["repo", "list"], client)
        self.assertEqual(code, 0)
        self.assertIn("GitHub-CLI", out)

    def test_json_output(self):
        client = FakeClient({"/users/chambtai-sys/repos": [REPO]})
        code, out, _ = run(["repo", "list", "chambtai-sys", "--json"], client)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)[0]["full_name"], "chambtai-sys/GitHub-CLI")

    def test_invalid_username_rejected(self):
        code, _, err = run(["repo", "list", "bad name!"], FakeClient({}))
        self.assertEqual(code, 1)
        self.assertIn("Invalid GitHub username", err)


class TestRepoView(unittest.TestCase):
    def test_view(self):
        client = FakeClient({"/repos/chambtai-sys/GitHub-CLI": REPO})
        code, out, _ = run(["repo", "view", "chambtai-sys/GitHub-CLI"], client)
        self.assertEqual(code, 0)
        self.assertIn("Default branch: main", out)

    def test_bad_repo_format(self):
        code, _, err = run(["repo", "view", "just-a-name"], FakeClient({}))
        self.assertEqual(code, 1)
        self.assertIn("owner/repo", err)


class TestIssuesAndPrs(unittest.TestCase):
    def test_issue_list_filters_pull_requests(self):
        payload = [
            {"number": 1, "state": "open", "title": "Real issue", "labels": []},
            {"number": 2, "state": "open", "title": "A PR", "labels": [],
             "pull_request": {"url": "https://api.github.com/x"}},
        ]
        client = FakeClient({"/repos/a/b/issues": payload})
        code, out, _ = run(["issue", "list", "a/b"], client)
        self.assertEqual(code, 0)
        self.assertIn("Real issue", out)
        self.assertNotIn("A PR", out)

    def test_pr_list(self):
        payload = [{"number": 3, "state": "open", "title": "Ship 2.0",
                    "labels": [{"name": "rescue"}]}]
        client = FakeClient({"/repos/a/b/pulls": payload})
        code, out, _ = run(["pr", "list", "a/b"], client)
        self.assertEqual(code, 0)
        self.assertIn("#3", out)
        self.assertIn("[rescue]", out)


class TestSearchUserInbox(unittest.TestCase):
    def test_search_repos(self):
        client = FakeClient({"/search/repositories": {"items": [REPO]}})
        code, out, _ = run(["search", "repos", "terminal", "github"], client)
        self.assertEqual(code, 0)
        self.assertIn("GitHub-CLI", out)
        self.assertEqual(client.calls[0][1]["q"], "terminal github")

    def test_user_view(self):
        payload = {"login": "chambtai-sys", "name": "Perseu", "bio": "PawOps creator",
                   "public_repos": 75, "followers": 1, "following": 1,
                   "html_url": "https://github.com/chambtai-sys"}
        client = FakeClient({"/users/chambtai-sys": payload})
        code, out, _ = run(["user", "view", "chambtai-sys"], client)
        self.assertEqual(code, 0)
        self.assertIn("Perseu (@chambtai-sys)", out)

    def test_inbox(self):
        payload = [{"unread": True,
                    "repository": {"full_name": "chambtai-sys/GitHub-CLI"},
                    "subject": {"title": "Rescue shipped", "type": "Issue"}}]
        client = FakeClient({"/notifications": payload})
        code, out, _ = run(["inbox"], client)
        self.assertEqual(code, 0)
        self.assertIn("📬 1 notification(s)", out)
        self.assertIn("Rescue shipped", out)

    def test_inbox_zero(self):
        client = FakeClient({"/notifications": []})
        code, out, _ = run(["inbox"], client)
        self.assertEqual(code, 0)
        self.assertIn("Inbox zero", out)

    def test_inbox_needs_token(self):
        client = FakeClient({}, token=None)
        client.token = None
        code, _, err = run(["inbox"], client)
        self.assertEqual(code, 1)
        self.assertIn("needs a token", err)


class TestClientErrors(unittest.TestCase):
    def _client_raising(self, code, message):
        import urllib.error

        def opener(request):
            body = io.BytesIO(json.dumps({"message": message}).encode())
            raise urllib.error.HTTPError(request.full_url, code, "err", {}, body)

        return gh.GitHubClient(token="t", opener=opener)

    def test_404_message(self):
        with self.assertRaises(gh.GitHubError) as ctx:
            self._client_raising(404, "Not Found").get("/repos/a/b")
        self.assertIn("404", str(ctx.exception))

    def test_rate_limit_message(self):
        with self.assertRaises(gh.GitHubError) as ctx:
            self._client_raising(403, "API rate limit exceeded").get("/x")
        self.assertIn("rate limit", str(ctx.exception))

    def test_no_command_prints_help(self):
        code, out, _ = run([], FakeClient({}))
        self.assertEqual(code, 0)
        self.assertIn("terminal version of GitHub", out)


if __name__ == "__main__":
    unittest.main()
