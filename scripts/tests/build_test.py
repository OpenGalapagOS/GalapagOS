#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""systems/build.py with small parts made here. Needs no network and no compiler."""

import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "systems"), str(ROOT / "scripts")]

import build  # noqa: E402
import sources  # noqa: E402

# Writes each NAME=TEXT it is given for every processor, and what it was told of the part below.
MAKER = """import os, pathlib, sys
work = pathlib.Path(os.environ["WORK"])
for processor in os.environ["PROCESSORS"].split():
    for one in sys.argv[1:]:
        name, _, text = one.partition("=")
        path = work / processor / "root" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    if os.environ.get("BASE"):
        (work / processor / "root/told").write_text(os.environ["BASE"])
    link = work / processor / "root/usr/lib/link"
    link.parent.mkdir(parents=True, exist_ok=True)
    if not link.is_symlink():
        link.symlink_to("a")
(work / "licences").mkdir(exist_ok=True)
(work / "licences/some.txt").write_text("as it is")
"""


class Parts(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = pathlib.Path(folder.name)
        self.pins = []

    def part(self, name, files, needs=(), layer="base", more=""):
        source = self.top / "repositories" / name
        source.mkdir(parents=True)
        (source / "make.py").write_text(MAKER)
        for command in (["init", "-q"], ["add", "."],
                        ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "one"]):
            subprocess.run(["git", "-C", str(source), *command], check=True)
        commit = sources.git("rev-parse", "HEAD", cwd=source)
        self.pins.append({"name": name, "layer": layer, "url": source.as_uri(), "commit": commit})
        how = self.top / "systems" / layer / name / "part.toml"
        how.parent.mkdir(parents=True)
        how.write_text(f"needs = {list(needs)}\ncommand = {['make.py', *files]}\n[environment]\nWORK = '{{work}}'\n"
                       f"PROCESSORS = '{{processors}}'\n{more}\n[image]\nroot = '{{work}}/{{processor}}/root'\n"
                       "licences = '{work}/licences'\nwithout = ['only/to/try']\n")
        return source

    def builder(self, used=None, processors=("x86_64", "arm64")):
        return build.Builder(self.top, self.top / "work", self.top / "system", list(processors), used, self.pins)

    def test_o_fr4_one_command_puts_the_pinned_parts_in_their_place(self):
        self.part("Low", ["usr/lib/a=low", "only/to/try=no"])
        self.part("High", ["usr/lib/a=low", "usr/lib/b=high"], ["Low"], "frameworks", "BASE = '{Low.work}'")
        self.assertEqual(self.builder().run([]), ["Low", "High"])
        for processor in ("x86_64", "arm64"):
            system = self.top / "system" / processor
            self.assertEqual((system / "root/usr/lib/a").read_text(), "low")
            self.assertEqual((system / "root/usr/lib/b").read_text(), "high")
            self.assertEqual((system / "root/told").read_text(), str(self.top / "work/Low/build"))
            self.assertTrue((system / "root/usr/lib/link").is_symlink())
            self.assertFalse((system / "root/only").exists())
            # Every file is of one part.
            listed = {name: {line.split("  ")[1] for line in (system / f"files/{name}.txt").read_text().splitlines()}
                      for name in ("Low", "High")}
            self.assertEqual(listed, {"Low": {"/usr/lib/a", "/usr/lib/link"}, "High": {"/told", "/usr/lib/b"}})
        self.assertEqual((self.top / "system/licences/High/some.txt").read_text(), "as it is")

    def test_o_fr4_a_part_brings_what_it_needs_and_nothing_else(self):
        self.part("Low", ["a=1"])
        self.part("Other", ["b=1"])
        self.part("High", ["c=1"], ["Low"])
        self.assertEqual(self.builder().order(["High"]), ["Low", "High"])
        with self.assertRaisesRegex(build.BuildError, "not a part: None"):
            self.builder().order(["None"])

    def test_o_fr4_two_parts_can_not_have_different_files_in_one_place(self):
        self.part("Low", ["a=1"])
        self.part("High", ["a=2"], ["Low"])
        with self.assertRaisesRegex(build.BuildError, "High and Low both have /a"):
            self.builder().run([])

    def test_o_fr4_the_pinned_commit_is_built_and_not_a_later_one(self):
        source = self.part("Low", ["a=1"])
        (source / "make.py").write_text("raise SystemExit(1)")
        self.builder().run([])
        with self.assertRaisesRegex(build.BuildError, "Low was not built"):
            self.builder(used={"Low": source}).run([])

    def test_o_fr4_what_was_there_before_does_not_stay(self):
        self.part("Low", ["a=1"])
        old = self.top / "system/x86_64/root/old"
        old.parent.mkdir(parents=True)
        old.write_text("of another commit")
        self.builder(processors=["x86_64"]).run([])
        self.assertFalse(old.exists())
        self.assertFalse((self.top / "system/arm64").exists())

    def test_o_fr4_a_part_comes_after_what_it_needs(self):
        self.part("High", ["a=1"], ["Low"])
        self.part("Low", ["b=1"])
        with self.assertRaisesRegex(build.BuildError, "High before Low"):
            self.builder().order([])

    def test_o_fr4_a_name_that_nothing_has_is_an_error(self):
        self.part("Low", ["a=1"], more="BASE = '{Lower}'")
        with self.assertRaisesRegex(build.BuildError, "nothing has the name"):
            self.builder().run([])


class Pinned(unittest.TestCase):
    """What this repository has."""

    def test_o_fr4_every_part_says_how_it_is_built_in_its_layer(self):
        pins = {pin["name"]: pin for pin in sources.load()["part"]}
        builder = build.Builder(ROOT, ROOT, ROOT, ["x86_64"])
        self.assertIn("Libsystem", builder.order([]))
        for path in (ROOT / "systems").glob("*/*/part.toml"):
            self.assertEqual(pins[path.parent.name]["layer"], path.parent.parent.name)


if __name__ == "__main__":
    unittest.main()
