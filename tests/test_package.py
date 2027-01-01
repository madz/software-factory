import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile


class Packaging(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.assertTrue(Path("tools/package.py").is_file(), "missing package builder")
        for item in ["tools/package.py", "tools/board.py", "tools/board.html", "tools/check.py", "LICENSE", "SOURCES.md", "NOTICE.md"]:
            out = self.root / item
            out.parent.mkdir(exist_ok=True)
            shutil.copyfile(item, out)
        shutil.copytree("skills", self.root / "skills")
        (self.root / "skills/software-factory/CONTINUE.md").write_text("private canary")

    def build(self):
        subprocess.run([sys.executable, "tools/package.py"], cwd=self.root, check=True,
                       stdout=subprocess.PIPE)
        return {p.name: p.read_bytes() for p in (self.root / "dist").iterdir()}

    def test_reproducible_build(self):
        first = self.build()
        self.assertEqual(set(first), {"software-factory-pack.zip", "software-factory.zip",
                                      "software-factory.md", "SHA256SUMS"})
        self.assertEqual(first, self.build())
        for name, blob in first.items():
            if name != "SHA256SUMS":
                self.assertIn(f"{hashlib.sha256(blob).hexdigest()}  {name}\n".encode(),
                              first["SHA256SUMS"])

    def test_editions(self):
        data = self.build()
        guide = data["software-factory.md"].decode()
        self.assertNotIn("private canary", guide)
        self.assertNotIn("](references/", guide)
        mandatory = ["LICENSE", "NOTICE.md", "SOURCES.md"]
        names = {p.parent.name for p in Path("skills").glob("*/SKILL.md")}
        for filename, count in [("software-factory-pack.zip", 11), ("software-factory.zip", 1)]:
            folder = self.root / filename[:-4]
            with zipfile.ZipFile(self.root / "dist" / filename) as z:
                self.assertIsNone(z.testzip())
                self.assertFalse(any("CONTINUE.md" in n or ".." in n for n in z.namelist()))
                z.extractall(folder)
            self.assertEqual(len(list(folder.rglob("SKILL.md"))), count)
            skill = folder / "software-factory"
            for instructions in (guide, (skill / "SKILL.md").read_text(encoding="utf-8")):
                self.assertIn("board.py <ledger.json> --live", instructions)
                for option in ("--board-url", "--resume open", "--resume closed", "--resume unknown"):
                    self.assertIn(option, instructions)
            for f in mandatory + ["references/continuation.md", "references/issue-tracking.md",
                                  "references/completion-loop.md", "references/model-selection.md"]:
                source = Path(f) if f in mandatory else Path("skills/software-factory") / f
                self.assertEqual((skill / f).read_text(encoding="utf-8"), source.read_text(encoding="utf-8"))
                self.assertIn(source.read_text(encoding="utf-8").strip(), guide)
            for name in ("board.py", "board.html", "check.py"):
                self.assertEqual((skill / "scripts" / name).read_bytes(), Path("tools", name).read_bytes())
            self.assertEqual({p.suffix for p in folder.rglob("*") if p.is_file()},
                             {".md", ".py", ".html", ""})
            for name in names - {"software-factory"}:
                body = Path("skills", name, "SKILL.md").read_text(encoding="utf-8").split("---\n", 2)[2].strip()
                target = (folder / name / "SKILL.md" if count == 11
                          else skill / "references" / (name + ".md"))
                self.assertIn(body, target.read_text(encoding="utf-8"))
                self.assertIn(body, guide)
            for link in re.findall(r"\]\(([^)]+)\)", (skill / "SKILL.md").read_text(encoding="utf-8")):
                self.assertTrue((skill / link).is_file(), link)

    def test_document_links(self):
        for path in Path(".").rglob("*.md"):
            if any(part.startswith(".") or part == "dist" for part in path.parts):
                continue
            for ref in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf8")):
                if not ref.startswith(("https://", "#")):
                    self.assertTrue((path.parent / ref.split("#")[0]).exists(), (path, ref))
