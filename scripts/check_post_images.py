"""检查文章配图：放在页面包内、中文替代文字、SVG 配色、位图宽度。规则见 docs/figures.md。"""

from pathlib import Path
import json
import re
import struct
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
BASELINE = Path(__file__).with_suffix(".baseline")
MIN_WIDTH = 1600
HAN = re.compile(r"[㐀-䶿一-鿿]")
FRONT_MATTER = re.compile(r"\A(---|\+\+\+)\n.*?\n\1[ \t]*(\n|\Z)", re.S)
FENCED_CODE = re.compile(r"^[ \t]*(`{3,}|~{3,}).*?^[ \t]*\1[ \t]*$", re.S | re.M)
INLINE_CODE = re.compile(r"(`+).+?\1", re.S)
MARKDOWN_IMAGE = re.compile(r"!\[((?:[^\]\\]|\\.)*)\]\(\s*<?([^\s)>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
HTML_IMAGE = re.compile(r"<img\b[^>]*>", re.I)
ATTRIBUTE = re.compile(r"""([a-z-]+)\s*=\s*("[^"]*"|'[^']*'|[^\s>]+)""", re.I)
SVG_PAINT = re.compile(r"""\b(fill|stroke)\s*(?:=\s*["']|:\s*)([^"';}]+)""", re.I)
FREE_PAINTS = {"none", "transparent", "currentcolor", "inherit"}


def palette(style=ROOT / "assets/figures/style.json"):
    return {normalize(value) for value in json.loads(style.read_text())["palette"].values()}


def normalize(color):
    color = color.strip().lower()
    if re.fullmatch(r"#[0-9a-f]{3}", color):
        color = "#" + "".join(c * 2 for c in color[1:])
    return color


def is_screenshot(path):
    return "screenshots" in path.parts


def images_in(text):
    text = FRONT_MATTER.sub("", text)
    text = FENCED_CODE.sub("", text)
    text = INLINE_CODE.sub("", text)
    for match in MARKDOWN_IMAGE.finditer(text):
        yield match.group(2), match.group(1)
    for tag in HTML_IMAGE.finditer(text):
        attributes = {k.lower(): v.strip("\"'") for k, v in ATTRIBUTE.findall(tag.group(0))}
        yield attributes.get("src", ""), attributes.get("alt", "")


def check_markdown(file):
    bundle = file.parent if file.name == "index.md" else None
    for src, alt in images_in(file.read_text(encoding="utf-8")):
        if not alt.strip():
            yield "缺少替代文字", src
        elif not HAN.search(alt):
            yield "替代文字不是中文", src
        if re.match(r"^([a-z][a-z0-9+.-]*:)?//", src, re.I):
            yield "外链图片", src
            continue
        target = unquote(src.split("#")[0].split("?")[0])
        if bundle is None or target.startswith("/"):
            yield "图片不在页面包内", src
        elif not (bundle / target).resolve().is_relative_to(bundle.resolve()):
            yield "图片不在页面包内", src
        elif not (bundle / target).is_file():
            yield "图片文件不存在", src


def svg_colors(text):
    for _, value in SVG_PAINT.findall(text):
        value = value.strip()
        if value.lower() in FREE_PAINTS or value.lower().startswith("url("):
            continue
        yield normalize(value)


def raster_width(path):
    data = path.read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">I", data[16:20])[0]
    if data[:2] == b"\xff\xd8":
        index = 2
        while index + 9 < len(data):
            marker, length = data[index + 1], struct.unpack(">H", data[index + 2:index + 4])[0]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                return struct.unpack(">H", data[index + 7:index + 9])[0]
            index += 2 + length
    return None


def check_asset(file, allowed):
    if is_screenshot(file):
        return
    suffix = file.suffix.lower()
    if suffix == ".svg":
        for color in sorted(set(svg_colors(file.read_text(encoding="utf-8", errors="replace"))) - allowed):
            yield "SVG 颜色不在 style.json 色板", color
    elif suffix in (".png", ".jpg", ".jpeg"):
        width = raster_width(file)
        if width is not None and width < MIN_WIDTH:
            yield f"位图宽度小于 {MIN_WIDTH}px", str(width)


def find_issues(content_root, allowed):
    issues = []
    for file in sorted(content_root.rglob("*")):
        if file.suffix == ".md":
            checks = check_markdown(file)
        elif file.suffix.lower() in (".svg", ".png", ".jpg", ".jpeg"):
            checks = check_asset(file, allowed)
        else:
            continue
        for rule, detail in checks:
            issues.append(f"{file.relative_to(content_root.parent)}\t{rule}\t{detail}")
    return issues


def main(argv):
    update = "--update-baseline" in argv
    issues = find_issues(ROOT / "content", palette())
    if update:
        BASELINE.write_text("".join(f"{issue}\n" for issue in sorted(set(issues))), encoding="utf-8")
        print(f"已写入 {len(set(issues))} 条存量问题到 {BASELINE.relative_to(ROOT)}")
        return 0
    known = set(BASELINE.read_text(encoding="utf-8").splitlines()) if BASELINE.exists() else set()
    new = sorted(set(issues) - known)
    stale = sorted(known - set(issues))
    for issue in new:
        print(f"新增问题：{issue}")
    for issue in stale:
        print(f"基线里的问题已修复，从 {BASELINE.name} 删除这一行：{issue}")
    print(f"图片检查：存量 {len(known & set(issues))} 条，新增 {len(new)} 条，已修复未删 {len(stale)} 条", file=sys.stderr)
    return 1 if new or stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
