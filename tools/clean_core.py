#!/usr/bin/env python3
"""Copy only the generic KOA core out of a KOA package ZIP, for use as the agent's SharePoint knowledge.

  python tools/clean_core.py KOA.zip OUT_DIR --terms my-terms.txt

- Copies 00_COS_Core only: project packs (01_Active_Projects) and reference material (02_Reference_Knowledge) are
  never copied.
- Leaves out every file whose name or text contains a term from --terms (one term per line, case ignored), or an
  e-mail address. Put your project names, customer names, company names and internal hosts in that file and keep it
  private: never commit it.
- Office files and archives are opened and their XML text is checked the same way.
- Adds the KOA response contract (koa/contract/KOA_RESPONSE_CONTRACT.md in this repo) to
  00_COS_Core/11_Artifact_Contracts_Templates/prompt_contracts/, so Copilot Chat can read the same answer rules as
  the agent.
- Writes OUT_DIR/clean_core_report.json with what was copied and how many files were left out (no file names).
The ZIP itself is not changed. Nothing in the ZIP is run.
"""
from __future__ import annotations

import argparse
import io
import json
import pathlib
import re
import sys
import zipfile

CONTRACT = pathlib.Path(__file__).resolve().parent.parent / "koa" / "contract" / "KOA_RESPONSE_CONTRACT.md"
CONTRACT_DIR = ("00_COS_Core", "11_Artifact_Contracts_Templates", "prompt_contracts")
EMAIL = re.compile(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def dirty(data: bytes, name: str, terms: list[bytes]) -> bool:
    low = data.lower() + b"\n" + name.lower().encode()
    if any(t in low for t in terms) or EMAIL.search(data):
        return True
    if name.lower().endswith((".xlsx", ".docx", ".pptx", ".zip")):
        try:
            inner = zipfile.ZipFile(io.BytesIO(data))
            return any(dirty(inner.read(n), n, terms) for n in inner.namelist() if not n.endswith("/"))
        except zipfile.BadZipFile:
            return True
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("package")
    ap.add_argument("out")
    ap.add_argument("--terms", required=True, help="private file, one term per line")
    a = ap.parse_args()
    terms = [t.strip().lower().encode() for t in pathlib.Path(a.terms).read_text(encoding="utf-8").splitlines() if t.strip()]
    out = pathlib.Path(a.out)
    copied = left_out = 0
    core_root = None
    with zipfile.ZipFile(a.package) as z:
        for info in z.infolist():
            parts = pathlib.PurePosixPath(info.filename).parts
            if info.is_dir() or "00_COS_Core" not in parts or ".." in parts or info.filename.startswith("/"):
                continue
            if core_root is None:
                core_root = parts[: parts.index("00_COS_Core")]
            data = z.read(info)
            if dirty(data, info.filename, terms):
                left_out += 1
                continue
            target = out.joinpath(*parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            copied += 1
    contract = out.joinpath(*(core_root or ()), *CONTRACT_DIR, CONTRACT.name)
    contract.parent.mkdir(parents=True, exist_ok=True)
    contract.write_bytes(CONTRACT.read_bytes())
    report = {"copied": copied, "left_out_for_terms_or_email": left_out, "terms_used": len(terms),
              "response_contract": contract.relative_to(out).as_posix()}
    (out / "clean_core_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
