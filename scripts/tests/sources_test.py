# SPDX-License-Identifier: Apache-2.0
"""The pins (systems/versions.toml) and what scripts/sources.py does with them. Needs no network."""

import io
import pathlib
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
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

    def test_o_fr3_a_repository_without_tags_is_pinned_by_the_commit(self):
        self.fetch()
        sources.verify_one(str(self.up), "", self.commit, self.dest)
        with self.assertRaisesRegex(sources.PinError, "checked out"):
            sources.verify_one(str(self.up), "", "0" * 40, self.dest)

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


def write_toml(folder, text):
    path = folder / "versions.toml"
    path.write_text(text, encoding="utf-8")
    return path


GOOD_SHA = "a" * 40
OTHER_SHA = "b" * 40


def sample_toml(fmt=1, extra_source="", commit=GOOD_SHA, url="https://example.invalid/a", omit_role=False):
    role_line = "" if omit_role else 'role = "sample"\n'
    return (
        f"format = {fmt}\n"
        "[manifest]\n"
        'url = "https://example.invalid/m"\n'
        'tag = "m1"\n'
        f'commit = "{GOOD_SHA}"\n'
        "[[source]]\n"
        'name = "alpha"\n'
        'group = "core"\n'
        f'url = "{url}"\n'
        'tag = "v1"\n'
        f'commit = "{commit}"\n'
        "manifest = true\n"
        'licence = "MIT"\n'
        f"{role_line}"
        f"{extra_source}"
    )


class Load(unittest.TestCase):
    def test_o_fr3_load_rejects_a_part_without_a_known_layer_or_named_twice(self):
        part = f"""[[part]]
name = "one"
layer = "base"
url = "https://example.invalid/one"
commit = "{OTHER_SHA}"
"""
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            self.assertEqual(sources.load(write_toml(folder, sample_toml(extra_source=part)))["part"][0]["name"], "one")
            for wrong in (part + part, part.replace('"base"', '"cellar"'), part.replace(OTHER_SHA, "b" * 7)):
                with self.assertRaises(sources.PinError):
                    sources.load(write_toml(folder, sample_toml(extra_source=wrong)))

    def test_o_fr3_load_rejects_unknown_format(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(sources.PinError, "unknown format"):
                sources.load(write_toml(pathlib.Path(tmp), sample_toml(fmt=2)))

    def test_o_fr3_load_rejects_missing_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(sources.PinError, "missing or has the wrong type"):
                sources.load(write_toml(pathlib.Path(tmp), sample_toml(omit_role=True)))

    def test_o_fr3_load_rejects_duplicate_name(self):
        dup = (
            "[[source]]\n"
            'name = "alpha"\n'
            'group = "core"\n'
            'url = "https://example.invalid/dup"\n'
            'tag = "v2"\n'
            f'commit = "{OTHER_SHA}"\n'
            "manifest = false\n"
            'licence = "MIT"\n'
            'role = "dup"\n'
        )
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(sources.PinError, "bad or duplicate name"):
                sources.load(write_toml(pathlib.Path(tmp), sample_toml(extra_source=dup)))

    def test_o_fr3_load_rejects_short_commit_and_non_https_url(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(sources.PinError, "full SHA-1"):
                sources.load(write_toml(pathlib.Path(tmp), sample_toml(commit="abcdef1234")))
            with self.assertRaisesRegex(sources.PinError, "must be https"):
                sources.load(write_toml(pathlib.Path(tmp), sample_toml(url="http://example.invalid/a")))


class Select(unittest.TestCase):
    def setUp(self):
        self.data = {
            "source": [
                {"name": "xnu", "group": "core"},
                {"name": "Libc", "group": "core"},
                {"name": "llvm", "group": "build"},
                {"name": "swift", "group": "swift"},
            ]
        }

    def test_o_fr3_select_empty_all_and_group(self):
        self.assertEqual([s["name"] for s in sources.select(self.data, [])], ["xnu", "Libc", "llvm"])
        self.assertEqual([s["name"] for s in sources.select(self.data, ["all"])],
                         ["xnu", "Libc", "llvm", "swift"])
        self.assertEqual([s["name"] for s in sources.select(self.data, ["core"])], ["xnu", "Libc"])


class Dsx(unittest.TestCase):
    def test_o_fr3_dsx_compares_same_different_one_sided_and_renamed_availability(self):
        data = {
            "source": [
                {"name": "same", "url": "https://example.invalid/same", "commit": GOOD_SHA},
                {"name": "diff", "url": "https://example.invalid/diff", "commit": GOOD_SHA},
                {"name": "only_here", "url": "https://example.invalid/here", "commit": GOOD_SHA},
                {"name": "AvailabilityVersions", "url": "https://example.invalid/av", "commit": GOOD_SHA},
            ]
        }
        with tempfile.TemporaryDirectory() as tmp:
            checkout = pathlib.Path(tmp)
            kernel = checkout / "dsx/kernel/xnu/revision"
            userland = checkout / "subsystems/dsg/userland/revision"
            kernel.parent.mkdir(parents=True)
            userland.parent.mkdir(parents=True)
            kernel.write_text(
                f"same_url=https://example.invalid/same\nsame_revision={GOOD_SHA}\n"
                f"diff_url=https://example.invalid/diff\ndiff_revision={OTHER_SHA}\n",
                encoding="utf-8",
            )
            userland.write_text(
                f"availability_url=https://example.invalid/av\navailability_revision={GOOD_SHA}\n"
                f"only_dsx_url=https://example.invalid/dsx\nonly_dsx_revision={GOOD_SHA}\n",
                encoding="utf-8",
            )
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = sources.dsx(data, checkout)
            out = buf.getvalue()
            self.assertEqual(rc, 1)
            self.assertIn("ok    same", out)
            self.assertIn(f"FAIL  diff  {GOOD_SHA} here, {OTHER_SHA} in DSX", out)
            self.assertIn("only_here  only here", out)
            self.assertIn("ok    AvailabilityVersions", out)
            self.assertIn("only_dsx  only in DSX", out)


if __name__ == "__main__":
    unittest.main()
