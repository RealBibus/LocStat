from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

# ext -> (Language name, single-line comment prefixes, block comment pair or None)
LANGUAGES = {
    ".py":    ("Python",            ["#"],        ('"""', '"""')),
    ".js":    ("JavaScript",        ["//"],       ("/*", "*/")),
    ".jsx":   ("JavaScript React",  ["//"],       ("/*", "*/")),
    ".ts":    ("TypeScript",        ["//"],       ("/*", "*/")),
    ".tsx":   ("TypeScript React",  ["//"],       ("/*", "*/")),
    ".java":  ("Java",              ["//"],       ("/*", "*/")),
    ".c":     ("C",                 ["//"],       ("/*", "*/")),
    ".h":     ("C/C++ Header",      ["//"],       ("/*", "*/")),
    ".cpp":   ("C++",               ["//"],       ("/*", "*/")),
    ".hpp":   ("C++ Header",        ["//"],       ("/*", "*/")),
    ".cs":    ("C#",                ["//"],       ("/*", "*/")),
    ".go":    ("Go",                ["//"],       ("/*", "*/")),
    ".rs":    ("Rust",              ["//"],       ("/*", "*/")),
    ".rb":    ("Ruby",              ["#"],        None),
    ".php":   ("PHP",               ["//", "#"],  ("/*", "*/")),
    ".swift": ("Swift",             ["//"],       ("/*", "*/")),
    ".kt":    ("Kotlin",            ["//"],       ("/*", "*/")),
    ".scala": ("Scala",             ["//"],       ("/*", "*/")),
    ".sh":    ("Shell",             ["#"],        None),
    ".bash":  ("Shell",             ["#"],        None),
    ".zsh":   ("Shell",             ["#"],        None),
    ".html":  ("HTML",              [],           ("<!--", "-->")),
    ".css":   ("CSS",               [],           ("/*", "*/")),
    ".scss":  ("SCSS",              ["//"],       ("/*", "*/")),
    ".sql":   ("SQL",               ["--"],       ("/*", "*/")),
    ".lua":   ("Lua",               ["--"],       None),
    ".r":     ("R",                 ["#"],        None),
    ".md":    ("Markdown",          [],           None),
    ".json":  ("JSON",              [],           None),
    ".yaml":  ("YAML",              ["#"],        None),
    ".yml":   ("YAML",              ["#"],        None),
    ".toml":  ("TOML",              ["#"],        None),
}

DEFAULT_EXCLUDES = {
    ".git", ".hg", ".svn",
    "node_modules", "venv", ".venv", "env",
    "__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache",
    "dist", "build", "out", "bin", "obj", "target",
    ".next", ".nuxt", ".svelte-kit",
    ".idea", ".vscode", "vendor",
    "coverage", ".coverage", "htmlcov", ".tox",
}


@dataclass
class FileStats:
    path: Path
    language: str
    total: int = 0
    blank: int = 0
    comment: int = 0
    code: int = 0


def analyze_file(path: Path):
    ext = path.suffix.lower()
    lang = LANGUAGES.get(ext)
    if lang is None:
        return None

    language, line_comments, block = lang
    stats = FileStats(path=path, language=language)

    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None

    in_block = False
    for raw in text.splitlines():
        stats.total += 1
        line = raw.strip()

        if not line:
            stats.blank += 1
            continue

        is_comment = False

        if block:
            start, end = block
            if in_block:
                is_comment = True
                if end in line:
                    in_block = False
                continue
            idx = line.find(start)
            if idx != -1:
                after = line[idx + len(start):]
                before = line[:idx].strip()
                if end in after:
                    is_comment = before == ""
                else:
                    in_block = True
                    is_comment = before == ""

        if not is_comment:
            for prefix in line_comments:
                if line.startswith(prefix):
                    is_comment = True
                    break

        if is_comment:
            stats.comment += 1
        else:
            stats.code += 1

    return stats


def iter_files(root: Path, excludes, extra_excludes=(), include_exts=None):
    skip = set(excludes) | set(extra_excludes)
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip]
        for name in filenames:
            p = Path(dirpath) / name
            if include_exts and p.suffix.lower() not in include_exts:
                continue
            yield p


def count_project(root, excludes=None, extra_excludes=(), include_exts=None):
    root = Path(root).resolve()
    excludes = set(DEFAULT_EXCLUDES) if excludes is None else set(excludes)
    files = []
    for p in iter_files(root, excludes, extra_excludes, include_exts):
        stats = analyze_file(p)
        if stats is not None and stats.total > 0:
            files.append(stats)
    return files


def summarize(files):
    by_lang = {}
    for f in files:
        agg = by_lang.setdefault(
            f.language,
            {"files": 0, "total": 0, "blank": 0, "comment": 0, "code": 0},
        )
        agg["files"] += 1
        agg["total"] += f.total
        agg["blank"] += f.blank
        agg["comment"] += f.comment
        agg["code"] += f.code
    return by_lang