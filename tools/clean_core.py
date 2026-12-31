#!/usr/bin/env python3
"""Build a clean KOA folder from a KOA package ZIP, for your OneDrive or SharePoint (Copilot Chat or the agent).

  python tools/clean_core.py KOA.zip OUT_DIR --terms my-terms.txt [--approved-deletions approved.txt]
                             [--keep-all-formats]

Rule: every file in 00_COS_Core is kept, as itself or as its Markdown version. The tool may add files and edit text;
it never deletes a core file on its own. Deleting one needs the owner's approval with a reason. One deletion is
approved by the framework owner (2026-12-31) and is the default: standard formats only (see below).

- 00_COS_Core: every file is copied with the same folders and name. Text that matches a term from --terms (one term
  per line, case ignored) or an e-mail address is replaced in place with [REDACTED_<n>] (n = the term's line in the
  terms file, so different terms stay different) or [REDACTED_EMAIL]; inside Excel files without brackets. This works
  in plain text files and inside Office files (xlsx, docx, pptx) and ZIPs, whose XML is edited and the file rebuilt.
  Put your project names, customer names, company names and internal hosts in the terms file and keep it private:
  never commit it.
- A core file that cannot be redacted safely (a term in its name, a binary such as a PDF or image, a damaged file, or
  text that still matches after redaction) is not written. It is listed as PENDING_APPROVAL in
  OUT_DIR/clean_core_actions.json and the tool exits with code 2. Decide for each one: fix the source, or approve its
  deletion by adding a line "<path><TAB><reason>" to an approvals file and running again with --approved-deletions.
- Standard formats only (default): in 00_COS_Core the build keeps Markdown, JSON and YAML files. Every other core file
  (scripts, CSV, Excel, text, logs, ZIP, Word and so on) is replaced by its Markdown version <file>.md, which then
  holds the content; the original is left out of the build. Reason, approved by the framework owner on 2026-12-31:
  keep only standard formats so Copilot reads them reliably. Each one is listed in KOA_CLEAN_MANIFEST.json under
  removed_non_standard with its path, type, original SHA-256 (as in the package manifest) and its Markdown version.
  A file whose Markdown version could not be made is kept as it is. --keep-all-formats keeps every original as well.
- Adds the KOA response contract (koa/contract/KOA_RESPONSE_CONTRACT.md in this repo) to
  00_COS_Core/11_Artifact_Contracts_Templates/prompt_contracts/, and the four output document templates
  (koa/templates/*.md) to 00_COS_Core/11_Artifact_Contracts_Templates/output_templates/, and the KOA Markdown
  knowledge standard with its templates (koa/knowledge/) to
  00_COS_Core/09_Project_Isolation_Adapters/project_knowledge_standard_md/. These are new files.
- Keeps the package's three root folders: 01_Active_Projects and 02_Reference_Knowledge are created empty with a
  README.md each, for your own projects and reference material. Their package content is never copied.
- Writes KOA_CLEAN_MANIFEST.json next to the three folders: every file in the build with size, SHA-256 and whether it
  was redacted, the files left out as non-standard, plus counts.
- Writes OUT_DIR/clean_core_actions.json (the action for every core file, with paths: keep it on your computer, it can
  name private things) and OUT_DIR/clean_core_report.json (counts only).
The ZIP itself is not changed. Nothing in the ZIP is run.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import pathlib
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

CONTRACT = pathlib.Path(__file__).resolve().parent.parent / "koa" / "contract" / "KOA_RESPONSE_CONTRACT.md"
CONTRACT_DIR = ("00_COS_Core", "11_Artifact_Contracts_Templates", "prompt_contracts")
TEMPLATES = CONTRACT.parent.parent / "templates"
TEMPLATES_DIR = ("00_COS_Core", "11_Artifact_Contracts_Templates", "output_templates")
KNOWLEDGE = CONTRACT.parent.parent / "knowledge"
KNOWLEDGE_DIR = ("00_COS_Core", "09_Project_Isolation_Adapters", "project_knowledge_standard_md")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
ARCHIVES = (".xlsx", ".xlsm", ".docx", ".docm", ".pptx", ".pptm", ".zip")
TERM_MARK, EMAIL_MARK = "[REDACTED_{}]", "[REDACTED_EMAIL]"
# Inside Excel files the marks have no brackets: Excel does not allow [ ] in sheet names.
XL_MARKS = ("REDACTED_{}", "REDACTED_EMAIL")
STANDARD = (".md", ".json", ".yaml", ".yml")
STANDARD_REASON = ("Standard formats only (md, json, yaml) so Copilot reads the KOA folder reliably; the content is in "
                   "the Markdown version. Approved by the framework owner on 2026-12-31.")
SHEET_BAD = re.compile(r"[\[\]:*?/\\]")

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


class CannotRedact(Exception):
    pass


def decode_text(data: bytes) -> tuple[str, str] | None:
    """Return (text, encoding) for text files, None for binaries."""
    for bom, enc in ((b"\xef\xbb\xbf", "utf-8-sig"), (b"\xff\xfe", "utf-16"), (b"\xfe\xff", "utf-16")):
        if data.startswith(bom):
            try:
                return data.decode(enc), enc
            except UnicodeDecodeError:
                return None
    if b"\x00" in data:
        return None
    try:
        return data.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        return None


class Redactor:
    def __init__(self, terms: list[str]):
        self.terms = [t for t in terms if t]
        self.index = {t.lower(): i for i, t in enumerate(self.terms, 1)}
        self.pattern = re.compile("|".join(re.escape(t) for t in sorted(self.terms, key=len, reverse=True)),
                                  re.IGNORECASE) if self.terms else None

    def text_hits(self, text: str) -> bool:
        return bool((self.pattern and self.pattern.search(text)) or EMAIL.search(text))

    def name_hit(self, name: str) -> bool:
        return bool(self.pattern and self.pattern.search(name))

    def bytes_hit(self, data: bytes) -> bool:
        low = data.lower()
        return any(t.lower().encode() in low for t in self.terms) or bool(EMAIL.search(data.decode("latin-1")))

    def redact_text(self, text: str, marks: tuple[str, str] = (TERM_MARK, EMAIL_MARK)) -> tuple[str, int]:
        n = 0
        if self.pattern:
            # One numbered mark per term, so names that differed stay different (sheet names, ids, keys).
            text, k = self.pattern.subn(lambda m: marks[0].format(self.index.get(m.group(0).lower(), 0)), text)
            n += k
        text, k = EMAIL.subn(marks[1], text)
        return text, n + k

    def redact(self, data: bytes, name: str, marks: tuple[str, str] = (TERM_MARK, EMAIL_MARK)) -> tuple[bytes, int]:
        """Return the cleaned bytes and the number of replacements, or raise CannotRedact."""
        if name.lower().endswith(ARCHIVES):
            return self.redact_archive(data, name)
        decoded = decode_text(data)
        if decoded is None:
            if self.bytes_hit(data):
                raise CannotRedact("binary file holds a term or an e-mail address")
            return data, 0
        text, enc = decoded
        if not self.text_hits(text):
            return data, 0
        new, n = self.redact_text(text, marks)
        if self.text_hits(new):
            raise CannotRedact("text still matches after redaction")
        return new.encode(enc), n

    def redact_archive(self, data: bytes, outer: str = "") -> tuple[bytes, int]:
        excel = outer.lower().endswith((".xlsx", ".xlsm"))
        marks = XL_MARKS if excel else (TERM_MARK, EMAIL_MARK)
        try:
            src = zipfile.ZipFile(io.BytesIO(data))
            infos = src.infolist()
        except zipfile.BadZipFile as exc:
            raise CannotRedact("damaged archive") from exc
        total = 0
        members = []
        for info in infos:
            if info.is_dir():
                members.append((info, info.filename, b""))
                continue
            new, n = self.redact(src.read(info), info.filename, marks)
            name = info.filename
            if self.name_hit(name):
                name, k = self.pattern.subn(lambda m: f"REDACTED_{self.index.get(m.group(0).lower(), 0)}", name)
                n += k
            members.append((info, name, new))
            total += n
        if total == 0:
            return data, 0
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as out:
            for info, name, content in members:
                copy = zipfile.ZipInfo(name, date_time=info.date_time)
                copy.compress_type = info.compress_type
                copy.external_attr = info.external_attr
                copy.create_system = info.create_system
                out.writestr(copy, content)
        result = buf.getvalue()
        try:
            check = zipfile.ZipFile(io.BytesIO(result))
            if check.testzip() is not None or len(check.namelist()) != len(infos):
                raise CannotRedact("rebuilt archive failed its check")
            for member in check.namelist():
                if member.endswith(".xml") or member.endswith(".rels"):
                    ET.fromstring(check.read(member))
            if excel:
                names = [sh.get("name", "") for sh in ET.fromstring(check.read("xl/workbook.xml")).iter(
                    "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}sheet")]
                if len(set(n.lower() for n in names)) != len(names) or any(
                        SHEET_BAD.search(n) or not 0 < len(n) <= 31 for n in names):
                    raise CannotRedact("redaction would make an invalid or duplicate sheet name")
        except (zipfile.BadZipFile, ET.ParseError, KeyError) as exc:
            raise CannotRedact("rebuilt archive failed its check") from exc
        return result, total



# ---------------------------------------------------------------------------------------------------------------
# Markdown versions of non-Markdown core files (added next to the source as <name>.md; the source is kept)
# ---------------------------------------------------------------------------------------------------------------

ROWS_PER_PART = 500
CELL_MAX = 300
NS = {
    "s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
}
FENCE_LANG = {".py": "python", ".sh": "bash", ".json": "json", ".yaml": "yaml", ".yml": "yaml", ".txt": "text",
              ".log": "text", ".csv": "csv", ".xml": "xml", ".ps1": "powershell"}
TYPE_NAME = {".xlsx": "Excel workbook", ".xlsm": "Excel workbook", ".csv": "CSV table", ".json": "JSON",
             ".yaml": "YAML", ".yml": "YAML", ".py": "Python script", ".sh": "Shell script", ".txt": "Text",
             ".log": "Log", ".docx": "Word document", ".pptx": "PowerPoint deck", ".zip": "ZIP archive"}


class CannotConvert(Exception):
    pass


def cell(v) -> str:
    v = "" if v is None else str(v)
    v = v.replace("\r", " ").replace("\n", " ").replace("|", "\\|").strip()
    return v if len(v) <= CELL_MAX else v[: CELL_MAX - 1] + "…"


def md_table(rows: list[list], title: str) -> str:
    rows = [r for r in rows if any(str(c or "").strip() for c in r)]
    if not rows:
        return f"### {title}\n\n(empty)\n"
    width = max(len(r) for r in rows)
    rows = [list(r) + [""] * (width - len(r)) for r in rows]
    header, body = rows[0], rows[1:]
    parts = [body[i:i + ROWS_PER_PART] for i in range(0, len(body), ROWS_PER_PART)] or [[]]
    out = []
    for k, part in enumerate(parts, 1):
        head = title if len(parts) == 1 else f"{title} (part {k} of {len(parts)}, rows {1 + (k - 1) * ROWS_PER_PART}-{(k - 1) * ROWS_PER_PART + len(part)})"
        lines = [f"### {head}", "", "| " + " | ".join(cell(c) or " " for c in header) + " |",
                 "|" + "---|" * width]
        lines += ["| " + " | ".join(cell(c) for c in r) + " |" for r in part]
        out.append("\n".join(lines) + "\n")
    if len(parts) > 1:
        out.insert(0, f"{len(body)} data rows, split into {len(parts)} parts of up to {ROWS_PER_PART} rows. No row is left out.\n")
    return "\n".join(out)


def col_index(ref: str) -> int:
    n = 0
    for ch in ref:
        if ch.isalpha():
            n = n * 26 + ord(ch.upper()) - 64
        else:
            break
    return n - 1


def xlsx_to_md(data: bytes) -> str:
    z = zipfile.ZipFile(io.BytesIO(data))
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("s:si", NS):
            shared.append("".join(t.text or "" for t in si.iter(f"{{{NS['s']}}}t")))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels")).findall("rel:Relationship", NS)}
    out = []
    for sh in wb.find("s:sheets", NS).findall("s:sheet", NS):
        target = rels[sh.get(f"{{{NS['r']}}}id")].lstrip("/")
        path = target if target.startswith("xl/") else "xl/" + target
        root = ET.fromstring(z.read(path))
        rows = []
        for row in root.iter(f"{{{NS['s']}}}row"):
            vals: dict[int, str] = {}
            for i, c in enumerate(row.findall("s:c", NS)):
                idx = col_index(c.get("r")) if c.get("r") else i
                t = c.get("t")
                v = c.find("s:v", NS)
                if t == "s" and v is not None:
                    val = shared[int(v.text)]
                elif t == "inlineStr":
                    val = "".join(x.text or "" for x in c.iter(f"{{{NS['s']}}}t"))
                else:
                    val = v.text if v is not None else ""
                vals[idx] = val
            if vals:
                rows.append([vals.get(i, "") for i in range(max(vals) + 1)])
        out.append(md_table(rows, f"Sheet: {sh.get('name')}"))
    return "\n".join(out)


def csv_to_md(text: str) -> str:
    sample = text[:4096]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
    except csv.Error:
        dialect = csv.excel
    rows = list(csv.reader(io.StringIO(text), dialect))
    return md_table(rows, "Table")


def docx_to_md(data: bytes) -> str:
    z = zipfile.ZipFile(io.BytesIO(data))
    body = ET.fromstring(z.read("word/document.xml")).find("w:body", NS)
    out = []
    for el in body:
        tag = el.tag.split("}")[1]
        if tag == "p":
            text = "".join(t.text or "" for t in el.iter(f"{{{NS['w']}}}t")).strip()
            if not text:
                continue
            style = el.find("w:pPr/w:pStyle", NS)
            sv = style.get(f"{{{NS['w']}}}val", "") if style is not None else ""
            level = int(sv[-1]) if sv.lower().startswith("heading") and sv[-1:].isdigit() else 0
            out.append(("#" * min(level + 1, 6) + " " + text) if level else text)
        elif tag == "tbl":
            rows = [["".join(t.text or "" for t in tc.iter(f"{{{NS['w']}}}t")) for tc in tr.findall("w:tc", NS)]
                    for tr in el.findall("w:tr", NS)]
            out.append(md_table(rows, "Table"))
    return "\n\n".join(out) + "\n"


def pptx_to_md(data: bytes) -> str:
    z = zipfile.ZipFile(io.BytesIO(data))
    slides = sorted((n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)),
                    key=lambda n: int(re.findall(r"\d+", n)[-1]))
    out = []
    for n in slides:
        paras = ["".join(t.text or "" for t in p.iter(f"{{{NS['a']}}}t")).strip()
                 for p in ET.fromstring(z.read(n)).iter(f"{{{NS['a']}}}p")]
        out.append(f"## Slide {re.findall(r'[0-9]+', n)[-1]}\n\n" + "\n".join(f"- {p}" for p in paras if p))
    return "\n\n".join(out) + "\n"


def fenced(text: str, lang: str) -> str:
    fence = "````" if "```" in text else "```"
    return f"{fence}{lang}\n{text.rstrip()}\n{fence}\n"


def structured_summary(text: str, ext: str) -> str:
    try:
        if ext == ".json":
            obj = json.loads(text)
        else:
            import yaml  # optional
            obj = yaml.safe_load(text)
    except Exception:
        return "Could not parse; the content is shown as written.\n"
    if isinstance(obj, dict):
        keys = list(obj)
        more = f" and {len(keys) - 30} more" if len(keys) > 30 else ""
        return f"Object with {len(keys)} top-level keys: " + ", ".join(f"`{k}`" for k in keys[:30]) + more + ".\n"
    if isinstance(obj, list):
        return f"List with {len(obj)} items.\n"
    return f"Single value of type {type(obj).__name__}.\n"


def convert(data: bytes, name: str, depth: int = 0) -> str:
    ext = pathlib.PurePosixPath(name).suffix.lower()
    try:
        if ext in (".xlsx", ".xlsm"):
            return xlsx_to_md(data)
        if ext == ".docx":
            return docx_to_md(data)
        if ext == ".pptx":
            return pptx_to_md(data)
        if ext == ".zip":
            if depth >= 2:
                raise CannotConvert("archive nested too deep")
            z = zipfile.ZipFile(io.BytesIO(data))
            lines = ["| Member | Size (bytes) |", "|---|---|"]
            lines += [f"| `{cell(i.filename)}` | {i.file_size} |" for i in z.infolist() if not i.is_dir()]
            parts = ["## Contents\n\n" + "\n".join(lines) + "\n"]
            for i in z.infolist():
                if i.is_dir() or i.filename.lower().endswith(".md"):
                    continue
                try:
                    parts.append(f"## {i.filename}\n\n" + convert(z.read(i), i.filename, depth + 1))
                except CannotConvert as why:
                    parts.append(f"## {i.filename}\n\nNot converted: {why}.\n")
            return "\n".join(parts)
    except (KeyError, ET.ParseError, zipfile.BadZipFile, ValueError, IndexError) as exc:
        raise CannotConvert(f"could not read {ext or 'file'} structure") from exc
    decoded = decode_text(data)
    if decoded is None:
        raise CannotConvert("binary file")
    text = decoded[0]
    if ext == ".csv":
        return csv_to_md(text)
    if ext in (".json", ".yaml", ".yml"):
        return structured_summary(text, ext) + "\n" + fenced(text, FENCE_LANG[ext])
    return fenced(text, FENCE_LANG.get(ext, "text"))


def markdown_version(data: bytes, rel: str, redacted: bool, kept: bool = True, package_sha: str = "") -> str:
    ext = pathlib.PurePosixPath(rel).suffix.lower()
    body = convert(data, rel)
    head = [f"# {pathlib.PurePosixPath(rel).name}", "",
            f"- Type: {TYPE_NAME.get(ext, (ext[1:].upper() + ' file') if ext else 'file without extension')}"]
    if kept:
        head = head[:2] + [f"- Source: `{rel}` (kept next to this file)"] + head[2:] + [
            f"- SHA-256 of the source in this build: `{hashlib.sha256(data).hexdigest()}`",
            "- Converted to Markdown by tools/clean_core.py so Copilot can read it; the source file is authoritative."]
    else:
        head = head[:2] + [f"- Source: `{rel}` in the KOA package (left out of this build: standard formats only)"] + \
            head[2:] + [f"- SHA-256 of the source in the package: `{package_sha}`",
                        "- Converted to Markdown by tools/clean_core.py; this file is the copy of the source to use. "
                        "Check a value in the package ZIP when it matters."]
    if redacted:
        head.append("- The source had private terms or e-mail addresses replaced with REDACTED marks in this build.")
    return "\n".join(head) + "\n\n" + body


def read_approvals(path: str | None) -> dict[str, str]:
    approved: dict[str, str] = {}
    if not path:
        return approved
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            name, _, reason = line.partition("\t")
            if not reason.strip():
                sys.exit(f"approvals file: every line needs a reason after a TAB: {name}")
            approved[name.strip()] = reason.strip()
    return approved


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("package")
    ap.add_argument("out")
    ap.add_argument("--terms", required=True, help="private file, one term per line")
    ap.add_argument("--approved-deletions",
                    help="private file: <core path><TAB><reason>, one per line, approved by the owner")
    ap.add_argument("--keep-all-formats", action="store_true",
                    help="keep every original core file next to its Markdown version")
    a = ap.parse_args()
    terms = [t.strip() for t in pathlib.Path(a.terms).read_text(encoding="utf-8").splitlines() if t.strip()]
    approved = read_approvals(a.approved_deletions)
    red = Redactor(terms)
    out = pathlib.Path(a.out)
    actions: list[dict] = []
    core_root: tuple[str, ...] | None = None
    redacted_paths: set[str] = set()
    converted: list[dict] = []
    removed: list[dict] = []
    with zipfile.ZipFile(a.package) as z:
        package_names = {"/".join(pathlib.PurePosixPath(n).parts[pathlib.PurePosixPath(n).parts.index("00_COS_Core"):])
                         for n in z.namelist() if "00_COS_Core" in pathlib.PurePosixPath(n).parts}
        for info in z.infolist():
            parts = pathlib.PurePosixPath(info.filename).parts
            if info.is_dir() or "00_COS_Core" not in parts or ".." in parts or info.filename.startswith("/"):
                continue
            if core_root is None:
                core_root = parts[: parts.index("00_COS_Core")]
            rel = "/".join(parts[parts.index("00_COS_Core"):])
            if rel in approved:
                actions.append({"path": rel, "action": "DELETED_WITH_APPROVAL", "reason": approved[rel]})
                continue
            data = z.read(info)
            try:
                if red.name_hit(rel):
                    raise CannotRedact("a term is in the file or folder name")
                new, n = red.redact(data, rel)
            except CannotRedact as why:
                actions.append({"path": rel, "action": "PENDING_APPROVAL", "reason": str(why)})
                continue
            target = out.joinpath(*parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(new)
            entry = {"path": rel, "action": "REDACTED", "replacements": n} if n else {"path": rel, "action": "COPIED"}
            if n:
                redacted_paths.add(rel)
            if not rel.lower().endswith(".md"):
                md_path = target.with_name(target.name + ".md")
                try:
                    keep = a.keep_all_formats or rel.lower().endswith(STANDARD)
                    text = markdown_version(new, rel, bool(n), keep, hashlib.sha256(data).hexdigest())
                    if red.text_hits(text):
                        raise CannotConvert("converted text still matched a term")
                    if (rel + ".md") in package_names:
                        raise CannotConvert("a file with the Markdown name already exists")
                    md_path.write_text(text, encoding="utf-8")
                    converted.append({"source": rel, "markdown": rel + ".md"})
                    entry["markdown"] = rel + ".md"
                    if n:
                        redacted_paths.add(rel + ".md")
                    if not keep:
                        target.unlink()
                        entry["action"] = "REMOVED_NON_STANDARD"
                        entry["reason"] = STANDARD_REASON
                        removed.append({"path": rel, "type": pathlib.PurePosixPath(rel).suffix.lstrip(".").lower()
                                        or "none", "sha256": hashlib.sha256(data).hexdigest(),
                                        "size": len(data), "markdown": rel + ".md"})
                except CannotConvert as why:
                    entry["markdown"] = f"NOT_CONVERTED: {why}"
            actions.append(entry)
    if core_root is None:
        sys.exit("no 00_COS_Core folder found in the package")
    base = out.joinpath(*core_root)
    contract = base.joinpath(*CONTRACT_DIR, CONTRACT.name)
    contract.parent.mkdir(parents=True, exist_ok=True)
    contract.write_bytes(CONTRACT.read_bytes())
    templates = []
    for tpl in sorted(TEMPLATES.glob("KOA_TEMPLATE_*.md")):
        target = base.joinpath(*TEMPLATES_DIR, tpl.name)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(tpl.read_bytes())
        templates.append(target.relative_to(out).as_posix())
    knowledge = []
    for src in [KNOWLEDGE / "KOA_KNOWLEDGE_STANDARD.md", *sorted((KNOWLEDGE / "templates").glob("KOA_KN_*.md"))]:
        target = base.joinpath(*KNOWLEDGE_DIR, src.relative_to(KNOWLEDGE))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(src.read_bytes())
        knowledge.append(target.relative_to(out).as_posix())
    for root, text in ROOTS_README.items():
        (base / root).mkdir(parents=True, exist_ok=True)
        (base / root / "README.md").write_text(text, encoding="utf-8")
    count = {k: sum(1 for x in actions if x["action"] == k)
             for k in ("COPIED", "REDACTED", "REMOVED_NON_STANDARD", "PENDING_APPROVAL", "DELETED_WITH_APPROVAL")}
    count["core_files_in_package"] = len(actions)
    count["markdown_added"] = len(converted)
    count["not_converted"] = sum(1 for x in actions if str(x.get("markdown", "")).startswith("NOT_CONVERTED"))
    count["non_standard_kept"] = sum(1 for x in actions if x["action"] in ("COPIED", "REDACTED")
                                     and not x["path"].lower().endswith(STANDARD))
    files = sorted(f for f in base.rglob("*") if f.is_file() and f.name != "KOA_CLEAN_MANIFEST.json")
    manifest = {
        "kind": "KOA clean build",
        "roots": ["00_COS_Core", *ROOTS_README],
        "counts": count,
        "markdown_versions": converted,
        "removed_non_standard": {"reason": STANDARD_REASON, "files": removed} if removed else None,
        "files": [{"path": f.relative_to(base).as_posix(), "size": f.stat().st_size,
                   "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
                   **({"redacted": True} if f.relative_to(base).as_posix() in redacted_paths else {})}
                  for f in files],
    }
    (base / "KOA_CLEAN_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (out / "clean_core_actions.json").write_text(json.dumps(actions, indent=2, ensure_ascii=False) + "\n",
                                                 encoding="utf-8")
    report = {**count, "terms_used": len(terms), "files_in_build": len(files),
              "response_contract": contract.relative_to(out).as_posix(),
              "output_templates": templates,
              "knowledge_standard": knowledge,
              "manifest": (base / "KOA_CLEAN_MANIFEST.json").relative_to(out).as_posix()}
    (out / "clean_core_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report))
    if count["PENDING_APPROVAL"]:
        print(f"{count['PENDING_APPROVAL']} core file(s) could not be redacted safely and were NOT written. "
              f"They need your decision: see PENDING_APPROVAL in {out / 'clean_core_actions.json'}. "
              "Fix the source, or approve deletion with --approved-deletions (path<TAB>reason).", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
