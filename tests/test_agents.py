"""Tests for scripts/agents.py: every agent file points at one shared source. Run: python3 -m unittest discover tests"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import agents  # noqa: E402

PLACES = [REPO, REPO / "vault-template", REPO / "examples" / "demo-vault"]


def script(*args):
    return subprocess.run([sys.executable, str(REPO / "scripts" / "agents.py"), *args], capture_output=True, text=True)


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_everything_is_in_sync(self):
        r = script("check")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_every_skill_folder_resolves_to_the_shared_skills(self):
        names = agents.skill_names()
        self.assertEqual(names, ["wiki-ingest", "wiki-lint", "wiki-query", "wiki-review"])
        for place in PLACES:
            for sd in agents.SKILL_DIRS:
                for n in names:
                    f = place / sd / n / "SKILL.md"
                    self.assertTrue(f.is_file(), f)
                    self.assertEqual(f.read_text(), (REPO / "skills" / n / "SKILL.md").read_text(), f)

    def test_agent_files_exist_everywhere(self):
        for place in PLACES:
            for rel in [".agents/skills", ".claude/skills", ".kiro/skills", ".grok/skills", "CLAUDE.md",
                        "GEMINI.md", ".github/copilot-instructions.md", ".aider.conf.yml"]:
                self.assertTrue((place / rel).exists(), place / rel)

    def test_no_folders_that_no_agent_needs(self):
        # Each of these agents reads AGENTS.md and .agents/skills or .claude/skills itself;
        # a .hermes.md would stop Hermes from loading AGENTS.md at all.
        for place in PLACES:
            for rel in [".cursor", ".windsurf", ".kiro/steering", ".agent", ".clinerules", ".pi", ".hermes.md"]:
                self.assertFalse((place / rel).exists(), place / rel)
            dots = {p.name for p in place.iterdir() if p.name.startswith(".")}
            allowed = {".agents", ".claude", ".kiro", ".grok", ".github", ".aider.conf.yml", ".obsidian",
                       ".gitignore", ".git", ".claude-plugin"}
            self.assertEqual(dots - allowed, set(), place)

    def test_every_skill_folder_is_documented(self):
        doc = (REPO / "docs" / "connect-your-agent.md").read_text()
        for sd in agents.SKILL_DIRS:
            self.assertIn(f"`{sd}/`", doc, sd)
        self.assertTrue((REPO / "AGENTS.md").is_file())
        self.assertTrue((REPO / "SKILL.md").is_file())

    def test_rule_files_link_to_files_that_exist(self):
        for place in PLACES:
            for rel in agents.files_for(place, place != REPO):
                f = place / rel
                for target in re.findall(r"\]\(([^)#]+)\)", f.read_text()):
                    self.assertTrue((f.parent / target).is_file(), f"{f}: {target}")

    def test_vault_claude_and_gemini_import_the_rules(self):
        for v in PLACES[1:]:
            for name in ["CLAUDE.md", "GEMINI.md"]:
                self.assertIn("@AGENTS.md", (v / name).read_text())

    def test_new_vault_gets_real_copies_not_links(self):
        target = self.tmp / "fresh"
        r = subprocess.run([sys.executable, str(REPO / "scripts" / "new_vault.py"), str(target)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        for sd in agents.SKILL_DIRS:
            d = target / sd / "wiki-ingest"
            self.assertFalse(d.is_symlink(), d)
            self.assertTrue((d / "SKILL.md").is_file(), d)

    def test_new_vault_installs_skills_into_a_global_folder(self):
        target, skills = self.tmp / "v", self.tmp / "home" / ".agents" / "skills"
        r = subprocess.run([sys.executable, str(REPO / "scripts" / "new_vault.py"), str(target), "--skills", str(skills)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(sorted(p.name for p in skills.iterdir()), agents.skill_names())
        r = subprocess.run([sys.executable, str(REPO / "scripts" / "new_vault.py"), str(self.tmp / "v2"), "--skills", str(skills)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("skipped skill wiki-ingest", r.stdout)

    def test_install_adds_skills_and_keeps_your_own_files(self):
        v = self.tmp / "mine"
        v.mkdir()
        shutil.copy(REPO / "vault-template" / "AGENTS.md", v / "AGENTS.md")
        (v / "CLAUDE.md").write_text("my own notes for Claude\n")
        (v / "notes.md").write_text("mine\n")
        r = script("install", str(v))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((v / "CLAUDE.md").read_text(), "my own notes for Claude\n")
        self.assertEqual((v / "notes.md").read_text(), "mine\n")
        self.assertTrue((v / ".agents" / "skills" / "wiki-query" / "SKILL.md").is_file())
        self.assertTrue((v / ".claude" / "skills" / "wiki-query" / "SKILL.md").is_file())
        self.assertIn("kept your CLAUDE.md", r.stdout)
        # an older copy of our own skill is updated in place
        old = v / ".agents" / "skills" / "wiki-query" / "SKILL.md"
        old.write_text(old.read_text() + "\nold line\n")
        script("install", str(v))
        self.assertNotIn("old line", old.read_text())

    def test_zip_makes_upload_bundles(self):
        r = script("zip", str(self.tmp / "dist"))
        self.assertEqual(r.returncode, 0, r.stderr)
        with zipfile.ZipFile(self.tmp / "dist" / "wiki-ingest.zip") as z:
            self.assertIn("wiki-ingest/SKILL.md", z.namelist())
        with zipfile.ZipFile(self.tmp / "dist" / "sunshines-ai-wiki.zip") as z:
            names = z.namelist()
        self.assertIn("sunshines-ai-wiki/SKILL.md", names)
        self.assertIn("sunshines-ai-wiki/vault-template/AGENTS.md", names)
        self.assertIn("sunshines-ai-wiki/scripts/new_vault.py", names)
        self.assertFalse(any("/raw/imessage/" in n for n in names))

    def test_plugin_manifests_agree(self):
        claude = json.loads((REPO / ".claude-plugin" / "plugin.json").read_text())
        portable = json.loads((REPO / "plugin.json").read_text())
        gemini = json.loads((REPO / "gemini-extension.json").read_text())
        market = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text())
        self.assertEqual({claude["name"], portable["name"], gemini["name"], market["plugins"][0]["name"]}, {"sunshines-ai-wiki"})
        self.assertEqual({claude["version"], portable["version"], gemini["version"]}, {claude["version"]})
        self.assertEqual(claude["license"], "Apache-2.0")
        self.assertTrue((REPO / gemini["contextFileName"]).is_file())

    def test_root_skill_is_valid_and_its_links_resolve(self):
        text = (REPO / "SKILL.md").read_text()
        self.assertTrue(text.startswith("---\nname: sunshines-ai-wiki\ndescription: "))
        for target in re.findall(r"\]\(([^)#]+)\)", text):
            self.assertTrue((REPO / target).exists(), target)
        self.assertTrue((REPO / "scripts" / "new_vault.py").is_file())

    def test_skill_frontmatter_is_valid(self):
        for n in agents.skill_names():
            lines = (REPO / "skills" / n / "SKILL.md").read_text().splitlines()
            self.assertEqual(lines[0], "---")
            self.assertEqual(lines[1], f"name: {n}")
            self.assertTrue(lines[2].startswith("description: "))
            # Kiro and the Agent Skills spec cap the description at 1024 characters and the
            # name at 64 lowercase letters, digits and hyphens, matching the folder.
            self.assertLessEqual(len(lines[2]) - len("description: "), 1024)
            self.assertRegex(n, r"^[a-z0-9-]{1,64}$")


if __name__ == "__main__":
    unittest.main()
