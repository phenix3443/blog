#!/usr/bin/env python3
"""Translate Hugo Chinese posts (index.md) into English (index.en.md).

Supports local subscription CLIs (claude / codex) for zero extra API cost
and OpenAI-compatible HTTP APIs (TRANSLATE_API_KEY / OPENAI_API_KEY) in CI.
Tracks source content SHA-256 in front matter so unchanged posts are skipped.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request

FRONT_MATTER_RE = re.compile(r"\A---\n(.*?)\n---\n?(.*)\Z", re.S)
SHA_LINE_RE = re.compile(r"^translation_source_sha256:\s*([0-9a-f]{64})\s*$", re.M)

SYSTEM_PROMPT = """You are a senior technical editor translating a Chinese engineering blog post into idiomatic, natural English for a Hugo (FixIt theme) site.

Strict rules:
1. Return ONLY the complete translated Markdown document starting with `---` front matter. No preamble, no wrapping markdown fences.
2. In YAML front matter:
   - Translate `title`, `description`, and `categories` into concise, natural English.
   - Keep `slug`, `date`, `draft`, `comment`, `toc`, `reward`, `math`, `series`, `tags`, `images` UNCHANGED.
   - Do NOT remove or alter any existing YAML keys.
3. In the Markdown body:
   - Preserve ALL Markdown headings, lists, tables, footnotes, HTML tags, Hugo shortcodes, URLs, relative image paths, inline code, and fenced code blocks verbatim.
   - Inside Mermaid diagrams, preserve all Mermaid syntax/node IDs/arrows verbatim and translate only human-readable Chinese labels into concise English (keep quotes if a label contains parentheses or punctuation).
   - Keep technical terms, CLI commands, file paths, identifiers, and product names accurate and untranslated.
   - Write crisp, native engineering English (no literal translationese)."""


def source_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def target_path_for(source: Path) -> Path:
    if source.name == "index.md":
        return source.with_name("index.en.md")
    return source.with_suffix(".en.md")


def existing_source_sha(target: Path) -> str | None:
    if not target.is_file():
        return None
    m = FRONT_MATTER_RE.match(target.read_text(encoding="utf-8"))
    if not m:
        return None
    sha_m = SHA_LINE_RE.search(m.group(1))
    return sha_m.group(1) if sha_m else None


def inject_translation_metadata(markdown: str, sha: str) -> str:
    cleaned = markdown.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"\A```[a-zA-Z0-9_-]*\n", "", cleaned)
        cleaned = re.sub(r"\n```\Z", "", cleaned).strip()
    m = FRONT_MATTER_RE.match(cleaned)
    if not m:
        raise ValueError("Translated output is missing YAML front matter delimited by ---")
    fm, body = m.group(1), m.group(2)
    fm_lines = [
        line
        for line in fm.splitlines()
        if not line.startswith("translation_source_sha256:")
    ]
    if not any(line.startswith("disclaimer:") for line in fm_lines):
        fm_lines.append("disclaimer:")
        fm_lines.append("  type: ai-translated")
    fm_lines.append(f"translation_source_sha256: {sha}")
    return "---\n" + "\n".join(fm_lines) + "\n---\n\n" + body.lstrip("\n").rstrip() + "\n"


def _translate_via_claude(source_text: str) -> str:
    prompt = f"{SYSTEM_PROMPT}\n\n---\nSource Chinese Hugo post:\n\n{source_text}"
    res = subprocess.run(
        ["claude", "-p", prompt],
        text=True,
        capture_output=True,
        check=True,
        timeout=300,
    )
    return res.stdout


def _translate_via_codex(source_text: str) -> str:
    prompt = f"{SYSTEM_PROMPT}\n\n---\nSource Chinese Hugo post:\n\n{source_text}"
    res = subprocess.run(
        ["codex", "exec", "--skip-git-repo-check", prompt],
        text=True,
        capture_output=True,
        check=True,
        timeout=300,
    )
    return res.stdout


def _translate_via_openai_api(source_text: str) -> str:
    api_key = os.environ.get("TRANSLATE_API_KEY") or os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("TRANSLATE_API_KEY or OPENAI_API_KEY is not set")
    base_url = (
        os.environ.get("TRANSLATE_API_BASE")
        or os.environ.get("OPENAI_BASE_URL")
        or "https://api.openai.com/v1"
    ).rstrip("/")
    model = os.environ.get("TRANSLATE_MODEL") or "gpt-4.1-mini"
    payload = json.dumps(
        {
            "model": model,
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": source_text},
            ],
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"Translation API HTTP {exc.code}: {detail}") from exc
    return data["choices"][0]["message"]["content"]


def select_provider(requested: str) -> str:
    if requested != "auto":
        return requested
    if os.environ.get("TRANSLATE_API_KEY") or os.environ.get("OPENAI_API_KEY"):
        return "openai"
    if shutil.which("claude"):
        return "claude"
    if shutil.which("codex"):
        return "codex"
    raise RuntimeError(
        "No translation provider available. Set TRANSLATE_API_KEY/OPENAI_API_KEY or install claude/codex CLI."
    )


def translate_markdown(source_text: str, provider: str) -> str:
    chosen = select_provider(provider)
    if chosen == "claude":
        return _translate_via_claude(source_text)
    if chosen == "codex":
        return _translate_via_codex(source_text)
    if chosen == "openai":
        return _translate_via_openai_api(source_text)
    raise ValueError(f"Unsupported provider: {chosen}")


def discover_changed_posts(base_ref: str, repo_root: Path) -> list[Path]:
    res = subprocess.run(
        ["git", "-C", str(repo_root), "diff", "--name-only", "--diff-filter=AM", f"{base_ref}..HEAD"],
        text=True,
        capture_output=True,
        check=True,
    )
    out: list[Path] = []
    for line in res.stdout.splitlines():
        p = repo_root / line.strip()
        if (
            line.startswith("content/posts/")
            and line.endswith(".md")
            and not line.endswith(".en.md")
            and p.is_file()
        ):
            out.append(p)
    return out


def discover_untranslated_posts(repo_root: Path, limit: int) -> list[Path]:
    posts_dir = repo_root / "content" / "posts"
    candidates = sorted(
        (
            p
            for p in posts_dir.rglob("*.md")
            if not p.name.endswith(".en.md") and p.name != "_index.md"
        ),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    selected: list[Path] = []
    for src in candidates:
        text = src.read_text(encoding="utf-8")
        if re.search(r"^draft:\s*true\s*$", text, re.M):
            continue
        tgt = target_path_for(src)
        if existing_source_sha(tgt) == source_sha256(text):
            continue
        selected.append(src)
        if len(selected) >= limit:
            break
    return selected


def translate_file(source: Path, provider: str, force: bool = False, dry_run: bool = False) -> bool:
    text = source.read_text(encoding="utf-8")
    sha = source_sha256(text)
    target = target_path_for(source)
    if not force and existing_source_sha(target) == sha:
        print(f"skip (up-to-date): {target}")
        return False
    if dry_run:
        print(f"would translate: {source} -> {target}")
        return True
    translated = translate_markdown(text, provider)
    final_doc = inject_translation_metadata(translated, sha)
    target.write_text(final_doc, encoding="utf-8")
    print(f"translated: {source} -> {target}")
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Translate Hugo Chinese posts into index.en.md")
    parser.add_argument("files", nargs="*", help="Specific Chinese markdown files to translate")
    parser.add_argument("--changed", metavar="BASE_REF", help="Translate posts added/modified since BASE_REF")
    parser.add_argument("--batch", action="store_true", help="Translate untranslated published posts")
    parser.add_argument("--limit", type=int, default=5, help="Max posts to translate in --batch mode")
    parser.add_argument(
        "--provider",
        choices=["auto", "claude", "codex", "openai"],
        default="auto",
        help="Translation backend (default: auto)",
    )
    parser.add_argument("--force", action="store_true", help="Re-translate even when SHA matches")
    parser.add_argument("--dry-run", action="store_true", help="List files without translating")
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parents[1]
    targets: list[Path] = [Path(f).resolve() for f in args.files]
    if args.changed:
        targets.extend(discover_changed_posts(args.changed, repo_root))
    if args.batch:
        targets.extend(discover_untranslated_posts(repo_root, args.limit))

    deduped = list(dict.fromkeys(targets))
    if not deduped:
        print("No posts to translate.")
        return 0

    changed_count = 0
    for src in deduped:
        if translate_file(src, provider=args.provider, force=args.force, dry_run=args.dry_run):
            changed_count += 1
    print(f"done: {changed_count} file(s) processed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
