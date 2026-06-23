"""tabledoc CLI — profile a CSV into a data-quality report."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .__version__ import __version__
from .profile import profile_table
from .report import to_json, to_markdown


def _read(path: str) -> tuple[str, str]:
    if path == "-":
        return sys.stdin.read(), "stdin"
    return Path(path).read_text(encoding="utf-8"), Path(path).name


def cmd_profile(args: argparse.Namespace) -> int:
    text, src = _read(args.path)
    table = profile_table(text, source=src, sample=args.sample)
    out = to_json(table) if args.json else to_markdown(table)
    if args.out:
        Path(args.out).write_text(out + "\n", encoding="utf-8")
        print(f"Wrote {args.out}")
    else:
        print(out)
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    text, src = _read(args.path)
    table = profile_table(text, source=src, sample=args.sample)
    types: dict[str, int] = {}
    for c in table.columns:
        types[c.dtype] = types.get(c.dtype, 0) + 1
    flagged = sum(1 for c in table.columns if c.flags)
    print(f"source:  {table.source}")
    print(f"rows:    {table.n_rows}")
    print(f"columns: {table.n_cols}")
    print(f"types:   " + ", ".join(f"{k}:{v}" for k, v in sorted(types.items())))
    print(f"flagged: {flagged} column(s)")
    return 0


def cmd_version(_: argparse.Namespace) -> int:
    print(f"tabledoc {__version__}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="tabledoc",
                                description="Profile a CSV into a data-quality report (types, missingness, flags)")
    p.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command")

    pp = sub.add_parser("profile", help="Profile a CSV (path or '-' for stdin)")
    pp.add_argument("path")
    fmt = pp.add_mutually_exclusive_group()
    fmt.add_argument("--md", action="store_true", help="Markdown report (default)")
    fmt.add_argument("--json", action="store_true", help="JSON")
    pp.add_argument("--sample", type=int, default=None, help="Profile only the first N data rows")
    pp.add_argument("--out", default="", help="Write the report to this path")
    pp.set_defaults(func=cmd_profile)

    ps = sub.add_parser("stats", help="Print quick counts for a CSV")
    ps.add_argument("path")
    ps.add_argument("--sample", type=int, default=None)
    ps.set_defaults(func=cmd_stats)

    sub.add_parser("version", help="Print version").set_defaults(func=cmd_version)
    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if not getattr(args, "command", None):
        parser.print_help()
        sys.exit(0)
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
