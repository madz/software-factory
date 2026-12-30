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
        for path in ("tools/package.py", "tools/board.py", "tools/board.html", "tools/check.py", "LICENSE", "NOTICE.md", "SOURCES.md"):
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
        self.assertEqual(len(list(self.dest.glob("*/SKILL.md"))), 11)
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

    def test_installed_board_runs_and_leaves_the_pack_unchanged(self):
        install.main(["claude-code"])
        dest = self.project / ".claude/skills"
        before = install.contents(dest)
        run = self.project / "run.json"
        shutil.copyfile("examples/snapshot.json", run)
        scripts = dest / "software-factory/scripts"
        for command in (["board.py", "run.json", "--history"], ["check.py", "check-loop", "run.json"]):
            subprocess.run([sys.executable, str(scripts / command[0]), *command[1:]],
                           cwd=self.project, check=True, stdout=subprocess.PIPE)
        self.assertTrue((self.project / "run.board.html").is_file())
        self.assertTrue((self.project / "run.events.jsonl").is_file())
        self.assertEqual(install.contents(dest), before)
        install.main(["claude-code"])
        self.assertFalse(self.backups.exists(), "an unchanged pack must count as up to date")

    def test_only_the_named_scripts_are_accepted(self):
        for name in ("software-factory/scripts/other.py", "software-factory/board.py",
                     "factory-plan/scripts/board.py", "software-factory/scripts/x/board.py"):
            data = io.BytesIO((self.dist / "software-factory-pack.zip").read_bytes())
            with zipfile.ZipFile(data, "a") as bundle:
                bundle.writestr(name, "print()")
            with self.subTest(name=name), patch.object(install, "download", return_value=data.getvalue()):
                with self.assertRaises(ValueError):
                    install.main(["codex"])
                self.assertFalse((self.dest / "software-factory").exists())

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
        self.assertEqual(len(list(self.dest.glob("*/SKILL.md"))), 11)

    def test_uninstall_only_target_scope_with_recoverable_backup(self):
        for args in (["codex"], ["codex", "--global"], ["claude-code"],
                     ["claude-code", "--global"], ["antigravity", "--gemini"]):
            install.main(args)
        other_skills = [self.home / ".agents/skills", self.project / ".claude/skills",
                        self.home / ".claude/skills", self.home / ".gemini/config/skills"]
        custom = self.dest / "factory-plan/local.txt"
        custom.write_text("local edit")
        unrelated = self.dest / "factory-other"
        unrelated.mkdir()
        (unrelated / "SKILL.md").write_text("not ours")
        before = install.contents(self.dest)
        with patch.object(install, "fetch") as fetch:
            install.main(["antigravity", "--uninstall"])
            install.main(["codex", "--uninstall"])
            fetch.assert_not_called()
        self.assertEqual(list(self.dest.iterdir()), [unrelated])
        self.assertEqual((unrelated / "SKILL.md").read_text(), "not ours")
        backup, = self.backups.iterdir()
        self.assertEqual(install.contents(backup), before)
        self.assertFalse((backup / "factory-other").exists())
        for folder in other_skills:
            self.assertEqual(len(list(folder.glob("*/SKILL.md"))), 11)

    def test_uninstall_all_destinations(self):
        for args, path in [
            (["codex"], self.project / ".agents"),
            (["antigravity"], self.project / ".agents"),
            (["codex", "--global"], self.home / ".agents"),
            (["antigravity", "--global"], self.home / ".agents"),
            (["antigravity", "--gemini"], self.home / ".gemini/config"),
            (["claude-code"], self.project / ".claude"),
            (["claude-code", "--global"], self.home / ".claude"),
        ]:
            with self.subTest(args=args):
                dest = path / "skills"
                install.main(args)
                self.assertEqual(len(list(dest.glob("*/SKILL.md"))), 11)
                install.main([*args, "--uninstall"])
                self.assertFalse(any((dest / name).exists() for name in install.PACK))

    def test_uninstall_absent_partial_unfamiliar_or_linked(self):
        install.main(["codex", "--uninstall"])
        self.assertFalse(self.dest.parent.exists())
        install.main(["codex"])
        skill = self.dest / "factory-pr/SKILL.md"
        missing = skill.rename(skill.with_suffix(".saved"))
        with self.assertRaises(ValueError):
            install.main(["codex", "--uninstall"])
        skill.write_text("---\nname: something-else\n---\n")
        with self.assertRaises(ValueError):
            install.main(["codex", "--uninstall"])
        missing.replace(skill)
        link = self.dest / "factory-plan/local"
        link.symlink_to(self.home, target_is_directory=True)
        with self.assertRaises(ValueError):
            install.main(["codex", "--uninstall"])
        self.assertTrue(link.is_symlink())
        self.assertFalse(self.backups.exists())
        self.assertEqual(len(list(self.dest.glob("*/SKILL.md"))), 11)

    def test_upgrade_from_previous_eight_nine_and_ten_skill_packs(self):
        for legacy_pack in install.PREVIOUS_PACKS:
            with self.subTest(legacy_count=len(legacy_pack)):
                if self.dest.exists():
                    shutil.rmtree(self.dest)
                if self.backups.exists():
                    shutil.rmtree(self.backups)
                install.main(["codex"])
                for extra in set(install.PACK) - set(legacy_pack):
                    shutil.rmtree(self.dest / extra)
                custom = self.dest / "factory-plan/custom.md"
                custom.write_text("legacy edit")
                self.assertEqual(len(list(self.dest.glob("*/SKILL.md"))), len(legacy_pack))
                install.main(["codex"])
                self.assertEqual(len(list(self.dest.glob("*/SKILL.md"))), 11)
                self.assertTrue((self.dest / "factory-grill/SKILL.md").is_file())
                backup, = self.backups.iterdir()
                self.assertEqual({p.name for p in backup.iterdir()}, set(legacy_pack))
                self.assertEqual((backup / "factory-plan/custom.md").read_text(), "legacy edit")
        # A genuinely broken 7-skill install is still rejected.
        for missing in ("factory-grill", "factory-proof", "factory-verify", "factory-plan"):
            shutil.rmtree(self.dest / missing)
        with self.assertRaises(ValueError):
            install.main(["codex"])

    def test_project_uninstall_from_home_cannot_remove_global_pack(self):
        install.main(["codex", "--global"])
        with patch.object(Path, "cwd", return_value=self.home), self.assertRaises(ValueError):
            install.main(["codex", "--uninstall"])
        self.assertTrue((self.home / ".agents/skills/software-factory/SKILL.md").is_file())

    def test_uninstall_rejects_downloads_and_abbreviated_flags(self):
        with patch.object(install, "fetch") as fetch, patch("sys.stderr", io.StringIO()):
            for args in (["chatgpt", "--uninstall"], ["markdown", "--uninstall"],
                         ["codex", "--un"]):
                with self.assertRaises(SystemExit) as error:
                    install.main(args)
                self.assertEqual(error.exception.code, 2)
            fetch.assert_not_called()
        self.assertFalse(self.backups.exists())

    def test_failed_uninstall_keeps_originals(self):
        install.main(["claude-code", "--global"])
        dest = self.home / ".claude/skills"
        before = install.contents(dest)
        with patch.object(shutil, "copytree", side_effect=OSError("disk full")), self.assertRaises(OSError):
            install.main(["claude-code", "--global", "--uninstall"])
        self.assertEqual(install.contents(dest), before)
        rename = Path.rename

        def interrupted(src, target):
            if src == dest / "factory-review":
                raise OSError("synthetic failure")
            return rename(src, target)

        with patch.object(Path, "rename", interrupted), self.assertRaises(OSError):
            install.main(["claude-code", "--global", "--uninstall"])
        self.assertEqual(install.contents(dest), before)

    def test_uninstall_refuses_a_changed_backup(self):
        install.main(["codex"])
        before = install.contents(self.dest)
        rename = Path.rename

        def change_after_copy(src, target):
            if src == self.dest / "factory-plan":
                (src / "new.txt").write_text("late edit")
            return rename(src, target)

        with patch.object(Path, "rename", change_after_copy), self.assertRaises(ValueError):
            install.main(["codex", "--uninstall"])
        expected = {**before, Path("factory-plan/new.txt"): b"late edit"}
        self.assertEqual(install.contents(self.dest), expected)
