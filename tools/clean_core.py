#!/usr/bin/env python3
"""Build a clean KOA folder from a KOA package ZIP, for your OneDrive or SharePoint (Copilot Chat or the agent).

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
- Keeps the package's three root folders: 00_COS_Core (cleaned), and 01_Active_Projects and 02_Reference_Knowledge
  created empty with a README.md each, for you to add your own projects and reference material.
- Writes KOA_CLEAN_MANIFEST.json next to the three folders: every file written, with its size and SHA-256 (left-out
  files are only counted, never named).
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
import hashlib

ROOTS_README = {
    "01_Active_Projects": (
        "# 01_Active_Projects\n\n"
        "Project workspace: put one folder per project here, with its scope, lifecycle, sources, decisions, artifacts,\n"
        "tests and evidence. This clean KOA build ships it empty; add only projects you are allowed to store in this\n"
        "location, and follow your organization's rules for customer data.\n\n"
        "Không gian dự án: mỗi dự án một thư mục, gồm phạm vi, lifecycle, nguồn, quyết định, artifact, kiểm thử và bằng\n"
        "chứng. Bản build sạch này để trống; chỉ thêm dự án bạn được phép lưu ở đây và theo quy định của tổ chức về dữ liệu\n"
        "khách hàng.\n"
    ),
    "02_Reference_Knowledge": (
        "# 02_Reference_Knowledge\n\n"
        "Reusable knowledge: sources, patterns and lessons with provenance and applicability. This clean KOA build ships\n"
        "it empty; add reference material you are allowed to store in this location.\n\n"
        "Tri thức dùng lại: nguồn, mẫu và bài học kèm provenance và phạm vi áp dụng. Bản build sạch này để trống; thêm tài\n"
        "liệu tham khảo bạn được phép lưu ở đây.\n"
    ),
}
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
    base = out.joinpath(*(core_root or ()))
    for root, text in ROOTS_README.items():
        (base / root).mkdir(parents=True, exist_ok=True)
        (base / root / "README.md").write_text(text, encoding="utf-8")
    files = sorted(f for f in base.rglob("*") if f.is_file() and f.name != "KOA_CLEAN_MANIFEST.json")
    manifest = {
        "kind": "KOA clean build",
        "roots": ["00_COS_Core", *ROOTS_README],
        "files": [{"path": f.relative_to(base).as_posix(), "size": f.stat().st_size,
                   "sha256": hashlib.sha256(f.read_bytes()).hexdigest()} for f in files],
        "left_out_for_terms_or_email": left_out,
    }
    (base / "KOA_CLEAN_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    report = {"copied": copied, "left_out_for_terms_or_email": left_out, "terms_used": len(terms),
              "response_contract": contract.relative_to(out).as_posix(),
              "manifest": (base / "KOA_CLEAN_MANIFEST.json").relative_to(out).as_posix(), "files_in_manifest": len(files)}
    (out / "clean_core_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
