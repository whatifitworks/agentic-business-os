#!/usr/bin/env python3
"""Parked threads: notes that let a thread stop now and continue later, here or on another machine.

A parked thread is one Markdown file in state/parked-threads/<name>.md. Its
frontmatter says who holds it now (status, machine, time); its body is the
handoff note the thread wrote. The park-thread, continue-parked-thread and
clear-parked-thread skills write and read these files; this tool does the
parts that must not depend on a model's judgment.

The machine name comes from AGENTIC_OS_MACHINE when set, else the short host name.

Usage:
    python3 system/tools/parked_threads.py list
    python3 system/tools/parked_threads.py mark <name> parked|continued
    python3 system/tools/parked_threads.py clear <name>
    python3 system/tools/parked_threads.py unpushed [--projects-root <folder>]
"""

from __future__ import annotations

import argparse
import os
import re
import socket
import subprocess
from datetime import datetime
from pathlib import Path

NOTES_REL = "state/parked-threads"
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,48}$")
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.S)
SKIP_DIRS = {"node_modules", "vendor", "build", "DerivedData", ".venv", "venv", "Pods"}


def machine_name() -> str:
    return os.environ.get("AGENTIC_OS_MACHINE") or socket.gethostname().split(".")[0] or "unknown"


def notes_dir(root: Path) -> Path:
    return root / NOTES_REL


def read_note(path: Path) -> tuple[dict[str, str], str]:
    """Frontmatter as a dict, and the body."""
    text = path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}, text
    fields = {}
    for line in match.group(1).splitlines():
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip()] = value.strip()
    return fields, text[match.end():]


def write_note(path: Path, fields: dict[str, str], body: str) -> None:
    head = "\n".join(f"{key}: {value}" for key, value in fields.items())
    path.write_text(f"---\n{head}\n---\n{body}", encoding="utf-8")


def list_notes(root: Path) -> list[dict[str, str]]:
    rows = []
    for path in sorted(notes_dir(root).glob("*.md")):
        fields, _ = read_note(path)
        rows.append({"name": path.stem, **fields})
    return sorted(rows, key=lambda row: row.get("updated_at", ""), reverse=True)


def mark(root: Path, name: str, status: str, now: datetime, machine: str) -> Path:
    """Record who holds the thread now, and add a line to its history."""
    path = notes_dir(root) / f"{name}.md"
    fields, body = read_note(path)
    stamp = now.strftime("%Y-%m-%d %H:%M")
    fields.update({"status": status, "machine": machine, "updated_at": stamp})
    line = f"- {stamp}: {status} on {machine}"
    if "## History" in body:
        body = body.rstrip("\n") + f"\n{line}\n"
    else:
        body = body.rstrip("\n") + f"\n\n## History\n\n{line}\n"
    write_note(path, fields, body)
    return path


def clear(root: Path, name: str) -> bool:
    """Remove a finished thread's note. Git history keeps it. False when there is none."""
    path = notes_dir(root) / f"{name}.md"
    if not path.exists():
        return False
    path.unlink()
    return True


def _git(cwd: Path, *args: str) -> str:
    env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0"}
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, env=env).stdout.strip()


def find_repos(projects_root: Path, max_depth: int = 3) -> list[Path]:
    """Git checkouts (main working trees) under projects_root, at most max_depth folders down."""
    repos: list[Path] = []

    def walk(folder: Path, depth: int) -> None:
        if (folder / ".git").is_dir():
            repos.append(folder)
            return
        if depth >= max_depth:
            return
        try:
            children = sorted(p for p in folder.iterdir() if p.is_dir() and not p.is_symlink())
        except OSError:
            return
        for child in children:
            if child.name.startswith(".") or child.name in SKIP_DIRS:
                continue
            walk(child, depth + 1)

    walk(projects_root, 0)
    return repos


def checkouts(repo: Path) -> list[tuple[Path, str]]:
    """The repo's main checkout and its linked worktrees, with their branch names."""
    result: list[tuple[Path, str]] = []
    path: Path | None = None
    branch = ""
    for line in _git(repo, "worktree", "list", "--porcelain").splitlines() + [""]:
        if line.startswith("worktree "):
            path, branch = Path(line[len("worktree "):]), ""
        elif line.startswith("branch "):
            branch = line[len("branch "):].removeprefix("refs/heads/")
        elif not line and path is not None:
            if path.exists():
                result.append((path, branch))
            path = None
    return result or [(repo, _git(repo, "branch", "--show-current"))]


def unpushed(projects_root: Path) -> list[str]:
    """Checkouts whose work is not on the remote: uncommitted files or commits not pushed.

    A branch that was squash-merged and deleted on the remote still shows its old
    commits here. The thread that parks decides which lines are its own.
    """
    lines = []
    for repo in find_repos(projects_root):
        for path, branch in checkouts(repo):
            dirty = len(_git(path, "status", "--porcelain").splitlines())
            # Commits on this checkout that no remote branch has, as far as this machine knows.
            local_only = _git(path, "rev-list", "--count", "HEAD", "--not", "--remotes")
            problems = []
            if dirty:
                problems.append(f"{dirty} uncommitted files")
            if local_only not in ("", "0"):
                problems.append(f"{local_only} commits not pushed")
            if problems:
                lines.append(f"{path} [{branch or 'no branch'}]: {', '.join(problems)}")
    return lines


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=".", help="workspace root (default: current folder)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="parked threads, newest first")
    mark_parser = sub.add_parser("mark", help="record who holds a thread now")
    mark_parser.add_argument("name")
    mark_parser.add_argument("status", choices=["parked", "continued"])
    clear_parser = sub.add_parser("clear", help="remove a finished thread's note")
    clear_parser.add_argument("name")
    unpushed_parser = sub.add_parser("unpushed", help="checkouts with work that is not pushed")
    unpushed_parser.add_argument("--projects-root", help="folder holding the project repos (default: the workspace's parent folder)")
    args = parser.parse_args()
    root = Path(args.root).resolve()

    if args.command == "list":
        rows = list_notes(root)
        if not rows:
            print("No parked threads.")
            return 0
        for row in rows:
            print(f"{row['name']}  |  {row.get('status', '?')} on {row.get('machine', '?')}, "
                  f"{row.get('updated_at', '?')}  |  {row.get('summary', '')}")
        return 0

    if args.command in ("mark", "clear") and not NAME_RE.match(args.name):
        parser.error("name: lowercase letters, digits and dashes only")

    if args.command == "mark":
        if not (notes_dir(root) / f"{args.name}.md").exists():
            print(f"No parked thread named {args.name}. Run `list` to see the names.")
            return 1
        machine = machine_name()
        mark(root, args.name, args.status, datetime.now(), machine)
        print(f"{args.name}: {args.status} on {machine}")
        return 0

    if args.command == "clear":
        if not clear(root, args.name):
            print(f"No parked thread named {args.name}. Run `list` to see the names.")
            return 1
        print(f"{args.name}: cleared")
        return 0

    projects_root = Path(args.projects_root).expanduser().resolve() if args.projects_root else root.parent
    lines = unpushed(projects_root)
    if not lines:
        print("Everything is committed and pushed.")
        return 0
    print("Not pushed yet:")
    for line in lines:
        print(f"- {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
