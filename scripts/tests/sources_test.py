# SPDX-License-Identifier: Apache-2.0
"""The pins (systems/versions.toml) and what scripts/sources.py does with them. Needs no network."""

import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import sources  # noqa: E402


class Pins(unittest.TestCase):
    def setUp(self):
        self.data = sources.load()

    def test_o_fr3_the_pinned_kernel_is_the_one_supported(self):
        xnu = next(s for s in self.data["source"] if s["name"] == "xnu")
        self.assertEqual(xnu["tag"], self.data["target"]["xnu"])

    def test_o_nfr1_every_source_names_its_licence(self):
        self.assertEqual([s["name"] for s in self.data["source"] if not s["licence"].strip()], [])

    def test_unknown_name_is_refused(self):
        with self.assertRaises(sources.PinError):
            sources.select(self.data, ["no-such-source"])


class Repository(unittest.TestCase):
    def tracked(self):
        out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout
        return [f for f in out.splitlines() if (ROOT / f).is_file()]

    def test_o_nfr1_no_file_under_apples_licence_is_in_the_repository(self):
        marker = "@APPLE_" + "LICENSE_HEADER_START@"
        found = [f for f in self.tracked() if not f.startswith("patches/")
                 and marker in (ROOT / f).read_text(encoding="utf-8", errors="replace")]
        self.assertEqual(found, [])

    def test_no_em_dash(self):
        found = [f for f in self.tracked()
                 if chr(0x2014) in (ROOT / f).read_text(encoding="utf-8", errors="replace")]
        self.assertEqual(found, [])

    def test_o_nfr3_both_readmes_open_with_the_independence_statement(self):
        for name, words in (("README.md", "not affiliated with"),
                            ("docs/locales/README_ko.md", "독립")):
            opening = (ROOT / name).read_text(encoding="utf-8").split("\n## ")[0]
            self.assertIn(words, opening)


class Verification(unittest.TestCase):
    """Verification must fail when it should, so it is tried on a small throwaway repository."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.up, self.dest = pathlib.Path(tmp.name, "up"), pathlib.Path(tmp.name, "dest")
        self.up.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "uploadpack.allowAnySHA1InWant", "true")
        self.commit = self.add("one\n")
        self.git("tag", "-a", "v1", "-m", "v1")

    def git(self, *args):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
                              cwd=self.up, capture_output=True, text=True, check=True).stdout.strip()

    def add(self, text):
        (self.up / "f").write_text(text)
        self.git("add", "f")
        self.git("commit", "-qm", "c")
        return self.git("rev-parse", "HEAD")

    def fetch(self):
        sources.fetch_one(str(self.up), self.commit, self.dest)

    def verify(self):
        sources.verify_one(str(self.up), "v1", self.commit, self.dest)

    def test_o_fr3_good(self):
        self.fetch()
        self.verify()

    def test_o_fr3_not_fetched(self):
        with self.assertRaisesRegex(sources.PinError, "not fetched"):
            self.verify()

    def test_o_fr3_edited_file(self):
        self.fetch()
        (self.dest / "f").write_text("two\n")
        with self.assertRaisesRegex(sources.PinError, "differ"):
            self.verify()

    def test_o_fr3_added_file(self):
        self.fetch()
        (self.dest / "g").write_text("x")
        with self.assertRaisesRegex(sources.PinError, "differ"):
            self.verify()

    def test_o_fr3_moved_tag(self):
        self.fetch()
        self.add("two\n")
        self.git("tag", "-f", "-a", "v1", "-m", "v1")
        with self.assertRaisesRegex(sources.PinError, "upstream"):
            self.verify()

    def test_o_fr3_wrong_commit(self):
        self.fetch()
        other = self.add("two\n")
        with self.assertRaisesRegex(sources.PinError, "checked out"):
            sources.verify_one(str(self.up), "v1", other, self.dest)


class Prepare(unittest.TestCase):
    def test_o_nfr1_what_may_not_be_handed_on_is_left_out(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "s/x").mkdir(parents=True)
            (root / "s/x/good.h").write_text("int a;\n")
            (root / "s/x/bad.h").write_text("/* Internal Use " + "License */\n")
            with mock.patch.object(sources, "SOURCES", root / "s"):
                sources.prepare_one("x", root / "b")
            self.assertEqual([p.name for p in (root / "b/x").iterdir()], ["good.h"])

    def test_o_fr6_the_sources_can_be_in_another_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "elsewhere/x").mkdir(parents=True)
            (root / "elsewhere/x/a.h").write_text("int a;\n")
            sources.prepare_one("x", root / "b", root / "p", root / "elsewhere")
            self.assertEqual((root / "b/x/a.h").read_text(), "int a;\n")

    def test_o_fr6_another_repository_s_patches_are_applied(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "s/x").mkdir(parents=True)
            (root / "s/x/a.h").write_text("int a;\n")
            (root / "p/x").mkdir(parents=True)
            patch = root / "p/x/0001-a.patch"
            patch.write_text("--- a/a.h\n+++ b/a.h\n@@ -1 +1 @@\n-int a;\n+int b;\n")
            with mock.patch.object(sources, "SOURCES", root / "s"):
                sources.prepare_one("x", root / "b", root / "p")
                self.assertEqual((root / "b/x/a.h").read_text(), "int b;\n")
                self.assertEqual((root / "s/x/a.h").read_text(), "int a;\n")
                patch.write_text(patch.read_text().replace("-int a", "-int c"))
                with self.assertRaisesRegex(sources.PinError, "does not apply"):
                    sources.prepare_one("x", root / "b", root / "p")


if __name__ == "__main__":
    unittest.main()
