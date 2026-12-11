from html.parser import HTMLParser
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKIPPED_TAGS = {"code", "pre", "script", "style", "textarea"}


class LiteralEmphasisParser(HTMLParser):
    """收集正文里没被渲染的 `**`，代码、脚本和公式原文除外。"""

    def __init__(self):
        super().__init__()
        self.skipped, self.hits = 0, []

    def handle_starttag(self, tag, attrs):
        if tag in SKIPPED_TAGS:
            self.skipped += 1

    def handle_endtag(self, tag):
        if tag in SKIPPED_TAGS and self.skipped:
            self.skipped -= 1

    def handle_data(self, data):
        if not self.skipped and "**" in data:
            self.hits.append(data.strip())


def literal_emphasis(html):
    parser = LiteralEmphasisParser()
    parser.feed(html)
    return parser.hits


class RenderedMarkdownChecks(unittest.TestCase):
    def test_parser_skips_code_and_finds_text(self):
        self.assertEqual(literal_emphasis("<p>a <code>**kw</code></p><pre>**</pre>"), [])
        self.assertEqual(literal_emphasis("<p>A **描述文件（Provisioning Profile）**把</p>"),
                         ["A **描述文件（Provisioning Profile）**把"])

    def test_no_literal_double_asterisks_in_pages(self):
        """CommonMark 不把「标点**汉字」里的 ** 当作结束加粗，构建结果会留下字面的 **。"""
        with tempfile.TemporaryDirectory(prefix="blog-markdown-") as public:
            environment = dict(os.environ, PATH=str(ROOT / "node_modules/.bin") + os.pathsep + os.environ["PATH"])
            subprocess.run(
                ["hugo", "--environment", "production", "--destination", public],
                cwd=ROOT, env=environment, text=True, capture_output=True, check=True, timeout=120,
            )
            failures = []
            for page in sorted(Path(public).rglob("*.html")):
                for text in literal_emphasis(page.read_text(encoding="utf-8")):
                    failures.append(f"{page.relative_to(public)}: {text[:80]}")
        self.assertEqual(failures, [], "\n".join(failures))


if __name__ == "__main__":
    unittest.main()
