import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_post_images as images  # noqa: E402

ALLOWED = images.palette()


def png(path, width):
    header = struct.pack(">IIBBBBB", width, 1, 8, 2, 0, 0, 0)
    chunk = b"IHDR" + header
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + chunk + struct.pack(">I", zlib.crc32(chunk)))


class StyleContract(unittest.TestCase):
    def test_renderer_keys_exist(self):
        style = json.loads((ROOT / "assets/figures/style.json").read_text())
        for key in ["palette.background", "palette.box", "palette.line", "palette.text", "palette.muted",
                    "palette.accent", "font.family", "font.title_size", "font.body_size", "stroke.width",
                    "radius", "export.width"]:
            value = style
            for part in key.split("."):
                self.assertIn(part, value, key)
                value = value[part]
            self.assertIn(f"`{key}`", (ROOT / "docs/figures.md").read_text(), key)


class PostImageChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.bundle = Path(self.temp.name) / "content/posts/demo"
        (self.bundle / "screenshots").mkdir(parents=True)
        (self.bundle / "flow.svg").write_text("<svg/>")
        (self.bundle / "screenshots/ui.png").write_bytes(b"")

    def tearDown(self):
        self.temp.cleanup()

    def markdown(self, body, name="index.md"):
        file = self.bundle / name
        file.write_text(f"---\ntitle: 示例\n---\n{body}\n", encoding="utf-8")
        return [rule for rule, _ in images.check_markdown(file)]

    def test_accepts_bundle_image_with_chinese_alt(self):
        self.assertEqual(self.markdown('![发布流程](flow.svg "图注")\n<img src="screenshots/ui.png" alt="界面">'), [])

    def test_flags_remote_and_outside_images(self):
        self.assertEqual(self.markdown("![流程](https://example.com/a.png)"), ["外链图片"])
        self.assertEqual(self.markdown("![流程](//cdn.example.com/a.png)"), ["外链图片"])
        self.assertEqual(self.markdown("![流程](/images/a.png)"), ["图片不在页面包内"])
        self.assertEqual(self.markdown("![流程](../other/a.png)"), ["图片不在页面包内"])
        self.assertEqual(self.markdown("![流程](missing.png)"), ["图片文件不存在"])
        self.assertEqual(self.markdown("![流程](flow.svg)", name="other.md"), ["图片不在页面包内"])

    def test_alt_must_be_chinese(self):
        self.assertEqual(self.markdown("![](flow.svg)"), ["缺少替代文字"])
        self.assertEqual(self.markdown("![flow chart](flow.svg)"), ["替代文字不是中文"])
        self.assertEqual(self.markdown('<img src="flow.svg">'), ["缺少替代文字"])

    def test_ignores_images_in_code(self):
        self.assertEqual(self.markdown("```md\n![x](https://example.com/a.png)\n```\n`![x](a.png)`"), [])

    def test_svg_palette(self):
        svg = self.bundle / "flow.svg"
        svg.write_text('<svg><rect fill="#FFF" stroke="#4f5d75"/><path style="fill:none;stroke:#EB6C36"/>'
                       '<circle fill="url(#g)" stroke="currentColor"/><text fill="#123456"/></svg>')
        self.assertEqual(list(images.check_asset(svg, ALLOWED)), [("SVG 颜色不在 style.json 色板", "#123456")])
        shot = self.bundle / "screenshots/raw.svg"
        shot.write_text('<svg><rect fill="#123456"/></svg>')
        self.assertEqual(list(images.check_asset(shot, ALLOWED)), [])

    def test_raster_width(self):
        narrow, wide = self.bundle / "narrow.png", self.bundle / "wide.png"
        png(narrow, 800)
        png(wide, 2200)
        self.assertEqual(list(images.check_asset(narrow, ALLOWED)), [("位图宽度小于 1600px", "800")])
        self.assertEqual(list(images.check_asset(wide, ALLOWED)), [])
        jpeg = self.bundle / "photo.jpg"
        jpeg.write_bytes(b"\xff\xd8\xff\xe0\x00\x04\x00\x00\xff\xc0\x00\x11\x08" + struct.pack(">HH", 600, 1200) + b"\x00" * 12)
        self.assertEqual(list(images.check_asset(jpeg, ALLOWED)), [("位图宽度小于 1600px", "1200")])
        shot = self.bundle / "screenshots/small.png"
        png(shot, 400)
        self.assertEqual(list(images.check_asset(shot, ALLOWED)), [])


if __name__ == "__main__":
    unittest.main()
