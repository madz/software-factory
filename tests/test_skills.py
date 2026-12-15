"""Distribution contracts. Evaluate model decisions separately with scenarios.md."""
import re
import unittest
from pathlib import Path


class Skills(unittest.TestCase):
    def manifest(self, name):
        path = Path("skills", name, "SKILL.md")
        self.assertTrue(path.is_file(), str(path))
        start, header, body = path.read_text(encoding="utf8").split("---\n", 2)
        self.assertEqual(start, "")
        fields = dict(line.split(": ", 1) for line in header.splitlines())
        self.assertEqual(fields["name"], name)
        self.assertTrue(1 <= len(fields["description"]) <= 1024)
        self.assertTrue(body.strip())
        return body

    def test_intake_contract(self):
        for name in ("software-factory", "factory-design", "factory-plan"):
            with self.subTest(name=name):
                self.manifest(name)
