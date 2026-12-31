#!/usr/bin/env python3
"""Review PR branches without touching the working tree.

For each branch/ref, compute the files actually introduced relative to the
merge-base with the base branch, check diff sanity (deletions, index.md,
metadata duplication), validate commit messages, and run the repository's
knowledge-base validator on a disposable copy of the base tree with the PR's
new files overlaid.

Usage:
    python review_pr.py <branch> [<branch> ...]
    python review_pr.py --base origin/main --tests <branch>
"""

from __future__ import annotations

import argparse
import io
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]  # scripts -> skill -> skills -> committer -> repo root


def git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.check_output(["git", *args], cwd=cwd).decode("utf-8", errors="replace")


def run(cmd: list[str], cwd: Path) -> int:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors="replace")
    out = (proc.stdout + proc.stderr).strip()
    for line in out.splitlines():
        print("    " + line)
    return proc.returncode


def extract_archive(ref: str, dest: Path) -> None:
    data = subprocess.check_output(["git", "archive", ref], cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        tar.extractall(dest)


def review_one(branch: str, base: str, tests: bool) -> bool:
    print(f"===== {branch} =====", flush=True)
    merge_base = git("merge-base", base, branch).strip()
    numstat = git("diff", "--numstat", f"{merge_base}..{branch}").splitlines()
    added = sum(int(l.split("\t")[0]) for l in numstat if l and not l.startswith("-"))
    deleted = sum(int(l.split("\t")[1]) for l in numstat if l and not l.startswith("-"))
    files = [l for l in git("diff", "--name-only", f"{merge_base}..{branch}").splitlines() if l]
    print(f"  base={merge_base[:12]}  files={len(files)}  +{added} -{deleted}")

    ok = True
    if deleted:
        print(f"  [WARN] {deleted} deleted lines relative to merge-base; inspect for stale base")
        ok = False
    indexes = [f for f in files if f.startswith("models/") and f.endswith("/index.md")]
    if indexes:
        print(f"  [FAIL] generated index.md submitted: {indexes}")
        ok = False
    if git("diff", "--shortstat", f"{base}..{branch}").strip().count("deletion"):
        print(f"  [WARN] branch would delete lines relative to {base} (stale base); rebase onto {base}")
        ok = False

    msg_rc = run([sys.executable, "scripts/check_commit_message.py",
                  "--kind", "commit", "--range", f"{base}..{branch}"], ROOT)
    if msg_rc != 0:
        ok = False

    with tempfile.TemporaryDirectory(prefix="pr_review_") as tmp:
        preview = Path(tmp) / "preview"
        extract_archive(base, preview)
        for f in files:
            blob = subprocess.check_output(["git", "show", f"{branch}:{f}"], cwd=ROOT)
            target = preview / f
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(blob)
        cmd = [sys.executable, "scripts/check_submission.py"]
        if tests:
            cmd.append("--tests")
        kb_rc = run(cmd, preview)
        if kb_rc != 0:
            ok = False

    print(f"  RESULT: {'PASS' if ok else 'NEEDS ATTENTION'}", flush=True)
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="origin/main")
    parser.add_argument("--tests", action="store_true", help="also run unit tests in preview")
    parser.add_argument("branches", nargs="+")
    args = parser.parse_args()
    results = [review_one(b, args.base, args.tests) for b in args.branches]
    print(f"\nSummary: {sum(results)}/{len(results)} clean")
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
