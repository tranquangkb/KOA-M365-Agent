#!/usr/bin/env python3
"""Check that the KOA files shared by KOA-M365-Agent and KOA Kit are the same in both repositories.

  python check_shared.py                 # this repository against koa-shared.json
  python check_shared.py --other ../kit  # also compare with a checkout of the other repository, file by file
  python check_shared.py --update        # after you changed a shared file: record its new hash (then make the same
                                         # change in the other repository and run --update there too)

koa-shared.json sits at the root of both repositories, with the same content. Each pair names a file, a folder or a
Markdown section (`path#Heading`) in KOA-M365-Agent ("m365") and in KOA Kit ("kit"). Hashes are SHA-256 of the
bytes, written "sha256:<hex>" and keyed by the KOA-M365-Agent path; a section is hashed from its "## Heading" line to
the next "## " line.
The same script is in both repositories (tools/ and tools/koa/). Exit code 0 when everything matches, 1 otherwise.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

MANIFEST = "koa-shared.json"
MARKERS = {"m365": "appPackage/manifest.json", "kit": "tools/cpk/cpk_init.py"}


def find_root(start: pathlib.Path) -> pathlib.Path:
    for p in [start, *start.parents]:
        if (p / MANIFEST).is_file():
            return p
    sys.exit(f"{MANIFEST} not found above {start}")


def side_of(root: pathlib.Path) -> str:
    for side, marker in MARKERS.items():
        if (root / marker).is_file():
            return side
    sys.exit(f"{root} is neither KOA-M365-Agent nor KOA Kit")


def section(text: str, heading: str) -> str | None:
    lines, out, inside = text.splitlines(), [], False
    for line in lines:
        if line.startswith("## "):
            if inside:
                break
            inside = line[3:].strip() == heading
        if inside:
            out.append(line)
    return "\n".join(out).rstrip() + "\n" if out else None


def read(root: pathlib.Path, ref: str) -> bytes | None:
    path, _, heading = ref.partition("#")
    f = root / path
    if not f.is_file():
        return None
    if not heading:
        return f.read_bytes()
    s = section(f.read_text(encoding="utf-8"), heading)
    return None if s is None else s.encode()


def expand(root: pathlib.Path, pairs: list[dict], side: str) -> dict[str, str]:
    """m365 key -> path or section ref on this side, with folders expanded to their files."""
    out = {}
    for pair in pairs:
        mine, key = pair[side], pair["m365"]
        folder = root / mine
        if "#" not in mine and folder.is_dir():
            for f in sorted(folder.rglob("*")):
                if f.is_file() and "__pycache__" not in f.parts:
                    rel = f.relative_to(folder).as_posix()
                    out[f"{key}/{rel}"] = f"{mine}/{rel}"
        else:
            out[key] = mine
    return out


def sha(data: bytes) -> str:
    # The "sha256:" prefix keeps secret scanners from reading "path": "<hex>" as a key and its secret.
    return "sha256:" + hashlib.sha256(data).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=".")
    ap.add_argument("--other", help="a checkout of the other repository")
    ap.add_argument("--update", action="store_true", help="record the hashes of this repository's shared files")
    a = ap.parse_args()
    root = find_root(pathlib.Path(a.root).resolve())
    side = side_of(root)
    other_side = "kit" if side == "m365" else "m365"
    manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    local = expand(root, manifest["pairs"], side)
    if a.update:
        manifest["hashes"] = {k: sha(read(root, ref) or b"") for k, ref in sorted(local.items())}
        (root / MANIFEST).write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"recorded {len(local)} shared files; make the same change in the other repository and run --update "
              "there")
        return 0
    problems = []
    hashes = manifest.get("hashes", {})
    for key in sorted(set(hashes) - set(local)):
        problems.append(f"missing here: {key} (expected at the {side} path for it)")
    for key, ref in sorted(local.items()):
        data = read(root, ref)
        if data is None:
            problems.append(f"missing here: {ref}")
        elif key not in hashes:
            problems.append(f"new shared file not in {MANIFEST}: {ref}; add it in both repositories and run --update")
        elif sha(data) != hashes[key]:
            problems.append(f"changed: {ref}; make the same change in the other repository ({other_side}), then run "
                            "--update in both")
    if a.other:
        oroot = pathlib.Path(a.other).resolve()
        if side_of(oroot) != other_side:
            sys.exit(f"--other {oroot} is not the {other_side} repository")
        if (oroot / MANIFEST).read_bytes() != (root / MANIFEST).read_bytes():
            problems.append(f"{MANIFEST} differs between the two repositories")
        other = expand(oroot, manifest["pairs"], other_side)
        for key in sorted(set(local) | set(other)):
            mine = read(root, local[key]) if key in local else None
            theirs = read(oroot, other[key]) if key in other else None
            if mine != theirs:
                problems.append(f"differs: {local.get(key, '-')} here, {other.get(key, '-')} in {other_side}")
    for p in problems:
        print(f"FAIL {p}")
    print(f"{len(local)} shared files checked on the {side} side"
          + (f" and against {other_side}" if a.other else "") + f"; {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
