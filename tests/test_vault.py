"""Tests for vault-template/scripts/vault.py and scripts/new_vault.py. Run: python3 -m unittest discover tests"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DEMO = REPO / "examples" / "demo-vault"


def run(vault, *args):
    return subprocess.run([sys.executable, str(vault / "scripts" / "vault.py"), "--vault", str(vault), *args],
                          capture_output=True, text=True)


class VaultTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.vault = self.tmp / "v"
        shutil.copytree(DEMO, self.vault)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_demo_vault_is_clean(self):
        r = run(self.vault, "lint")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("0 errors", r.stdout)

    def test_template_is_clean(self):
        r = run(REPO / "vault-template", "lint")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_changed_raw_file_is_an_error(self):
        f = next((self.vault / "raw" / "imessage").rglob("*.md"))
        f.write_text(f.read_text() + "\nedited\n")
        r = run(self.vault, "lint")
        self.assertEqual(r.returncode, 1)
        self.assertIn("RAW FILE CHANGED", r.stdout)

    def test_manifest_never_overwrites_a_changed_hash(self):
        f = next((self.vault / "raw" / "imessage").rglob("*.md"))
        f.write_text(f.read_text() + "\nedited\n")
        r = run(self.vault, "manifest")
        self.assertEqual(r.returncode, 1)
        self.assertEqual(run(self.vault, "lint").returncode, 1)

    def test_item_without_provenance_is_an_error(self):
        f = self.vault / "items" / "2025-04-02-set-up-podcast-studio.md"
        f.write_text(f.read_text().replace("source_app: imessage", "source_app: \"\""))
        r = run(self.vault, "lint")
        self.assertEqual(r.returncode, 1)
        self.assertIn("no provenance", r.stdout)

    def test_broken_link_is_an_error(self):
        f = self.vault / "wiki" / "people" / "jordan-lee.md"
        f.write_text(f.read_text() + "\n[gone](../nowhere.md)\n")
        self.assertIn("broken link", run(self.vault, "lint").stdout)

    def test_find_matches_photo_alt_text(self):
        r = run(self.vault, "find", "studio", "photo")
        self.assertIn("image: Studio setup photo 1", r.stdout)

    def test_index_groups_by_status(self):
        run(self.vault, "index")
        text = (self.vault / "items" / "INDEX.md").read_text()
        self.assertIn("## Todo (2)", text)
        self.assertIn("## Done (1)", text)

    def test_find_understands_setup_pictures(self):
        # The real question is "where are the setup pictures Jordan sent me": no note says "pictures".
        r = run(self.vault, "find", "setup", "pictures")
        self.assertIn("items/2025-04-02-set-up-podcast-studio.md", r.stdout)
        self.assertIn("image: Studio setup photo 1", r.stdout)
        self.assertIn("from Jordan Lee via imessage", r.stdout)

    def test_find_ranks_items_before_raw(self):
        out = run(self.vault, "find", "studio").stdout.splitlines()
        first = next(l for l in out if l.endswith("]") or "[" in l)
        self.assertTrue(first.startswith("items/"), out)

    def test_open_lists_open_items_and_filters_by_sender(self):
        r = run(self.vault, "open", "--from", "Jordan Lee")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("past-client-newsletter-idea", r.stdout)
        self.assertNotIn("set-up-podcast-studio", r.stdout)  # done items are not open
        self.assertIn("open: ", r.stdout)

    def test_open_save_writes_a_clean_output(self):
        r = run(self.vault, "open", "--save")
        self.assertEqual(r.returncode, 0, r.stderr)
        import datetime
        saved = self.vault / "outputs" / f"{datetime.date.today().isoformat()}-open-items.md"
        self.assertTrue(saved.exists(), r.stdout)
        self.assertIn("type: output", saved.read_text())
        self.assertIn(saved.name, (self.vault / "outputs" / "README.md").read_text())
        lint = run(self.vault, "lint")
        self.assertEqual(lint.returncode, 0, lint.stdout)

    def test_quote_not_in_raw_is_an_error(self):
        f = self.vault / "items" / "2025-03-14-past-client-newsletter-idea.md"
        text = f.read_text()
        self.assertIn("> Idea.", text)
        f.write_text(text.replace("> Idea.", "> Idea. Budget is $5,000.", 1))
        r = run(self.vault, "lint")
        self.assertEqual(r.returncode, 1)
        self.assertIn("quote not found in its raw file", r.stdout)

    def test_find_takes_a_whole_question(self):
        r = run(self.vault, "find", "Where are the setup pictures Jordan sent me?")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("items/2025-04-02-set-up-podcast-studio.md", r.stdout)
        self.assertIn("match 'setup pictures jordan'", r.stdout)
        self.assertNotIn("CLAUDE.md", r.stdout)

    def test_find_shows_best_partial_match_for_a_question(self):
        # "printers" and "jordan" are in the note; "cost" and "office" aren't.
        r = run(self.vault, "find", "How much will printers cost for the office, Jordan?")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("items/2025-05-06-get-two-printer-quotes.md", r.stdout)
        self.assertRegex(r.stdout, r"match \d of the \d words")

    def test_find_with_no_match_says_so(self):
        r = run(self.vault, "find", "zebra xylophone")
        self.assertIn("find: 0 notes match 'zebra xylophone'", r.stdout)

    def test_lint_accepts_raw_path_relative_to_the_note(self):
        f = self.vault / "items" / "2025-05-06-get-two-printer-quotes.md"
        f.write_text(f.read_text().replace("raw: raw/", "raw: ../raw/", 1))
        r = run(self.vault, "lint")
        self.assertNotIn("raw file not found", r.stdout)

    def test_lint_catches_a_changed_raw_file(self):
        run(self.vault, "manifest")
        raw = next((self.vault / "raw" / "imessage").rglob("*.md"))
        raw.write_text(raw.read_text() + "edited\n")
        r = run(self.vault, "lint")
        self.assertEqual(r.returncode, 1)
        self.assertIn("RAW FILE CHANGED", r.stdout)

    def test_find_matches_irregular_plurals(self):
        f = self.vault / "items" / "2025-04-02-set-up-podcast-studio.md"
        f.write_text(f.read_text() + "\nThe shelf is in the corner.\n")
        self.assertIn("set-up-podcast-studio", run(self.vault, "find", "shelves").stdout)

    def test_from_handle_is_in_templates(self):
        for f in ["templates/item.md", "templates/raw.md"]:
            self.assertIn("from_handle:", (REPO / "vault-template" / f).read_text(), f)

    def test_demo_uses_the_same_rules_and_script(self):
        shared = ["AGENTS.md", "HOME.md", "scripts/vault.py", ".obsidian/app.json"]
        shared += [f"templates/{p.name}" for p in (REPO / "vault-template" / "templates").glob("*.md")]
        shared += [f"_meta/dashboards/{p.name}" for p in (REPO / "vault-template" / "_meta" / "dashboards").glob("*")]
        for f in shared:
            self.assertEqual((DEMO / f).read_text(), (REPO / "vault-template" / f).read_text(), f)

    def test_new_vault_refuses_non_empty_folder(self):
        target = self.tmp / "existing"
        target.mkdir()
        (target / "note.md").write_text("mine")
        r = subprocess.run([sys.executable, str(REPO / "scripts" / "new_vault.py"), str(target)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertEqual((target / "note.md").read_text(), "mine")

    def test_new_vault_creates_clean_vault(self):
        target = self.tmp / "fresh"
        r = subprocess.run([sys.executable, str(REPO / "scripts" / "new_vault.py"), str(target)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(run(target, "lint").returncode, 0)


if __name__ == "__main__":
    unittest.main()
