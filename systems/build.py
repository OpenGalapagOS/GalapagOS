#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Builds the parts of GalapagOS at their pinned commits and puts each file where it is in the system:

    build.py [PART...]         these and the parts they need, or every part that can be built today
    --processor NAME           x86_64 or arm64, again for both, which is also what none means
    --use PART=FOLDER          a checkout of this part as it stands there, and not the pinned commit
    --into FOLDER              where the system goes, by default build/system
    --work FOLDER              what is fetched and built, by default .scratch/parts

The system is in <into>/<processor>/root, as it is from / on. Beside it files/<part>.txt says which part each file
is of, with its SHA-256, and <into>/licences/<part>/ has the licences that go wherever the files go.

The commits are in systems/versions.toml, and how a part is built in systems/<layer>/<part>/part.toml. Needs Linux,
and what the parts need to be built.
"""

import argparse
import filecmp
import hashlib
import os
import pathlib
import shutil
import subprocess
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import sources  # noqa: E402

PROCESSORS = ("x86_64", "arm64")


class BuildError(Exception):
    pass


class Builder:
    def __init__(self, root, work, into, processors, used=None, parts=None):
        self.root, self.work, self.into, self.processors = root, work, into, processors
        self.used = used or {}
        self.pins = {pin["name"]: pin for pin in (sources.load()["part"] if parts is None else parts)}
        self.owners = {name: {} for name in processors}

    def how(self, name):
        path = self.root / "systems" / self.pins[name]["layer"] / name / "part.toml"
        return tomllib.loads(path.read_text(encoding="utf-8")) if path.exists() else None

    def order(self, names):
        """These parts and what they need, in the order of the pins. A part must come after what it needs."""
        wanted, waiting = set(), list(names) or [name for name in self.pins if self.how(name)]
        for name in waiting:
            if name not in self.pins:
                raise BuildError(f"not a part: {name}")
            if name not in wanted:
                wanted.add(name)
                waiting += (self.how(name) or {}).get("needs", [])
        order = [name for name in self.pins if name in wanted]
        for index, name in enumerate(order):
            for need in (self.how(name) or {}).get("needs", []):
                if need not in order[:index]:
                    raise BuildError(f"versions.toml has {name} before {need}, which it needs")
        return order

    def source(self, name):
        if name in self.used:
            return self.used[name]
        folder, pin = self.work / name / "source", self.pins[name]
        if not (folder / ".git").is_dir() or sources.git("rev-parse", "HEAD", cwd=folder) != pin["commit"]:
            sources.fetch_one(pin["url"], pin["commit"], folder)
        return folder

    def build(self, name):
        """Builds one part, and answers the names its part.toml may use."""
        how = self.how(name)
        if not how:
            return
        known = {"source": self.source(name), "work": self.work / name / "build", "galapagos": self.root,
                 "processors": " ".join(self.processors)}
        for need in how.get("needs", []):
            known |= {need: self.source(need), f"{need}.work": self.work / need / "build"}

        def named(text, **more):
            for key, value in (known | more).items():
                text = text.replace("{" + key + "}", str(value))
            if "{" in text:
                raise BuildError(f"{name}/part.toml: nothing has the name in '{text}'")
            return text

        known["work"].mkdir(parents=True, exist_ok=True)
        environment = {key: named(value) for key, value in how.get("environment", {}).items()}
        done = subprocess.run([sys.executable, *map(named, how["command"])], cwd=known["source"],
                              env={**os.environ, **environment})
        if done.returncode:
            raise BuildError(f"{name} was not built")
        image = how["image"]
        for processor in self.processors:
            self.place(name, processor, pathlib.Path(named(image["root"], processor=processor)),
                       image.get("without", []))
        licences = self.into / "licences" / name
        shutil.copytree(named(image["licences"]), licences)
        if not any(licences.iterdir()):
            raise BuildError(f"{name} has no licences")

    def place(self, name, processor, root, without):
        """Puts the files of a part into the system. One that a part before it put there is that part's."""
        owners, lines = self.owners[processor], []
        system = self.into / processor / "root"
        for path in sorted(root.rglob("*")):
            inside = path.relative_to(root).as_posix()
            if inside in without or (path.is_dir() and not path.is_symlink()):
                continue
            target = system / inside
            if inside in owners:
                if not same(path, target):
                    raise BuildError(f"{name} and {owners[inside]} both have /{inside}, and not the same")
                continue
            owners[inside] = name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target, follow_symlinks=False)
            lines.append(f"{'-> ' + os.readlink(path) if path.is_symlink() else digest(path)}  /{inside}\n")
        if not lines:
            raise BuildError(f"{name} has no files for {processor}")
        listed = self.into / processor / "files" / f"{name}.txt"
        listed.parent.mkdir(parents=True, exist_ok=True)
        listed.write_text("".join(lines), encoding="utf-8")

    def run(self, names):
        order = self.order(names)
        # What was there may be of other commits.
        for folder in [*(self.into / processor for processor in self.processors), self.into / "licences"]:
            shutil.rmtree(folder, ignore_errors=True)
        for name in order:
            print(f"== {name} {'as it stands' if name in self.used else self.pins[name]['commit'][:12]}", flush=True)
            self.build(name)
        return order


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def same(one, other):
    if one.is_symlink() or other.is_symlink():
        return one.is_symlink() and other.is_symlink() and os.readlink(one) == os.readlink(other)
    return filecmp.cmp(one, other, shallow=False)


def main():
    asks = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    asks.add_argument("parts", nargs="*", metavar="PART")
    asks.add_argument("--processor", action="append", choices=PROCESSORS)
    asks.add_argument("--use", action="append", default=[], metavar="PART=FOLDER")
    asks.add_argument("--into", type=pathlib.Path, default=ROOT / "build/system", metavar="FOLDER")
    asks.add_argument("--work", type=pathlib.Path, default=ROOT / ".scratch/parts", metavar="FOLDER")
    asked = asks.parse_args()
    used = dict(one.partition("=")[::2] for one in asked.use)
    try:
        builder = Builder(ROOT, asked.work.resolve(), asked.into.resolve(), asked.processor or list(PROCESSORS),
                          {name: pathlib.Path(folder).resolve() for name, folder in used.items()})
        if wrong := [name for name, folder in builder.used.items() if name not in builder.pins or not folder.is_dir()]:
            raise BuildError(f"--use: no such part or folder: {' '.join(wrong)}")
        builder.run(asked.parts)
    except (BuildError, sources.PinError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"the system is in {builder.into}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
