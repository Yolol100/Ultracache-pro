"""Offline regression: GitHub Actions support code must remain least privilege."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"

class ActionsSecurityTests(unittest.TestCase):
    def test_workflows_use_immutable_external_actions(self):
        files = sorted(WORKFLOWS.glob("*.yml")) + sorted(WORKFLOWS.glob("*.yaml"))
        self.assertGreaterEqual(len(files), 1)
        for path in files:
            body = path.read_text(encoding="utf-8")
            self.assertIn("\npermissions:\n", body, path.name)
            self.assertNotIn("write-all", body, path.name)
            self.assertNotIn("pull_request_target:", body, path.name)
            for action in re.findall(r"^\\s*(?:-\\s*)?uses:\\s*([^\\s#]+)", body, re.MULTILINE):
                if action.startswith("./"):
                    continue
                self.assertRegex(action, r"^[^@\\s]+@[a-f0-9]{40}$", path.name + ": " + action)

    def test_dependency_updates_for_actions_are_enabled(self):
        policy = (ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8")
        self.assertIn("package-ecosystem: github-actions", policy)
        self.assertIn("interval: weekly", policy)

if __name__ == "__main__":
    unittest.main()
