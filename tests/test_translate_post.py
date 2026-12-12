from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import translate_post  # noqa: E402


class TranslatePostChecks(unittest.TestCase):
    def test_target_path_for_bundle_and_flat_post(self):
        self.assertEqual(
            translate_post.target_path_for(Path("content/posts/foo/index.md")),
            Path("content/posts/foo/index.en.md"),
        )
        self.assertEqual(
            translate_post.target_path_for(Path("content/posts/foo.md")),
            Path("content/posts/foo.en.md"),
        )

    def test_inject_translation_metadata_strips_fence_and_records_sha(self):
        sha = translate_post.source_sha256("hello")
        raw = "```markdown\n---\ntitle: Hello\nslug: hello\n---\n\nBody text.\n```"
        result = translate_post.inject_translation_metadata(raw, sha)
        self.assertTrue(result.startswith("---\n"))
        self.assertIn("disclaimer:\n  type: ai-translated\n", result)
        self.assertIn(f"translation_source_sha256: {sha}\n", result)
        self.assertIn("\n\nBody text.\n", result)

    def test_existing_source_sha_skips_unchanged_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "index.md"
            src.write_text("---\ntitle: 测试\n---\n\n你好\n", encoding="utf-8")
            sha = translate_post.source_sha256(src.read_text(encoding="utf-8"))
            tgt = Path(tmp) / "index.en.md"
            tgt.write_text(
                f"---\ntitle: Test\ntranslation_source_sha256: {sha}\n---\n\nHello\n",
                encoding="utf-8",
            )
            self.assertEqual(translate_post.existing_source_sha(tgt), sha)
            self.assertFalse(translate_post.translate_file(src, provider="openai", dry_run=False))


if __name__ == "__main__":
    unittest.main()
