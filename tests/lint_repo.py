#!/usr/bin/env python3
"""Static lint & security gate for agent-foreman repository."""
from __future__ import annotations

import ast
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("OpenAI/DeepSeek key", re.compile(r"\bsk-[a-zA-Z0-9]{20,}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{25,}\b")),
    ("Anthropic key", re.compile(r"\bsk-ant-[a-zA-Z0-9_-]{20,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
]

SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", ".foreman-worktrees", ".foreman-state"}


def check_python_syntax() -> list[str]:
    errors: list[str] = []
    for cur, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in files:
            if fn.endswith(".py"):
                full = os.path.join(cur, fn)
                rel = os.path.relpath(full, ROOT)
                try:
                    with open(full, encoding="utf-8") as f:
                        src = f.read()
                    ast.parse(src, filename=rel)
                except SyntaxError as err:
                    errors.append(f"Python syntax error in {rel}:{err.lineno}: {err.msg}")
    return errors


def check_json_files() -> list[str]:
    errors: list[str] = []
    for rel in ("agents.json", os.path.join("examples", "profiles.example.json")):
        full = os.path.join(ROOT, rel)
        if not os.path.isfile(full):
            errors.append(f"Missing required JSON file: {rel}")
            continue
        try:
            with open(full, encoding="utf-8") as f:
                data = json.load(f)
            if rel == "agents.json":
                if not isinstance(data, list) or not data:
                    errors.append("agents.json must be a non-empty JSON array")
                for idx, item in enumerate(data):
                    for key in ("id", "label", "driver", "find"):
                        if key not in item:
                            errors.append(f"agents.json item #{idx} missing `{key}`")
        except ValueError as err:
            errors.append(f"Invalid JSON in {rel}: {err}")
    return errors


def check_skill_md() -> list[str]:
    errors: list[str] = []
    skill_path = os.path.join(ROOT, "SKILL.md")
    if not os.path.isfile(skill_path):
        return ["Missing SKILL.md"]
    with open(skill_path, encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        errors.append("SKILL.md missing YAML frontmatter block")
    else:
        fm = m.group(1)
        if "name:" not in fm or "description:" not in fm:
            errors.append("SKILL.md frontmatter must include `name` and `description`")
    for link in re.findall(r"\]\((?!https?://)([^)#]+)\)", text):
        target = os.path.join(ROOT, link)
        if not os.path.exists(target):
            errors.append(f"SKILL.md references non-existent relative path: {link}")
    return errors


def check_no_secrets() -> list[str]:
    errors: list[str] = []
    for cur, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in files:
            if fn.endswith((".pyc", ".png", ".jpg", ".ico")):
                continue
            full = os.path.join(cur, fn)
            rel = os.path.relpath(full, ROOT)
            try:
                with open(full, encoding="utf-8", errors="ignore") as f:
                    content = f.read()
            except OSError:
                continue
            for label, pat in SECRET_PATTERNS:
                if hit := pat.search(content):
                    errors.append(f"Potential secret ({label}) detected in {rel}: {hit.group(0)[:10]}...")
    return errors


def main() -> int:
    problems = (
        check_python_syntax()
        + check_json_files()
        + check_skill_md()
        + check_no_secrets()
    )
    if problems:
        for p in problems:
            print(f"[LINT FAIL] {p}", file=sys.stderr)
        return 1
    print("[LINT OK] Syntax, JSON schemas, SKILL.md frontmatter/links, and secret scan passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
