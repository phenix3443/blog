from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_cjk_punctuation import find_issues  # noqa: E402


def chars(text):
    return [char for _, _, char in find_issues(text)]


class CjkPunctuationChecks(unittest.TestCase):
    def test_flags_ascii_punctuation_next_to_han(self):
        self.assertEqual(chars('使用"口袋清单"作为例子'), ['"', '"'])
        self.assertEqual(chars("例子(它不是真实应用)。"), ["(", ")"])
        self.assertEqual(chars("协议,就:用;好!吗?"), [",", ":", ";", "!", "?"])

    def test_reports_line_and_column(self):
        self.assertEqual(find_issues("第一行\n第二(行"), [(2, 3, "(")])

    def test_accepts_full_width_and_spaced_latin(self):
        self.assertEqual(chars("使用“口袋清单”（它不是真实应用），好：吗？"), [])
        self.assertEqual(chars("调用 f(x) 和 Go, Rust: 都可以"), [])

    def test_skips_code(self):
        self.assertEqual(chars("运行`echo \"中文\"`命令"), [])
        self.assertEqual(chars("运行``a(中)``命令"), [])
        self.assertEqual(chars("```go\nfmt.Println(\"中文\")\n```\n"), [])
        self.assertEqual(chars("~~~\n中(文\n~~~\n正文(中"), ["("])

    def test_skips_front_matter(self):
        self.assertEqual(chars('---\ntitle: "中文(标题)"\n---\n正文'), [])
        self.assertEqual(chars('+++\ntitle = "中文:标题"\n+++\n正文'), [])

    def test_skips_urls_links_comments_html_and_shortcodes(self):
        self.assertEqual(chars("见 https://example.com/a,中文 页面"), [])
        self.assertEqual(chars("见[文档](./中文.md \"标题\")。"), [])
        self.assertEqual(chars("<!-- 注释(中文) -->正文"), [])
        self.assertEqual(chars("<!--\n多行(注释)\n-->"), [])
        self.assertEqual(chars('<img alt="中文" src="a.svg">'), [])
        self.assertEqual(chars('{{< ref "posts/中文" >}}'), [])


if __name__ == "__main__":
    unittest.main()
