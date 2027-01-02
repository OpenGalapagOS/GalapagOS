#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Fetches, verifies and patches the sources pinned in systems/versions.toml:

    sources.py list                      the pins
    sources.py fetch    [NAME|GROUP ...] the pinned commits, into .scratch/sources/
    sources.py verify   [NAME|GROUP ...] checks what was fetched against the pins
    sources.py evidence                  checks the pins against Apple's own list for the release
    sources.py prepare  [NAME|GROUP ...] copies into build/src/ without the files that may not be
                                         handed on, and applies patches/<NAME>/*.patch.
                                         A repository of ours that builds from the pins names its
                                         own folders with --into and --patches
    sources.py dsx PATH                  checks the pins against those in a checkout of DSX

Without names every source but the group "swift" is meant, because Swift is larger than the rest
together. "all" means everything.
"""

import argparse
import concurrent.futures
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCES = ROOT / ".scratch" / "sources"
PREPARED = ROOT / "build" / "src"
PATCHES = ROOT / "patches"
FIELDS = {"name": str, "group": str, "url": str, "tag": str, "commit": str,
          "manifest": bool, "licence": str, "role": str}

LAYERS = ("base", "services", "graphics", "media", "frameworks", "desktop")

# Apple's corecrypto is in XNU's repository under this licence, which forbids handing on
# what is made with it.
FORBIDDEN = b"Internal Use License"


class PinError(Exception):
    pass


def load(path=ROOT / "systems" / "versions.toml"):
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    if data.get("format") != 1:
        raise PinError("versions.toml: unknown format")
    seen = set()
    for s in data["source"]:
        for field, kind in FIELDS.items():
            if not isinstance(s.get(field), kind):
                raise PinError(f"{s.get('name', '?')}: '{field}' is missing or has the wrong type")
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", s["name"]) or s["name"] in seen:
            raise PinError(f"bad or duplicate name: {s['name']}")
        seen.add(s["name"])
        s.setdefault("folders", "")
    parts = set()
    for s in data.setdefault("part", []):
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", s["name"]) or s["name"] in parts:
            raise PinError(f"bad or duplicate part: {s['name']}")
        parts.add(s["name"])
        if s["layer"] not in LAYERS:
            raise PinError(f"{s['name']}: no such layer: {s['layer']}")
    for s in [data["manifest"], *data["source"], *data["part"]]:
        if not re.fullmatch(r"[0-9a-f]{40}", s["commit"]):
            raise PinError(f"{s.get('name', 'manifest')}: commit must be a full SHA-1")
        if not s["url"].startswith("https://"):
            raise PinError(f"{s.get('name', 'manifest')}: url must be https")
    return data


def select(data, names):
    if not names:
        return [s for s in data["source"] if s["group"] != "swift"]
    if "all" in names:
        return data["source"]
    known = {s["name"] for s in data["source"]} | {s["group"] for s in data["source"]}
    if unknown := set(names) - known:
        raise PinError("not in versions.toml: " + ", ".join(sorted(unknown)))
    return [s for s in data["source"] if s["name"] in names or s["group"] in names]


def git(*args, cwd=None):
    # The machine's own settings must not change what is checked out.
    cmd = ["git", "-c", "core.autocrlf=false", "-c", "core.hooksPath=/dev/null",
           "-c", "advice.detachedHead=false", *map(str, args)]
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        raise PinError(f"git {args[0]} failed: {r.stderr.strip()[-400:]}")
    return r.stdout.strip()


def fetch_one(url, commit, dest, folders=""):
    if not (dest / ".git").is_dir():
        dest.mkdir(parents=True, exist_ok=True)
        git("init", "-q", cwd=dest)
        git("remote", "add", "origin", url, cwd=dest)
    git("remote", "set-url", "origin", url, cwd=dest)
    few = []
    if folders:
        few = ["--filter=blob:none"]
        git("config", "remote.origin.promisor", "true", cwd=dest)
        git("config", "remote.origin.partialclonefilter", "blob:none", cwd=dest)
        git("sparse-checkout", "set", "--cone", *shlex.split(folders), cwd=dest)
    # By commit, not by tag: a tag that was moved upstream must not change what we get.
    git("fetch", "-q", "--depth", "1", "--no-tags", *few, "origin", commit, cwd=dest)
    git("checkout", "-q", "--detach", commit, cwd=dest)


def tag_commit(url, tag):
    refs = dict(reversed(line.split("\t")) for line in
                git("ls-remote", "--tags", url, f"refs/tags/{tag}", f"refs/tags/{tag}^{{}}").splitlines())
    # An annotated tag lists the commit under "^{}"; a lightweight one is the commit.
    return refs.get(f"refs/tags/{tag}^{{}}") or refs.get(f"refs/tags/{tag}")


def verify_one(url, tag, commit, dest):
    if not (dest / ".git").is_dir():
        raise PinError("not fetched")
    if (head := git("rev-parse", "HEAD", cwd=dest)) != commit:
        raise PinError(f"checked out {head}, pinned {commit}")
    # Recomputes every object's hash, so the commit id vouches for the file contents.
    git("fsck", "--full", "--no-dangling", cwd=dest)
    if dirty := git("status", "--porcelain", "--ignored", cwd=dest):
        raise PinError("files differ from the commit: " + dirty.splitlines()[0])
    # A repository without tags is pinned by the commit alone.
    if tag and (remote := tag_commit(url, tag)) != commit:
        raise PinError(f"tag {tag} is {remote} upstream, pinned {commit}")


def prepare_one(name, into=PREPARED, patched=PATCHES, sources=None):
    src, dest = (sources or SOURCES) / name, into / name
    if not src.is_dir():
        raise PinError("not fetched")
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest, symlinks=True, ignore=shutil.ignore_patterns(".git"))
    left_out = [p for p in dest.rglob("*")
                if p.is_file() and not p.is_symlink() and FORBIDDEN in p.read_bytes()]
    for p in left_out:
        p.unlink()
    patches = sorted((patched / name).glob("*.patch"))
    for p in patches:
        r = subprocess.run(["patch", "-p1", "--batch", "--forward", "--fuzz=0", "--no-backup-if-mismatch",
                            "-i", str(p)], cwd=dest, capture_output=True, text=True)
        if r.returncode:
            raise PinError(f"{p.name} does not apply: {(r.stdout + r.stderr).strip()[-400:]}")
    return f"{len(patches)} patches, {len(left_out)} files left out"


def run(items, work, jobs=4):
    failed = False
    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        futures = [(label, pool.submit(work, item)) for label, item in items]
        for label, f in futures:
            try:
                print(f"ok    {label}  {f.result() or ''}".rstrip(), flush=True)
            except PinError as e:
                failed = True
                print(f"FAIL  {label}  {e}", flush=True)
    return 1 if failed else 0


def evidence(data):
    m = data["manifest"]
    dest = SOURCES / ".manifest"
    fetch_one(m["url"], m["commit"], dest)
    verify_one(m["url"], m["tag"], m["commit"], dest)
    listed = {}
    for line in git("ls-tree", "HEAD", cwd=dest).splitlines():
        mode, kind, rest = line.split(" ", 2)
        commit, name = rest.split("\t")
        if kind == "commit":
            listed[name] = commit

    def check(s):
        if listed.get(s["name"]) != s["commit"]:
            raise PinError(f"pinned {s['commit']}, {m['tag']} lists {listed.get(s['name'])}")
        return f"{s['tag']} is in {m['tag']}"
    return run([(s["name"], s) for s in data["source"] if s["manifest"]], check)


def dsx(data, checkout):
    """Until DSX takes its versions from here it has pins of its own, and the two must not differ."""
    theirs = {}
    for name in ("dsx/kernel/xnu/revision", "subsystems/dsg/userland/revision"):
        path = checkout / name
        if not path.is_file():
            raise PinError(f"{path} is not there")
        for line in path.read_text(encoding="utf-8").splitlines():
            if m := re.fullmatch(r"(\w+)_(url|revision)=(\S+)", line):
                theirs.setdefault(m[1], {})[m[2]] = m[3]
    # DSX names some sources differently.
    known = {{"availability": "AvailabilityVersions"}.get(n, n): v for n, v in theirs.items()}
    failed = False
    for s in data["source"]:
        if (t := known.pop(s["name"], None)) is None:
            print(f"      {s['name']}  only here")
        elif (t["url"], t["revision"]) == (s["url"], s["commit"]):
            print(f"ok    {s['name']}")
        else:
            failed = True
            print(f"FAIL  {s['name']}  {s['commit']} here, {t['revision']} in DSX")
    for name in sorted(known):
        print(f"      {name}  only in DSX")
    return 1 if failed else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["list", "fetch", "verify", "evidence", "prepare", "dsx"])
    ap.add_argument("names", nargs="*", metavar="NAME|GROUP|PATH")
    ap.add_argument("--sources", type=pathlib.Path, default=SOURCES, metavar="FOLDER",
                    help="where fetch puts the sources, and verify and prepare find them")
    ap.add_argument("--into", type=pathlib.Path, default=PREPARED, metavar="FOLDER")
    ap.add_argument("--patches", type=pathlib.Path, default=PATCHES, metavar="FOLDER")
    args = ap.parse_args()
    data = load()
    if args.command == "evidence":
        return evidence(data)
    if args.command == "dsx":
        if len(args.names) != 1:
            raise PinError("dsx takes the path of one checkout")
        return dsx(data, pathlib.Path(args.names[0]))
    fetched = args.sources.resolve()
    chosen = [(s["name"], s) for s in select(data, args.names)]
    if args.command == "list":
        for name, s in chosen:
            print(f"{s['group']:8} {name:22} {s['tag']:26} {s['commit'][:12]}  {s['licence']}")
        return 0
    if args.command == "fetch":
        return run(chosen, lambda s: fetch_one(s["url"], s["commit"], fetched / s["name"], s["folders"]))
    if args.command == "verify":
        return run(chosen, lambda s: verify_one(s["url"], s["tag"], s["commit"], fetched / s["name"]))
    return run(chosen, lambda s: prepare_one(s["name"], args.into.resolve(), args.patches.resolve(), fetched))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except PinError as e:
        sys.exit(f"error: {e}")
