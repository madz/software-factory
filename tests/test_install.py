"""Offline exercises of the installer against the real release builder."""
import io
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from tools import install


class Installer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        root = Path(cls.tmp.name)
        for path in ("tools/package.py", "LICENSE", "NOTICE.md", "SOURCES.md"):
            (root / path).parent.mkdir(exist_ok=True)
            shutil.copyfile(path, root / path)
        shutil.copytree("skills", root / "skills")
        subprocess.run([sys.executable, "tools/package.py"], cwd=root, check=True,
                       stdout=subprocess.PIPE)
        cls.dist = root / "dist"

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.project = self.home / "my project"
        self.project.mkdir()
        self.dest = self.project / ".agents/skills"
        self.backups = self.home / ".local/state/software-factory"
        for mock in (patch.object(Path, "home", return_value=self.home),
                     patch.object(Path, "cwd", return_value=self.project),
                     patch.object(install, "fetch", side_effect=lambda n: (self.dist / n).read_bytes()),
                     patch("builtins.print")):
            mock.start()
            self.addCleanup(mock.stop)

    def test_install_repeat_update(self):
        install.main(["codex"])
        self.assertEqual(len(list(self.dest.glob("*/SKILL.md"))), 8)
        unrelated = self.dest / "mine"
        unrelated.mkdir()
        install.main(["antigravity"])
        self.assertFalse(self.backups.exists())
        target = self.dest / "factory-pr/SKILL.md"
        original = target.read_bytes()
        target.write_text("local customization")
        install.main(["codex"])
        self.assertEqual(target.read_bytes(), original)
        backup, = self.backups.iterdir()
        self.assertEqual((backup / "factory-pr/SKILL.md").read_text(), "local customization")
        self.assertTrue(unrelated.is_dir())
        self.assertFalse((backup / "mine").exists())

    def test_destinations(self):
        for args, path in [
            (["claude-code"], self.project / ".claude"),
            (["claude-code", "--global"], self.home / ".claude"),
            (["antigravity", "--global"], self.home / ".agents"),
            (["codex", "--global"], self.home / ".agents"),
            (["antigravity", "--gemini"], self.home / ".gemini/config"),
        ]:
            with self.subTest(args=args):
                install.main(args)
                self.assertTrue((path / "skills/software-factory/SKILL.md").is_file())

    def test_downloads_never_overwrite(self):
        for provider, name in [("chatgpt", "software-factory.zip"), ("markdown", "software-factory.md")]:
            install.main([provider])
            install.main([provider])
            files = list((self.home / "Downloads").rglob(name))
            self.assertEqual(len(files), 2)
            for file in files:
                self.assertEqual(file.read_bytes(), (self.dist / name).read_bytes())

    def test_bad_checksum_leaves_destination_untouched(self):
        with patch.object(install, "fetch", return_value=b"broken"), self.assertRaises(ValueError):
            install.main(["codex"])
        self.assertFalse(self.dest.exists())

    def test_unexpected_archive_member(self):
        data = io.BytesIO((self.dist / "software-factory-pack.zip").read_bytes())
        with zipfile.ZipFile(data, "a") as bundle:
            bundle.writestr("factory-plan/../../other", "oops")
        with patch.object(install, "download", return_value=data.getvalue()), self.assertRaises(ValueError):
            install.main(["codex"])
        self.assertFalse((self.dest / "software-factory").exists())
        self.assertFalse(list(self.project.rglob("other")))

    def test_incomplete_install_or_symlink(self):
        collision = self.dest / "factory-plan"
        collision.mkdir(parents=True)
        with self.assertRaises(ValueError):
            install.main(["codex"])
        self.assertEqual(list(self.dest.iterdir()), [collision])
        collision.rmdir()
        self.dest.rmdir()
        self.dest.symlink_to(self.home, target_is_directory=True)
        with self.assertRaises(ValueError):
            install.main(["codex"])
        self.assertFalse((self.home / "software-factory").exists())

    def test_link_inside_installed_skill_is_preserved(self):
        install.main(["codex"])
        link = self.dest / "factory-review/local"
        link.symlink_to(self.home, target_is_directory=True)
        with self.assertRaises(ValueError):
            install.main(["antigravity"])
        self.assertTrue(link.is_symlink())
        self.assertFalse(self.backups.exists())

    def test_restore_on_interrupted_swap(self):
        install.main(["codex"])
        custom = self.dest / "software-factory/custom.md"
        custom.write_text("save me")
        rename = Path.rename

        def interrupted(src, dest):
            if dest == self.dest / "factory-swarm" and src.parent.name != "previous":
                raise OSError("synthetic failure")
            return rename(src, dest)

        with patch.object(Path, "rename", interrupted), self.assertRaises(OSError):
            install.main(["codex"])
        self.assertEqual(custom.read_text(), "save me")
        self.assertEqual(len(list(self.dest.glob("*/SKILL.md"))), 8)
