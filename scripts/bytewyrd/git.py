"""The work tree and its index, through the git command: the top level, the
project's name, the index entries, a blob's bytes (in the index or at a
ref), a ref's file names, and whether the tree is dirty.

Contract: docs/rfcs/2026-11-09-scaffold-and-drift.md, Appendix B2.
"""

import os
import subprocess
from typing import Any, NamedTuple

from bytewyrd import cli

MAX_BLOB: int = 1 << 20  # blob() reads index entries of at most 1 MiB


class Entry(NamedTuple):
    """One index entry, as `git ls-files -s -z` lists it."""

    mode: str
    oid: str
    stage: int
    path: str


def _git(cwd: str | None, *args: str, input: bytes | None = None) -> subprocess.CompletedProcess[bytes]:
    """Run git (with -C CWD unless CWD is None); BwError if git can't start."""
    cmd = ["git"] + (["-C", cwd] if cwd is not None else []) + list(args)
    io: dict[str, Any] = {"input": input} if input is not None else {"stdin": subprocess.DEVNULL}
    try:
        return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **io)
    except OSError as e:
        raise cli.BwError("cannot run git: %s" % (e.strerror or e)) from e


def _line(data: bytes) -> str:
    """Bytes of one line of git output, without its final newline, as a str."""
    if data.endswith(b"\n"):
        data = data[:-1]
    return os.fsdecode(data)


def root() -> str:
    """The top level of the work tree that contains the current directory."""
    proc = _git(None, "rev-parse", "--show-toplevel")
    if proc.returncode != 0 or not proc.stdout.strip():
        raise cli.BwError("not inside a git work tree")
    return _line(proc.stdout)


def project_name(root: str) -> str:
    """The project's name: the basename of the parent of the git common dir.

    In a linked worktree the top level is the worktree's own directory, while
    the common dir belongs to the main repository, so this names the project
    rather than the checkout. Falls back to the basename of ROOT.
    """
    fallback = os.path.basename(os.path.normpath(root))
    try:
        proc = _git(root, "rev-parse", "--git-common-dir")
    except cli.BwError:
        return fallback
    if proc.returncode != 0 or not proc.stdout.strip():
        return fallback
    common = os.path.abspath(os.path.join(root, _line(proc.stdout)))
    return os.path.basename(os.path.dirname(common)) or fallback


def tracked(root: str) -> list[Entry]:
    """The index entries of ROOT, as Entry(mode, oid, stage, path) tuples."""
    proc = _git(root, "ls-files", "-s", "-z")
    if proc.returncode != 0:
        raise cli.BwError("git ls-files failed")
    entries: list[Entry] = []
    for record in proc.stdout.split(b"\0"):
        if not record:
            continue
        meta, _, path = record.partition(b"\t")
        mode, oid, stage = meta.split(b" ")
        entries.append(Entry(mode.decode("ascii"), oid.decode("ascii"), int(stage), os.fsdecode(path)))
    return entries


def _read_object(root: str, spec: str) -> bytes | None:
    """The bytes of the object SPEC names when it is at most 1 MiB, else None.

    The size is asked first so that a large object is never read into
    memory; the length is checked again in case the object changed between
    the two calls."""
    try:
        size = _git(root, "cat-file", "-s", spec)
        if size.returncode != 0 or int(size.stdout) > MAX_BLOB:
            return None
        data = _git(root, "cat-file", "blob", spec)
    except (cli.BwError, ValueError):
        return None
    if data.returncode != 0 or len(data.stdout) > MAX_BLOB:
        return None
    return data.stdout


def blob(root: str, entry: Entry) -> bytes | None:
    """The bytes of a regular stage-0 entry of at most 1 MiB, else None."""
    if entry.stage != 0 or entry.mode not in ("100644", "100755"):
        return None
    return _read_object(root, entry.oid)


def dirty(root: str) -> bool:
    """True when `git status --porcelain` prints anything for ROOT.

    --no-optional-locks keeps git from refreshing the index on the way, so a
    dry run writes nothing, not even .git/index.
    """
    proc = _git(root, "--no-optional-locks", "status", "--porcelain")
    if proc.returncode != 0:
        raise cli.BwError("git status failed")
    return bool(proc.stdout)


def resolves(root: str, ref: str) -> bool:
    """True when REF names a commit."""
    proc = _git(root, "rev-parse", "--verify", "--quiet", ref + "^{commit}")
    return proc.returncode == 0


def ref_blob(root: str, ref: str, path: str) -> bytes | None:
    """The bytes of REF:PATH when it is a blob of at most 1 MiB, else None."""
    spec = "%s:%s" % (ref, path)
    # A tree or a submodule's commit at PATH is not an RFC's bytes, and
    # `cat-file blob` would fail on it anyway; this says so without reading it.
    try:
        kind = _git(root, "cat-file", "-t", spec)
    except cli.BwError:
        return None
    if kind.returncode != 0 or kind.stdout.strip() != b"blob":
        return None
    return _read_object(root, spec)


def ref_names(root: str, ref: str, directory: str) -> list[str] | None:
    """The sorted basenames of the regular files directly in REF:DIRECTORY,
    or None when REF doesn't name a commit. A directory that isn't there
    gives []. Raises BwError when git ls-tree fails."""
    if not resolves(root, ref):
        return None
    # The trailing / makes ls-tree list the directory's entries rather than
    # the directory itself.
    proc = _git(root, "ls-tree", "-z", ref, "--", directory.rstrip("/") + "/")
    if proc.returncode != 0:
        raise cli.BwError("git ls-tree failed")
    names: list[str] = []
    for record in proc.stdout.split(b"\0"):
        if not record:  # the empty record after the last NUL
            continue
        meta, _, path = record.partition(b"\t")
        # Only regular files: a symlink (120000), a submodule (160000) and a
        # subdirectory (040000) are left out.
        if meta.split(b" ")[0] in (b"100644", b"100755"):
            names.append(os.path.basename(os.fsdecode(path)))
    return sorted(names)
