"""Distribution contracts. Evaluate model decisions separately with scenarios.md."""
import json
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
        for name in ("software-factory", "factory-grill", "factory-design", "factory-plan"):
            with self.subTest(name=name):
                self.manifest(name)

    def test_execution_modules_and_examples(self):
        for name in ("factory-swarm", "factory-build", "factory-verify", "factory-proof", "factory-review"):
            with self.subTest(name=name):
                self.manifest(name)
        for name in ("invoice", "job", "proof-report", "board"):
            path = Path("examples", name + ".html")
            self.assertTrue(path.is_file(), str(path))
            self.assertNotRegex(path.read_text(encoding="utf8"), r'(src|href)="https?://')

    def test_complete_skill_set(self):
        expected = {"software-factory", "factory-grill", "factory-design", "factory-plan",
                    "factory-swarm", "factory-build", "factory-verify", "factory-proof",
                    "factory-review", "factory-pr", "factory-merge"}
        self.assertEqual({p.parent.name for p in Path("skills").glob("*/SKILL.md")}, expected)
        for name in expected:
            self.manifest(name)

    def test_continuation_contract(self):
        skill = self.manifest("software-factory")
        reference = Path("skills/software-factory/references/continuation.md")
        self.assertIn("references/continuation.md", re.findall(r"\]\(([^)]+)\)", skill))
        self.assertTrue(reference.is_file(), str(reference))
        sample = Path("examples/continuation.md").read_text()
        prompts = re.findall(r"```text\n(.*?)\n```", sample, re.S)
        self.assertEqual(len(prompts), 2)
        for prompt in prompts:
            self.assertNotIn("/Users/", prompt)
            self.assertNotIn("{{", prompt)

    def test_issue_tracking_reference_is_discoverable(self):
        skill = self.manifest("software-factory")
        link = "references/issue-tracking.md"
        self.assertIn(link, re.findall(r"\]\(([^)]+)\)", skill))
        source = Path("skills/software-factory", link)
        self.assertTrue(source.is_file())
        examples = re.findall(r"```markdown\n(.*?)\n```", source.read_text(), re.S)
        self.assertEqual(len(examples), 2, "Need issue and milestone templates")

    def test_completion_loop_reference_is_discoverable(self):
        skill = self.manifest("software-factory")
        link = "references/completion-loop.md"
        self.assertIn(link, re.findall(r"\]\(([^)]+)\)", skill))
        source = Path("skills/software-factory", link)
        self.assertTrue(source.is_file())
        text = source.read_text(encoding="utf8")
        self.assertIn("check-loop", text)
        self.assertIn("circuit breaker", text.lower())

    def test_models_are_chosen_before_any_other_step(self):
        skill = self.manifest("software-factory")
        link = "references/model-selection.md"
        self.assertIn(link, re.findall(r"\]\(([^)]+)\)", skill))
        headings = re.findall(r"^## (.+)$", skill, re.M)
        self.assertEqual(headings[:2], ["Choose models first", "Start or resume"])
        source = Path("skills/software-factory", link)
        self.assertTrue(source.is_file())
        text = source.read_text(encoding="utf8")
        for keyword in ("read-only", "**Planning**", "**Implementation**", "**Verification and review**",
                        "defaults", "Never invent", "consent", "silently", "Only one model",
                        "newest first", "interactive question tool", "Round 1: models", "Round 2: effort",
                        "Never guess a version", "--effort LEVEL"):
            with self.subTest(keyword=keyword):
                self.assertIn(keyword, text)
        record = json.loads(re.search(r"```json\n(.*?)\n```", text, re.S).group(1))
        self.assertEqual(set(record["models"]), {"planning", "implementation", "verification_review"})
        for choice in record["models"].values():
            self.assertEqual(set(choice), {"agent", "model", "effort"})
        self.assertIn("chosen models", self.manifest("factory-swarm"))

    def test_handoff_carries_model_choices(self):
        source = Path("skills/software-factory/references/continuation.md")
        for prompt in re.findall(r"```text\n(.*?)\n```", source.read_text(encoding="utf8"), re.S):
            self.assertIn("Models [", prompt)

    def test_verify_skill_covers_isolation_seeding_and_teardown(self):
        body = self.manifest("factory-verify").lower()
        for keyword in ("emulator", "seed", "reload", "teardown", "abort",
                        "localhost browser", "phone emulator", "simulator", "staging", "headless"):
            with self.subTest(keyword=keyword):
                self.assertIn(keyword, body)

    def test_proof_skill_and_plain_plan_summary(self):
        proof = self.manifest("factory-proof").lower()
        for keyword in ("screenshot", "html", "redact", "chat", "github issue", "data:"):
            with self.subTest(keyword=keyword):
                self.assertIn(keyword, proof)
        plan = self.manifest("factory-plan").lower()
        self.assertIn("plain-english summary", plan)

    def test_design_skill_requires_product_matched_mockup(self):
        design = self.manifest("factory-design").lower()
        for keyword in ("theme tokens", "navigation", "wireframe", "self-contained", "fictitious"):
            with self.subTest(keyword=keyword):
                self.assertIn(keyword, design)

    def test_grill_skill_covers_frontier_improvements_and_brief(self):
        grill = self.manifest("factory-grill").lower()
        for keyword in ("frontier", "recommended", "suggested improvements",
                        "agreed decision brief", "skip grill", "trivial-task"):
            with self.subTest(keyword=keyword):
                self.assertIn(keyword, grill)

    def test_handoff_carries_tracker_identity_and_pending_writes(self):
        source = Path("skills/software-factory/references/continuation.md")
        prompts = re.findall(r"```text\n(.*?)\n```", source.read_text(encoding="utf8"), re.S)
        self.assertEqual(len(prompts), 2)
        for prompt in prompts:
            with self.subTest(prompt=prompt.splitlines()[0]):
                self.assertIn("issue URL", prompt)
                self.assertIn("pending update", prompt)
                self.assertIn("Loop", prompt)
                self.assertIn("remaining", prompt)
