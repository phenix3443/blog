import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ProjectChecks(unittest.TestCase):
    def test_theme_configuration(self):
        for environment, domain in {
            "production": "blog.panghuli.cn",
            "development": "blog.panghuli.cn",
        }.items():
            with self.subTest(environment=environment):
                result = subprocess.run(
                    ["hugo", "config", "--environment", environment, "--format", "json"],
                    cwd=ROOT, text=True, capture_output=True, check=True,
                )
                config = json.loads(result.stdout[result.stdout.index("{"):])
                self.assertEqual(config["baseurl"].rstrip("/"), f"https://{domain}")
                self.assertEqual([module["path"] for module in config["module"]["imports"]],
                                 ["github.com/hugo-fixit/FixIt"])
                self.assertEqual(config["params"]["header"]["title"]["name"], "phenix3443")
                self.assertEqual(config["defaultcontentlanguage"], "zh-cn")

    def test_pages_deploy_keeps_configured_base_url(self):
        workflow = (ROOT / ".github/workflows/hugo.yml").read_text()
        self.assertNotIn("--baseURL", workflow)

    def test_drafts_build_without_warnings(self):
        with tempfile.TemporaryDirectory(prefix="blog-drafts-") as output:
            environment = dict(os.environ, PATH=str(ROOT / "node_modules/.bin") + os.pathsep + os.environ["PATH"])
            result = subprocess.run(
                ["hugo", "--environment", "development", "--buildDrafts", "--panicOnWarning",
                 "--destination", output],
                cwd=ROOT, env=environment, text=True, capture_output=True, timeout=60,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("WARN", result.stdout + result.stderr)
            self.assertNotIn("ERROR", result.stdout + result.stderr)
            drafts = list(Path(output).glob("**/geth-blockchain/index.html"))
            self.assertEqual(len(drafts), 1)
            self.assertIn("geth blockchain 实现", drafts[0].read_text())

    def test_hugo_versions_are_consistent(self):
        version = (ROOT / ".hugo-version").read_text().strip()
        self.assertEqual(version, "0.170.1")
        self.assertIn(f"Hugo：{version}", (ROOT / "README.md").read_text())
        self.assertIn(f"Hugo {version}", (ROOT / "CLAUDE.md").read_text())
