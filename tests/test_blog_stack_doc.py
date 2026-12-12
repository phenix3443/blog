import io
import json
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_blog_stack_doc  # noqa: E402


class BlogStackDocGuardChecks(unittest.TestCase):
    def test_content_only_changes_pass(self):
        missing = check_blog_stack_doc.find_missing_stack_doc_updates(
            [
                "content/posts/some-post/index.md",
                "content/uses/index.md",
                "content/about/index.md",
                "README.md",
            ]
        )
        self.assertEqual(missing, [])

    def test_stack_changes_without_doc_update_are_flagged(self):
        missing = check_blog_stack_doc.find_missing_stack_doc_updates(
            [
                "package.json",
                "assets/js/room-3d.js",
                "layouts/partials/custom/room.html",
                "content/uses/index.md",
            ]
        )
        self.assertEqual(
            missing,
            [
                "assets/js/room-3d.js",
                "layouts/partials/custom/room.html",
                "package.json",
            ],
        )

    def test_stack_changes_with_doc_update_pass(self):
        missing = check_blog_stack_doc.find_missing_stack_doc_updates(
            [
                "package.json",
                "workers/visitor-stats/src/index.js",
                "content/posts/blog-tech-stack/index.md",
            ]
        )
        self.assertEqual(missing, [])

    def test_skip_env_var_bypasses_check(self):
        with mock.patch.dict(os.environ, {"SKIP_BLOG_STACK_DOC_CHECK": "1"}):
            rc = check_blog_stack_doc.main(["--files", "go.mod"])
        self.assertEqual(rc, 0)

    def test_cli_returns_nonzero_when_stack_doc_missing(self):
        stderr = io.StringIO()
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("SKIP_BLOG_STACK_DOC_CHECK", None)
            with mock.patch("sys.stderr", stderr):
                rc = check_blog_stack_doc.main(["--files", "config/_default/params.yaml"])
        self.assertEqual(rc, 1)
        self.assertIn("blog-tech-stack", stderr.getvalue())
        self.assertIn("SKIP_BLOG_STACK_DOC_CHECK=1", stderr.getvalue())

    def test_command_matcher_detects_git_commit_and_ignores_skip_or_heredoc(self):
        self.assertTrue(check_blog_stack_doc.command_invokes_git_commit("git commit -m 'feat: x'"))
        self.assertTrue(
            check_blog_stack_doc.command_invokes_git_commit("git add . && git commit -m 'feat: x'")
        )
        self.assertFalse(
            check_blog_stack_doc.command_invokes_git_commit(
                "SKIP_BLOG_STACK_DOC_CHECK=1 git commit -m 'chore: x'"
            )
        )
        self.assertFalse(
            check_blog_stack_doc.command_invokes_git_commit("cat <<'EOF'\ngit commit -m test\nEOF")
        )
        self.assertFalse(check_blog_stack_doc.command_invokes_git_commit("git status"))

    def test_claude_pre_tool_use_blocks_with_exit_2(self):
        payload = json.dumps({"tool_input": {"command": "git commit -m 'feat: 3d room'"}})
        stderr = io.StringIO()
        with (
            mock.patch("sys.stdin", io.StringIO(payload)),
            mock.patch("sys.stderr", stderr),
            mock.patch.object(
                check_blog_stack_doc,
                "git_changed_files",
                return_value=["assets/js/room-3d.js"],
            ),
        ):
            rc = check_blog_stack_doc.handle_claude_pre_tool_use(Path("."))
        self.assertEqual(rc, 2)
        self.assertIn("assets/js/room-3d.js", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
