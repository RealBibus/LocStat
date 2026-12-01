import argparse
import json
import sys
from pathlib import Path

from .counter import LANGUAGES, count_project, summarize


def format_table(rows):
    headers = ["Language", "Files", "Total", "Code", "Comments", "Blank"]
    data = [headers] + rows
    widths = [max(len(str(r[i])) for r in data) for i in range(len(headers))]

    def fmt(row):
        cells = []
        for i, c in enumerate(row):
            s = str(c)
            cells.append(s.ljust(widths[i]) if i == 0 else s.rjust(widths[i]))
        return "  ".join(cells)

    out = [fmt(headers), "  ".join("-" * w for w in widths)]
    out.extend(fmt(r) for r in rows)
    return "\n".join(out)


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="locstat",
        description="Count lines of code and script files in a project.",
    )
    p.add_argument("path", nargs="?", default=".", help="Project root (default: .)")
    p.add_argument("-e", "--exclude", action="append", default=[], metavar="NAME",
                   help="Extra folder name to exclude (repeatable)")
    p.add_argument("--ext", action="append", default=[], metavar=".EXT",
                   help="Only count these extensions (repeatable)")
    p.add_argument("--no-default-excludes", action="store_true",
                   help="Disable built-in exclusion list")
    p.add_argument("--files", action="store_true", help="Show per-file breakdown")
    p.add_argument("--json", action="store_true", help="Print JSON")
    p.add_argument("--list-langs", action="store_true", help="List supported extensions")
    args = p.parse_args(argv)

    if args.list_langs:
        for ext, (name, _, _) in sorted(LANGUAGES.items()):
            print(f"{ext:<8} {name}")
        return 0

    root = Path(args.path)
    if not root.is_dir():
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2

    excludes = set() if args.no_default_excludes else None
    include_exts = (
        {e if e.startswith(".") else "." + e for e in (x.lower() for x in args.ext)}
        or None
    )

    files = count_project(
        root,
        excludes=excludes,
        extra_excludes=args.exclude,
        include_exts=include_exts,
    )

    if not files:
        print("No code files found.")
        return 0

    if args.files:
        for f in sorted(files, key=lambda x: str(x.path)):
            rel = f.path.relative_to(root.resolve())
            print(f"{f.total:>7} {f.code:>7} {f.comment:>7} {f.blank:>7}  {rel}")
        print()

    by_lang = summarize(files)
    rows = [
        [lang, s["files"], s["total"], s["code"], s["comment"], s["blank"]]
        for lang, s in sorted(by_lang.items(), key=lambda kv: -kv[1]["code"])
    ]

    total_files = sum(s["files"] for s in by_lang.values())
    total = sum(s["total"] for s in by_lang.values())
    code = sum(s["code"] for s in by_lang.values())
    comment = sum(s["comment"] for s in by_lang.values())
    blank = sum(s["blank"] for s in by_lang.values())

    if args.json:
        print(json.dumps({
            "languages": by_lang,
            "totals": {
                "files": total_files, "total": total,
                "code": code, "comment": comment, "blank": blank,
            },
        }, indent=2, ensure_ascii=False))
        return 0

    rows.append(["TOTAL", total_files, total, code, comment, blank])
    print(format_table(rows))
    print()
    print(f"Scripts: {total_files}   Lines: {total}   Code: {code}   "
          f"Comments: {comment}   Blank: {blank}")
    return 0


if __name__ == "__main__":
    sys.exit(main())