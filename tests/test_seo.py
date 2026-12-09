import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://blog.panghuli.cn"


def robots_allows(robots, agent, path):
    """按 RFC 9309 和 Google 的解析方式判断：同名 user-agent 的组合并，最长规则胜出，等长时 allow 胜出。
    标准库 urllib.robotparser 按先后取第一条规则，空行还会截断分组，和 Google 不一致。"""
    groups, agents, rules, in_rules = {}, [], [], False
    for line in robots.splitlines():
        key, _, value = line.split("#", 1)[0].partition(":")
        key, value = key.strip().lower(), value.strip()
        if key == "user-agent":
            if in_rules:
                agents, rules, in_rules = [], [], False
            agents.append(value.lower())
            for name in agents:
                groups.setdefault(name, rules)
            rules = groups[agents[0]]
            for name in agents:
                groups[name] = rules
        elif key in ("allow", "disallow") and agents:
            in_rules = True
            if value:
                rules.append((key == "allow", value))
    matched = groups.get(agent.lower(), groups.get("*", []))
    best = (-1, True)
    for allow, pattern in matched:
        regex = "".join(".*" if c == "*" else "$" if c == "$" and i == len(pattern) - 1 else re.escape(c)
                        for i, c in enumerate(pattern))
        if re.match(regex, path) and (len(pattern), allow) > best:
            best = (len(pattern), allow)
    return best[1]


class SeoChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="blog-seo-")
        cls.public = Path(cls.tmp.name)
        environment = dict(os.environ, PATH=str(ROOT / "node_modules/.bin") + os.pathsep + os.environ["PATH"])
        subprocess.run(
            ["hugo", "--environment", "production", "--minify", "--destination", cls.tmp.name],
            cwd=ROOT, env=environment, text=True, capture_output=True, check=True, timeout=120,
        )

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_robots_lets_google_fetch_assets_and_find_sitemap(self):
        robots = (self.public / "robots.txt").read_text()
        for path in ["/css/main.min.css", "/js/main.min.js", "/images/profile.webp", "/tags/chainlink/", "/posts/"]:
            with self.subTest(path=path):
                self.assertTrue(robots_allows(robots, "Googlebot", path))
        self.assertFalse(robots_allows(robots, "Googlebot", "/posts/antlr/index.md"))
        self.assertIn(f"\nSitemap: {SITE}/sitemap.xml", robots)
