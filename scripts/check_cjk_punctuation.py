"""检查中文正文里紧挨汉字的半角标点，应改用全角。"""

from pathlib import Path
import re
import sys

HAN = r"[㐀-䶿一-鿿豈-﫿]"
ASCII_PUNCTUATION = r"[\"(),:;!?]"
ADJACENT = re.compile(rf"(?<={HAN}){ASCII_PUNCTUATION}|{ASCII_PUNCTUATION}(?={HAN})")

FRONT_MATTER = re.compile(r"\A(---|\+\+\+)\n.*?\n\1[ \t]*(\n|\Z)", re.S)
FENCE = re.compile(r"^[ \t]*(`{3,}|~{3,})")
SKIPPED_INLINE = re.compile(
    r"<!--.*?-->"                    # HTML 注释
    r"|(`+).+?\1"                    # 行内代码
    r"|\{\{[<%].*?[%>]\}\}"          # Hugo 短代码
    r"|\]\([^)\s]*(\s+\"[^\"]*\")?\)"  # 链接目标与标题
    r"|<[A-Za-z/][^>]*>"             # HTML 标签及其属性
    r"|[a-z][a-z0-9+.-]*://[^\s)>\]]+",  # URL
    re.S,
)


def _blank(match):
    return re.sub(r"[^\n]", " ", match.group(0))


def mask(text):
    """把不检查的部分换成空格，保持行列位置不变。"""
    text = FRONT_MATTER.sub(_blank, text)
    lines = text.split("\n")
    fence = None
    for index, line in enumerate(lines):
        opened = FENCE.match(line)
        if fence:
            if opened and opened.group(1)[0] == fence[0] and len(opened.group(1)) >= len(fence):
                fence = None
            lines[index] = " " * len(line)
        elif opened:
            fence = opened.group(1)
            lines[index] = " " * len(line)
    return SKIPPED_INLINE.sub(_blank, "\n".join(lines))


def find_issues(text):
    issues = []
    for number, line in enumerate(mask(text).split("\n"), start=1):
        for match in ADJACENT.finditer(line):
            issues.append((number, match.start() + 1, match.group(0)))
    return issues


def main(paths):
    files = []
    for path in map(Path, paths):
        files.extend(sorted(path.rglob("*.md")) if path.is_dir() else [path])
    count = 0
    for file in files:
        text = file.read_text(encoding="utf-8")
        lines = text.split("\n")
        for line, column, char in find_issues(text):
            count += 1
            print(f"{file}:{line}:{column}: 半角 {char} 紧挨汉字，改用全角：{lines[line - 1].strip()}")
    if count:
        print(f"共 {count} 处", file=sys.stderr)
    return 1 if count else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["content"]))
