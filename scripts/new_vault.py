#!/usr/bin/env python3
"""Create a new vault from vault-template/.

  python3 scripts/new_vault.py ~/Vaults/Work
  python3 scripts/new_vault.py ~/Vaults/Work --skills ~/.claude/skills

Refuses to write into a folder that already has files in it, so an existing
vault is never overwritten. To bring an existing vault onto the recipe, see
docs/existing-vault.md.
"""
import argparse
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", help="folder for the new vault (must be empty or not exist)")
    ap.add_argument("--skills", help="also copy the agent skills into this skills folder (for example ~/.claude/skills)")
    args = ap.parse_args()
    target = Path(args.target).expanduser().resolve()
    if target.exists() and any(target.iterdir()):
        print(f"refusing: {target} is not empty. See docs/existing-vault.md to adopt an existing vault.", file=sys.stderr)
        return 1
    shutil.copytree(HERE / "vault-template", target, dirs_exist_ok=True)
    print(f"vault created: {target}")
    if args.skills:
        dest = Path(args.skills).expanduser().resolve()
        dest.mkdir(parents=True, exist_ok=True)
        for skill in sorted(p for p in (HERE / "skills").iterdir() if (p / "SKILL.md").is_file()):
            if (dest / skill.name).exists():
                print(f"skipped skill {skill.name}: already in {dest}")
                continue
            shutil.copytree(skill, dest / skill.name)
            print(f"skill installed: {dest / skill.name}")
    print("next: open the folder in Obsidian (Open folder as vault), fill in _meta/vault.md, drop sources in 00-inbox/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
