#!/usr/bin/env python3
"""Make one .zip per skill for Agent Builder (SKILL.md at the root of each zip).

  python tools/make_skill_zips.py            # writes build/skills/<skill>.zip

Agent Builder takes each skill as a .zip of up to 50 MB with SKILL.md at its root.
"""
from __future__ import annotations

import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS = ROOT / "appPackage" / "skills"
OUT = ROOT / "build" / "skills"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for skill in sorted(p for p in SKILLS.iterdir() if (p / "SKILL.md").exists()):
        target = OUT / f"{skill.name}.zip"
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(skill.rglob("*")):
                if f.is_file():
                    z.write(f, f.relative_to(skill).as_posix())
        print(f"wrote {target.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
