#!/usr/bin/env python3
"""Check whether site build/architecture changes also update the blog-tech-stack post."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

STACK_DOC_PATH = "content/posts/blog-tech-stack/index.md"
STACK_DOC_URL = "https://blog.panghuli.cn/posts/blog-tech-stack/"
SKIP_ENV_VAR = "SKIP_BLOG_STACK_DOC_CHECK"

EXACT_STACK_FILES = {
    "go.mod",
    "go.sum",
    "package.json",
    "package-lock.json",
    "Makefile",
}

STACK_DIR_PREFIXES = (
    "config/",
    "layouts/",
    "assets/js/",
    "assets/scss/",
    "workers/",
    ".github/workflows/",
    "scripts/",
    ".githooks/",
)

# Match real git commit invocations while ignoring SKIP_BLOG_STACK_DOC_CHECK=1 overrides.
GIT_COMMIT_RE = re.compile(r"(?:^|[;&|]\s*)(?:env\s+)?(?:[A-Z_][A-Z0-9_]*=\S+\s+)*git(?:\s+-C\s+\S+)?\s+commit\b")


def is_stack_file(path: str) -> bool:
    normalized = path.replace("\\", "/").lstrip("./")
    if normalized in EXACT_STACK_FILES:
        return True
    return normalized.startswith(STACK_DIR_PREFIXES)


def find_missing_stack_doc_updates(changed_files: list[str]) -> list[str]:
    normalized = [f.replace("\\", "/").lstrip("./") for f in changed_files if f.strip()]
    if STACK_DOC_PATH in normalized:
        return []
    return sorted({f for f in normalized if is_stack_file(f)})


def git_changed_files(repo_root: Path, staged_only: bool = True) -> list[str]:
    if staged_only:
        cmd = ["git", "-C", str(repo_root), "diff", "--cached", "--name-only", "--diff-filter=ACMRD"]
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if result.returncode != 0:
            return []
        return [line.strip() for line in result.stdout.splitlines() if line.strip()]

    cmd = ["git", "-C", str(repo_root), "status", "--porcelain"]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        return []
    files: list[str] = []
    for line in result.stdout.splitlines():
        if len(line) < 4:
            continue
        entry = line[3:].strip()
        if " -> " in entry:
            entry = entry.split(" -> ", 1)[1].strip()
        if entry:
            files.append(entry)
    return files


def format_reminder(stack_files: list[str]) -> str:
    preview = stack_files[:10]
    lines = [
        "[blog-tech-stack 提醒] 检测到本次改动涉及网站搭建流程 / 技术栈：",
        *[f"  - {item}" for item in preview],
    ]
    if len(stack_files) > len(preview):
        lines.append(f"  - ... 另有 {len(stack_files) - len(preview)} 个文件")
    lines.extend(
        [
            "",
            f"但尚未同步更新：{STACK_DOC_PATH}",
            f"线上文章：{STACK_DOC_URL}",
            "",
            "请先确认（或询问用户）是否需要同步更新这篇文章。",
            f"如果确认本次无需更新，请设置环境变量 {SKIP_ENV_VAR}=1 后重新提交：",
            f"  {SKIP_ENV_VAR}=1 git commit ...",
        ]
    )
    return "\n".join(lines)


def command_invokes_git_commit(command: str) -> bool:
    if not command:
        return False
    # Strip heredoc bodies so commit messages or scripts mentioning "git commit" don't false-positive.
    first_chunk = command.split("<<", 1)[0]
    if f"{SKIP_ENV_VAR}=1" in first_chunk:
        return False
    return bool(GIT_COMMIT_RE.search(first_chunk))


def handle_claude_pre_tool_use(repo_root: Path) -> int:
    raw = sys.stdin.read().strip()
    if not raw:
        return 0
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return 0
    command = payload.get("tool_input", {}).get("command", "")
    if not command_invokes_git_commit(command):
        return 0

    changed = git_changed_files(repo_root, staged_only=False)
    missing = find_missing_stack_doc_updates(changed)
    if not missing:
        return 0
    print(format_reminder(missing), file=sys.stderr)
    return 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--staged", action="store_true", help="Inspect staged git changes")
    parser.add_argument(
        "--claude-pre-tool-use",
        action="store_true",
        help="Run as a Claude Code PreToolUse hook reading JSON from stdin",
    )
    parser.add_argument(
        "--files",
        nargs="*",
        help="Explicit file paths to inspect (useful for testing or CI)",
    )
    args = parser.parse_args(argv)

    if os.environ.get(SKIP_ENV_VAR) == "1":
        return 0

    repo_root = Path(__file__).resolve().parent.parent

    if args.claude_pre_tool_use:
        return handle_claude_pre_tool_use(repo_root)

    if args.files is not None:
        changed = args.files
    else:
        changed = git_changed_files(repo_root, staged_only=args.staged)

    missing = find_missing_stack_doc_updates(changed)
    if not missing:
        return 0

    print(format_reminder(missing), file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
