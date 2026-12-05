"""agents-md-sync command line: init, sync, check, lint."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .core import DEFAULT_SOURCE, DEFAULT_TARGETS, TARGETS, SourceError, check, init, lint, sync


def _targets(value: str) -> list[str]:
    keys = [k.strip().lower() for k in value.split(",") if k.strip()]
    bad = [k for k in keys if k not in TARGETS]
    if bad or not keys:
        raise argparse.ArgumentTypeError(f"unknown target(s) {bad or value!r}; choose from {', '.join(TARGETS)}")
    return keys


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="agents-md-sync", description="Keep AGENTS.md, CLAUDE.md, Cursor rules, and Copilot instructions in sync from one source file.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, helptext in [("init", "Create the source file (imports an existing AGENTS.md/CLAUDE.md if found)"),
                           ("sync", "Generate all target files from the source"),
                           ("check", "Exit 1 if any generated file is missing or stale (use in CI)"),
                           ("lint", "Lint the source for vague, empty, or oversized instructions")]:
        p = sub.add_parser(name, help=helptext)
        p.add_argument("--root", default=".", help="Project root (default: current directory)")
        p.add_argument("--source", default=DEFAULT_SOURCE, help=f"Source file (default: {DEFAULT_SOURCE})")
        if name in ("sync", "check"):
            p.add_argument("--targets", type=_targets, default=DEFAULT_TARGETS, help=f"Comma list from: {', '.join(TARGETS)} (default: {','.join(DEFAULT_TARGETS)})")
        if name == "lint":
            p.add_argument("--strict", action="store_true", help="Treat warnings as errors")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = Path(args.root).resolve()
    try:
        if args.command == "init":
            origin = init(root, args.source)
            print(f"created {args.source} (from {origin}). Edit it, then run: agents-md-sync sync")
            return 0
        if args.command == "sync":
            for target, status in sync(root, args.source, args.targets):
                print(f"{status:>9}  {target.path}")
            return 0
        if args.command == "check":
            problems = check(root, args.source, args.targets)
            for target, status in problems:
                print(f"{status:>9}  {target.path}", file=sys.stderr)
            if problems:
                print("out of sync: run `agents-md-sync sync` and commit the result", file=sys.stderr)
                return 1
            print("in sync")
            return 0
        if args.command == "lint":
            src = root / args.source
            if not src.is_file():
                raise SourceError(f"source file not found: {args.source}")
            project_files = {p.name for p in root.iterdir()}
            findings = lint(src.read_text(encoding="utf-8"), project_files=project_files)
            for f in findings:
                print(f"{args.source}:{f.line}: {f.severity} {f.code} {f.message}")
            errors = [f for f in findings if f.severity == "error"]
            failing = findings if args.strict else errors
            print(f"{len(errors)} error(s), {len(findings) - len(errors)} warning(s)")
            return 1 if failing else 0
    except SourceError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0
