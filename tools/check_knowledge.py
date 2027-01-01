#!/usr/bin/env python3
"""Check a KOA project knowledge pack against koa/knowledge/KOA_KNOWLEDGE_STANDARD.md.

  python tools/check_knowledge.py PACK_DIR [--terms my-terms.txt] [--write] [--write-machine]

PACK_DIR is the pack folder, for example 01_Active_Projects/<Project>/10_KOA_Standard_Knowledge.
--write rebuilds the tables in 00_INDEX.md, 03_Traceability/TRACE_MATRIX.md, 03_Traceability/DOCUMENT_TRACE.md and
05_Artifacts/DOCUMENT_REGISTER.md. It keeps the recorded content hash of approved, superseded and withdrawn document
versions and the rows of missing version files, so an edit in place or a deleted version stays visible.
--write-machine writes _machine/<id>.json companions from the items' front matter.
--terms checks that no private term (one per line, case ignored) appears in the pack (KC-12).
Exit code 0 when every check passes, 1 otherwise. Needs PyYAML.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import pathlib
import re
import sys

import yaml

STATUSES = ("CANDIDATE", "VERIFIED", "APPROVED", "SUPERSEDED", "STALE")
SECTIONS = ("00_Project_Profile", "01_Source_Evidence", "02_Knowledge", "03_Traceability", "04_Decisions_Risks_Gaps",
            "05_Artifacts", "06_Lessons_Reuse", "07_Assurance")
REQUIRED = ("id", "type", "title", "project", "status", "version", "owner", "updated")
LINK_FIELDS = ("trace_up", "sources", "verified_by", "evidence", "supersedes", "superseded_by")

# type: (prefix, folder, headings, allowed trace_up types, needs trace_up, fixed file name)
TYPES = {
    "profile": ("PRJ", "00_Project_Profile",
                ["Summary", "Scope", "Lifecycle phases", "Stakeholders", "Constraints", "Open items"], (), False,
                "PROJECT_PROFILE.md"),
    "requirement": ("REQ", "02_Knowledge", ["Statement", "Rationale", "Acceptance criteria", "Open items"],
                    ("decision",), False, None),
    "decision": ("DEC", "04_Decisions_Risks_Gaps", ["Context", "Options", "Decision", "Consequences", "Open items"],
                 ("requirement", "decision"), False, None),
    "rule": ("RUL", "02_Knowledge", ["Purpose", "Scope", "Rule", "Exceptions", "Open items"],
             ("requirement", "decision"), True, None),
    "flow": ("FLW", "02_Knowledge", ["Purpose", "Trigger", "Steps", "Outcomes", "Open items"],
             ("rule", "requirement"), True, None),
    "api": ("API", "02_Knowledge", ["Purpose", "Endpoint", "Request", "Response", "Errors", "Open items"],
            ("flow", "rule"), True, None),
    "data": ("DAT", "02_Knowledge", ["Purpose", "Fields", "Constraints", "Lifecycle", "Open items"],
             ("api", "flow", "rule"), True, None),
    "component": ("CMP", "02_Knowledge", ["Purpose", "Location", "Interfaces", "Open items"],
                  ("api", "data", "flow"), True, None),
    "test": ("TST", "07_Assurance",
             ["Objective", "Preconditions", "Steps", "Expected result", "Result", "Open items"],
             ("requirement", "rule", "flow", "api", "data", "component"), True, None),
    "evidence": ("EVD", "01_Source_Evidence", ["What it shows", "How it was produced", "Result", "Limits"],
                 ("test",), True, None),
    "glossary": ("GLO", "02_Knowledge", ["Terms"], (), False, "GLOSSARY.md"),
}
# register file: (folder, row id prefixes, columns)
REGISTERS = {
    "SOURCE_REGISTER.md": ("01_Source_Evidence", ("SRC",),
                           ["Id", "Title", "Location", "SHA-256 or identifier", "Access", "Date"]),
    "RAID_REGISTER.md": ("04_Decisions_Risks_Gaps", ("RSK", "ASM", "ISS", "DEP"),
                         ["Id", "Kind", "Description", "Level", "Owner", "Status"]),
    "GAP_REGISTER.md": ("04_Decisions_Risks_Gaps", ("GAP",), ["Id", "Gap", "Impact", "Owner", "Status"]),
    "ARTIFACT_REGISTER.md": ("05_Artifacts", ("ART",), ["Id", "Artifact", "Location", "SHA-256", "Status", "Trace"]),
    "LESSONS.md": ("06_Lessons_Reuse", ("LSN",), ["Id", "Lesson", "Applies to", "Promotion status"]),
    "GATE_RESULTS.md": ("07_Assurance", (), ["Gate", "Subject", "Status", "Evidence", "Date"]),
    "REVIEW_REPORT.md": ("07_Assurance", (), []),
    "TRACE_MATRIX.md": ("03_Traceability", (), ["From", "Relation", "To"]),
    "DOCUMENT_REGISTER.md": ("05_Artifacts", (), ["Document", "Version", "Status", "Title", "File", "Content SHA-256",
                                                  "Based on"]),
    "DOCUMENT_TRACE.md": ("03_Traceability", (), ["Item", "Item version", "Document", "Document version",
                                                  "Trace status"]),
}
INDEX = "00_INDEX.md"
INDEX_COLUMNS = ["Id", "Type", "Status", "Title", "File"]
ID = re.compile(r"^([A-Z]{3})-(\d{3,})$")
WIKI = re.compile(r"\[\[([A-Z]{3}-\d{3,})\]\]")
SHA = re.compile(r"^[0-9a-f]{64}$")
PREFIX_TYPE = {v[0]: k for k, v in TYPES.items()}
DOC_STATUSES = ("DRAFT", "IN_REVIEW", "APPROVED", "SUPERSEDED", "WITHDRAWN")
DOC_KINDS = ("report-brief", "decision-record", "design-note", "work-document", "other")
DOC_REQUIRED = ("id", "type", "doc_kind", "title", "project", "version", "status", "owner", "updated", "change_reason",
                "based_on")
DOC_FOLDER = ("05_Artifacts", "documents")
DOC_FILE = re.compile(r"^(DOC-\d{3,})_v(\d+\.\d+\.\d+)(_[\w.-]+)?\.md$")
REF = re.compile(r"^([A-Z]{3}-\d{3,})@(\d+\.\d+\.\d+)$")
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
REVISION_COLUMNS = ["Version", "Date", "Author", "Change", "Approved by"]
FROZEN = ("APPROVED", "SUPERSEDED", "WITHDRAWN")
LIVE = ("DRAFT", "IN_REVIEW", "APPROVED")


def semver(v: str) -> tuple[int, ...]:
    return tuple(int(x) for x in str(v).split("."))


def content_sha(fm: dict, body: str) -> str:
    """Hash of a document version without the fields that may change after approval (status, superseded_by, updated)."""
    keep = {k: plain(v) for k, v in fm.items() if k not in ("status", "superseded_by", "updated")}
    return hashlib.sha256((json.dumps(keep, sort_keys=True, ensure_ascii=False) + "\n" + body).encode()).hexdigest()


def article(word: str) -> str:
    return "an" if word[:1] in "aeiou" else "a"


def front_matter(text: str) -> tuple[dict | None, str]:
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end < 0:
        return None, text
    try:
        fm = yaml.safe_load(text[4:end]) or {}
    except yaml.YAMLError:
        return None, text
    return (fm if isinstance(fm, dict) else None), text[end + 5:]


def plain(value):
    """Front matter as JSON-safe values (dates become YYYY-MM-DD)."""
    if isinstance(value, (datetime.date, datetime.datetime)):
        return value.isoformat()[:10]
    if isinstance(value, dict):
        return {k: plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [plain(v) for v in value]
    return value


def ids_of(value) -> list[str]:
    if value is None:
        return []
    return [str(v) for v in (value if isinstance(value, list) else [value])]


def table(body: str) -> list[list[str]]:
    rows = []
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|") and not re.match(r"^\|[\s:|-]+\|$", s):
            rows.append([c.strip() for c in s.strip("|").split("|")])
    return rows


def headings(body: str) -> list[str]:
    return [h.strip() for h in re.findall(r"^## (.+)$", body, re.M)]


def replace_table(text: str, columns: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(columns) + " |", "|" + "|".join("---" for _ in columns) + "|"]
    lines += ["| " + " | ".join(r) + " |" for r in rows]
    out, done, skipping = [], False, False
    for line in text.splitlines():
        if line.strip().startswith("|"):
            if not done:
                out.extend(lines)
                done = True
            skipping = True
            continue
        skipping = False
        out.append(line)
    if not done:
        out += [""] + lines
    return "\n".join(out).rstrip("\n") + "\n"


class Pack:
    def __init__(self, root: pathlib.Path):
        self.root = root
        self.errors: dict[str, list[str]] = {f"KC-{i:02d}": [] for i in range(1, 16)}
        self.docs: dict[tuple[str, str], dict] = {}  # (DOC id, version) -> {fm, body, path}
        self.items: dict[str, dict] = {}          # id -> {fm, body, path}
        self.rows: dict[str, str] = {}             # register row id -> register file
        self.sources: dict[str, list[str]] = {}    # SRC id -> row
        self.registers: dict[str, tuple[dict, str, pathlib.Path]] = {}

    def err(self, code: str, msg: str) -> None:
        self.errors[code].append(msg)

    def rel(self, p: pathlib.Path) -> str:
        return p.relative_to(self.root).as_posix()

    def load(self) -> None:
        for s in SECTIONS:
            if not (self.root / s).is_dir():
                self.err("KC-01", f"missing section folder {s}")
        if not (self.root / INDEX).exists():
            self.err("KC-01", f"missing {INDEX}")
        for name, (folder, _, _) in REGISTERS.items():
            if not (self.root / folder / name).exists():
                self.err("KC-01", f"missing register {folder}/{name}")
        for p in sorted(self.root.rglob("*.md")):
            if "_machine" in p.relative_to(self.root).parts:
                continue
            fm, body = front_matter(p.read_text(encoding="utf-8"))
            if fm is None:
                self.err("KC-02", f"{self.rel(p)}: no readable front matter")
                continue
            if fm.get("type") == "document":
                self.load_doc(p, fm, body)
                continue
            missing = [f for f in REQUIRED if f not in fm or fm[f] in (None, "")]
            if missing:
                self.err("KC-02", f"{self.rel(p)}: missing {', '.join(missing)}")
            if fm.get("status") not in STATUSES:
                self.err("KC-02", f"{self.rel(p)}: status {fm.get('status')!r} is not one of {', '.join(STATUSES)}")
            if not re.match(r"^\d+\.\d+\.\d+$", str(fm.get("version", ""))):
                self.err("KC-02", f"{self.rel(p)}: version must be MAJOR.MINOR.PATCH")
            if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(plain(fm.get("updated", "")))):
                self.err("KC-02", f"{self.rel(p)}: updated must be YYYY-MM-DD")
            kind = fm.get("type")
            if p.name == INDEX or kind == "register":
                if p.name != INDEX and p.name not in REGISTERS:
                    self.err("KC-03", f"{self.rel(p)}: unknown register name")
                self.registers[p.name] = (fm, body, p)
                continue
            if kind not in TYPES:
                self.err("KC-02", f"{self.rel(p)}: type {kind!r} is not a known type")
                continue
            prefix, folder, _, _, _, fixed = TYPES[kind]
            iid = str(fm.get("id", ""))
            m = ID.match(iid)
            if not m or m.group(1) != prefix:
                self.err("KC-03", f"{self.rel(p)}: id {iid!r} does not match type {kind} ({prefix}-nnn)")
            if iid in self.items:
                self.err("KC-03", f"{self.rel(p)}: id {iid} is also used by {self.rel(self.items[iid]['path'])}")
            if p.parent != self.root / folder:
                self.err("KC-03", f"{self.rel(p)}: a {kind} belongs in {folder}")
            if fixed and p.name != fixed:
                self.err("KC-03", f"{self.rel(p)}: a {kind} file is named {fixed}")
            if not fixed and not (p.stem == iid or p.stem.startswith(iid + "_")):
                self.err("KC-03", f"{self.rel(p)}: file name must start with its id {iid}")
            self.items[iid] = {"fm": fm, "body": body, "path": p}
        for name, (fm, body, p) in self.registers.items():
            if name not in REGISTERS:
                continue
            folder, prefixes, columns = REGISTERS[name]
            if p.parent != self.root / folder:
                self.err("KC-03", f"{self.rel(p)}: belongs in {folder}")
            rows = table(body)
            if columns and (not rows or rows[0] != columns):
                self.err("KC-02", f"{self.rel(p)}: table columns must be {' | '.join(columns)}")
                continue
            if name == "REVIEW_REPORT.md":
                want = ["Subject", "Reviewer", "Findings", "Conclusion"]
                if headings(body) != want:
                    self.err("KC-04", f"{self.rel(p)}: headings must be {', '.join(want)}")
            for row in rows[1:]:
                if not prefixes:
                    continue
                rid = row[0]
                m = ID.match(rid)
                if not m or m.group(1) not in prefixes:
                    self.err("KC-03", f"{self.rel(p)}: row id {rid!r} must be {'/'.join(prefixes)}-nnn")
                    continue
                if rid in self.rows or rid in self.items:
                    self.err("KC-03", f"{self.rel(p)}: id {rid} is used twice")
                self.rows[rid] = name
                if name == "SOURCE_REGISTER.md":
                    self.sources[rid] = row

    def load_doc(self, p: pathlib.Path, fm: dict, body: str) -> None:
        r = self.rel(p)
        missing = [f for f in DOC_REQUIRED if fm.get(f) in (None, "", [])]
        if missing:
            self.err("KC-13", f"{r}: missing {', '.join(missing)}")
        if fm.get("status") not in DOC_STATUSES:
            self.err("KC-13", f"{r}: status {fm.get('status')!r} is not one of {', '.join(DOC_STATUSES)}")
        if fm.get("doc_kind") not in DOC_KINDS:
            self.err("KC-13", f"{r}: doc_kind {fm.get('doc_kind')!r} is not one of {', '.join(DOC_KINDS)}")
        did, ver = str(fm.get("id", "")), str(fm.get("version", ""))
        if not re.match(r"^\d+\.\d+\.\d+$", ver):
            self.err("KC-13", f"{r}: version must be MAJOR.MINOR.PATCH")
            return
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(plain(fm.get("updated", "")))):
            self.err("KC-13", f"{r}: updated must be YYYY-MM-DD")
        if p.parent != self.root.joinpath(*DOC_FOLDER):
            self.err("KC-13", f"{r}: documents belong in {'/'.join(DOC_FOLDER)}")
        m = DOC_FILE.match(p.name)
        if not m or m.group(1) != did or m.group(2) != ver:
            self.err("KC-13", f"{r}: the file name must be {did}_v{ver}[_short-name].md")
        if fm.get("status") == "APPROVED" and not (fm.get("approver") and fm.get("approved_on")):
            self.err("KC-13", f"{r}: an APPROVED version names approver and approved_on")
        heads = headings(body)
        if not heads or heads[-1] != "Revision history":
            self.err("KC-13", f"{r}: the last heading must be Revision history")
        else:
            hist = table(body[body.rindex("## Revision history"):])
            if not hist or hist[0] != REVISION_COLUMNS:
                self.err("KC-13", f"{r}: the revision history table needs the columns {' | '.join(REVISION_COLUMNS)}")
        if (did, ver) in self.docs:
            self.err("KC-14", f"{r}: {did} version {ver} exists twice")
        self.docs[(did, ver)] = {"fm": fm, "body": body, "path": p}

    def versions(self, did: str) -> list[str]:
        return sorted((v for d, v in self.docs if d == did), key=semver)

    def register_rows(self) -> list[list[str]]:
        old = {}
        reg = self.registers.get("DOCUMENT_REGISTER.md")
        if reg:
            for row in table(reg[1])[1:]:
                if len(row) >= 7:
                    old[(row[0], row[1])] = row
        rows = {}
        for (did, ver), d in self.docs.items():
            fm = d["fm"]
            sha = content_sha(fm, d["body"])
            prev = old.get((did, ver))
            if prev and prev[2] in FROZEN:
                sha = prev[5]
            rows[(did, ver)] = [did, ver, str(fm.get("status")), str(fm.get("title")), self.rel(d["path"]), sha,
                                ", ".join(ids_of(fm.get("based_on")))]
        for key, row in old.items():
            if key not in rows and row[2] in FROZEN:
                rows[key] = row
        return [rows[k] for k in sorted(rows, key=lambda k: (k[0], semver(k[1]) if SEMVER.match(k[1]) else (0,)))]

    def doc_trace_rows(self) -> list[list[str]]:
        rows = []
        for (did, ver), d in self.docs.items():
            status = d["fm"].get("status")
            for ref in ids_of(d["fm"].get("based_on")):
                m = REF.match(ref)
                if not m:
                    continue
                iid, iver = m.groups()
                cur = str(self.items.get(iid, {}).get("fm", {}).get("version", ""))
                state = "HISTORICAL" if status not in LIVE else ("CURRENT" if cur == iver else "STALE")
                rows.append([iid, iver, did, ver, state])
        return sorted(rows, key=lambda r: (r[0], r[2], semver(r[3])))

    def check_docs(self) -> None:
        known = set(self.items) | set(self.rows) | {d for d, _ in self.docs}
        for (did, ver), d in sorted(self.docs.items()):
            fm, r, status = d["fm"], self.rel(d["path"]), d["fm"].get("status")
            for ref in ids_of(fm.get("based_on")):
                m = REF.match(ref)
                if not m:
                    self.err("KC-15", f"{r}: based_on {ref} must be <item id>@<item version>")
                elif m.group(1) not in self.items:
                    self.err("KC-15", f"{r}: based_on {ref} names an item that does not exist")
                elif status in LIVE and str(self.items[m.group(1)]["fm"].get("version")) != m.group(2):
                    self.err("KC-15", f"{r}: STALE: built on {ref}, but {m.group(1)} is now version "
                                      f"{self.items[m.group(1)]['fm'].get('version')}; make a new document version")
            for ref in ids_of(fm.get("source_docs")):
                m = REF.match(ref)
                ok = (ref in self.sources) or (m and m.group(1).startswith("DOC-") and m.groups() in self.docs)
                if not ok:
                    self.err("KC-15", f"{r}: source_docs {ref} must be a SRC id or an existing DOC-nnn@version")
            for ref in WIKI.findall(d["body"]):
                if ref not in known:
                    self.err("KC-15", f"{r}: link [[{ref}]] does not exist")
            for field in ("supersedes", "superseded_by"):
                for ref in ids_of(fm.get(field)):
                    m = REF.match(ref)
                    if not m or m.group(1) != did or m.groups() not in self.docs:
                        self.err("KC-14", f"{r}: {field} {ref} must be another existing version of {did}")
                    elif field == "superseded_by" and semver(m.group(2)) <= semver(ver):
                        self.err("KC-14", f"{r}: superseded_by {ref} must be a later version")
            if status == "SUPERSEDED" and not ids_of(fm.get("superseded_by")):
                self.err("KC-14", f"{r}: a SUPERSEDED version names superseded_by")
            hist = table(d["body"][d["body"].rindex("## Revision history"):])[1:] if "## Revision history" in d["body"] else []
            have = {row[0].lstrip("v") for row in hist if row}
            need = {v for v in self.versions(did) if semver(v) <= semver(ver)}
            if need - have:
                self.err("KC-13", f"{r}: revision history misses version(s) {', '.join(sorted(need - have, key=semver))}")
        for did in sorted({d for d, _ in self.docs}):
            vs = self.versions(did)
            approved = [v for v in vs if self.docs[(did, v)]["fm"].get("status") == "APPROVED"]
            if len(approved) > 1:
                self.err("KC-14", f"{did}: only one version may be APPROVED ({', '.join(approved)}); supersede the older")
            if self.docs[(did, vs[-1])]["fm"].get("status") == "SUPERSEDED":
                self.err("KC-14", f"{did}: the latest version {vs[-1]} cannot be SUPERSEDED")
        reg = self.registers.get("DOCUMENT_REGISTER.md")
        if reg:
            for row in table(reg[1])[1:]:
                if len(row) < 7 or row[2] not in FROZEN:
                    continue
                d = self.docs.get((row[0], row[1]))
                if d is None:
                    self.err("KC-14", f"{row[0]} version {row[1]} ({row[2]}) is in the register but its file is gone; "
                                      "old versions are kept, never deleted")
                elif content_sha(d["fm"], d["body"]) != row[5]:
                    self.err("KC-14", f"{self.rel(d['path'])}: an {row[2]} version was changed in place; restore it and "
                                      "make a new version")
            if table(reg[1])[1:] != self.register_rows():
                self.err("KC-15", "05_Artifacts/DOCUMENT_REGISTER.md does not match the documents; run with --write")
        tr = self.registers.get("DOCUMENT_TRACE.md")
        if tr and table(tr[1])[1:] != self.doc_trace_rows():
            self.err("KC-15", "03_Traceability/DOCUMENT_TRACE.md does not match the documents; run with --write")

    def check(self) -> None:
        self.check_docs()
        known = set(self.items) | set(self.rows) | {d for d, _ in self.docs}
        for iid, it in self.items.items():
            fm, body, p = it["fm"], it["body"], self.rel(it["path"])
            kind = fm.get("type")
            _, _, heads, allowed, needs_up, _ = TYPES[kind]
            if headings(body) != heads:
                self.err("KC-04", f"{p}: headings must be {', '.join(heads)} (found {', '.join(headings(body)) or 'none'})")
            for field in LINK_FIELDS:
                for ref in ids_of(fm.get(field)):
                    if ref not in known:
                        self.err("KC-05", f"{p}: {field} {ref} does not exist")
            for ref in WIKI.findall(body):
                if ref not in known:
                    self.err("KC-05", f"{p}: link [[{ref}]] does not exist")
            ups = ids_of(fm.get("trace_up"))
            if needs_up and not ups:
                self.err("KC-06", f"{p}: {article(kind)} {kind} needs trace_up")
            for ref in ups:
                target = self.items.get(ref, {}).get("fm", {}).get("type")
                if ref in self.items and target not in allowed:
                    self.err("KC-06", f"{p}: trace_up {ref} is a {target}; {article(kind)} {kind} may point to "
                                      f"{', '.join(allowed) or 'nothing'}")
            for field, want in (("sources", "SRC"), ("verified_by", "TST"), ("evidence", "EVD")):
                for ref in ids_of(fm.get(field)):
                    if not ref.startswith(want + "-"):
                        self.err("KC-05", f"{p}: {field} must name {want} ids, not {ref}")
            status = fm.get("status")
            if status in ("VERIFIED", "APPROVED"):
                srcs = ids_of(fm.get("sources"))
                if not srcs and kind not in ("glossary",):
                    self.err("KC-07", f"{p}: a {status} item names its sources")
                for ref in srcs:
                    row = self.sources.get(ref)
                    if row and (len(row) < 4 or not row[2] or not (SHA.match(row[3]) or row[3].startswith("id:"))):
                        self.err("KC-07", f"{p}: source {ref} needs a location and a SHA-256 or 'id:<identifier>'")
                if kind == "test" and not ids_of(fm.get("evidence")):
                    self.err("KC-09", f"{p}: a {status} test names its evidence")
            if status == "APPROVED" and not (fm.get("approved_by") and fm.get("approved_on")):
                self.err("KC-08", f"{p}: an APPROVED item names approved_by and approved_on")
            if status == "SUPERSEDED" and not ids_of(fm.get("superseded_by")):
                self.err("KC-08", f"{p}: a SUPERSEDED item names superseded_by")
        for sid, row in self.sources.items():
            if len(row) < 4 or not row[2] or not (SHA.match(row[3]) or row[3].startswith("id:")):
                self.err("KC-07", f"SOURCE_REGISTER.md: {sid} needs a location and a SHA-256 or 'id:<identifier>'")
        idx = self.registers.get(INDEX)
        if idx and table(idx[1])[1:] != self.index_rows():
            self.err("KC-10", f"{INDEX} does not match the items; run with --write")
        tm = self.registers.get("TRACE_MATRIX.md")
        if tm and table(tm[1])[1:] != self.trace_rows():
            self.err("KC-10", "03_Traceability/TRACE_MATRIX.md does not match the links; run with --write")
        machine = self.root / "_machine"
        if machine.is_dir():
            for j in sorted(machine.glob("*.json")):
                it = self.items.get(j.stem)
                try:
                    data = json.loads(j.read_text(encoding="utf-8"))
                except ValueError:
                    data = None
                if not it or data != plain(it["fm"]):
                    self.err("KC-11", f"_machine/{j.name} does not match an item's front matter; run --write-machine")

    def index_rows(self) -> list[list[str]]:
        return [[i, str(it["fm"].get("type")), str(it["fm"].get("status")), str(it["fm"].get("title")),
                 self.rel(it["path"])] for i, it in sorted(self.items.items())]

    def trace_rows(self) -> list[list[str]]:
        rows = []
        for i, it in sorted(self.items.items()):
            for field in LINK_FIELDS:
                rows += [[i, field, ref] for ref in ids_of(it["fm"].get(field))]
        return rows

    def write(self) -> None:
        for name, rows, cols in ((INDEX, self.index_rows(), INDEX_COLUMNS),
                                 ("TRACE_MATRIX.md", self.trace_rows(), REGISTERS["TRACE_MATRIX.md"][2]),
                                 ("DOCUMENT_REGISTER.md", self.register_rows(), REGISTERS["DOCUMENT_REGISTER.md"][2]),
                                 ("DOCUMENT_TRACE.md", self.doc_trace_rows(), REGISTERS["DOCUMENT_TRACE.md"][2])):
            reg = self.registers.get(name)
            if reg:
                p = reg[2]
                p.write_text(replace_table(p.read_text(encoding="utf-8"), cols, rows), encoding="utf-8")

    def write_machine(self) -> None:
        out = self.root / "_machine"
        out.mkdir(exist_ok=True)
        for i, it in self.items.items():
            (out / f"{i}.json").write_text(json.dumps(plain(it["fm"]), indent=2, ensure_ascii=False) + "\n",
                                           encoding="utf-8")

    def terms(self, path: str) -> None:
        terms = [t.strip().lower() for t in pathlib.Path(path).read_text(encoding="utf-8").splitlines() if t.strip()]
        for p in sorted(self.root.rglob("*")):
            if p.is_file():
                text = (self.rel(p) + "\n" + p.read_text(encoding="utf-8", errors="ignore")).lower()
                for n, t in enumerate(terms, 1):
                    if t in text:
                        self.err("KC-12", f"{self.rel(p)}: private term {n} found")


NAMES = {
    "KC-01": "sections, index and registers exist",
    "KC-02": "front matter has the required fields and known values",
    "KC-03": "ids, file names and folders",
    "KC-04": "headings by type",
    "KC-05": "every link resolves",
    "KC-06": "trace_up follows the chain",
    "KC-07": "verified items name sources with location and hash",
    "KC-08": "approval and supersession fields",
    "KC-09": "verified tests name evidence",
    "KC-10": "index and trace matrix are current",
    "KC-11": "machine companions match",
    "KC-12": "no private terms",
    "KC-13": "documents have id, version, status, kind, trace and revision history",
    "KC-14": "document versions: one approved, superseded links, no edit in place, no deleted version",
    "KC-15": "document trace links resolve, nothing stale, register and document trace current",
}


def run(root: pathlib.Path, terms: str | None = None, write: bool = False, write_machine: bool = False) -> Pack:
    pack = Pack(root)
    pack.load()
    if write:
        pack.write()
        pack = Pack(root)
        pack.load()
    if write_machine:
        pack.write_machine()
    pack.check()
    if terms:
        pack.terms(terms)
    return pack


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pack")
    ap.add_argument("--terms")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--write-machine", action="store_true")
    a = ap.parse_args()
    root = pathlib.Path(a.pack)
    if not root.is_dir():
        sys.exit(f"not a folder: {root}")
    pack = run(root, a.terms, a.write, a.write_machine)
    failed = 0
    for code, msgs in pack.errors.items():
        if code == "KC-12" and not a.terms:
            print(f"SKIP     {code} {NAMES[code]} (no --terms)")
            continue
        print(f"{'FAIL' if msgs else 'PASS':8} {code} {NAMES[code]}")
        for m in msgs:
            print(f"           {m}")
        failed += bool(msgs)
    print(f"\n{len(pack.items)} items, {len(pack.docs)} document versions, {len(pack.rows)} register rows; "
          f"{failed} check(s) failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
