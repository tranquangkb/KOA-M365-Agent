#!/usr/bin/env python3
"""Offline checks for the KOA Assistant app package.

  python tools/check_package.py                      # structure, limits, KOA ids, privacy
  python tools/check_package.py --schemas DIR        # also validate against Microsoft's JSON schemas
                                                     # (DIR = json-schemas folder of @microsoft/m365agentstoolkit-cli)

Limits come from Microsoft's declarative agent manifest v1.9 and agent skills documentation (checked Dec 2026).
Exit code 1 when any check fails. A PASS here says the package is well formed; it does not say the agent behaves
well in Copilot - that needs a test in a real tenant (see docs/setup.md).
"""
from __future__ import annotations

import argparse
import io
import json
import pathlib
import re
import subprocess
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "appPackage"
SPEC = ROOT / "koa" / "spec" / "koa.yaml"

TEMPLATE_NAMES = ("KOA_TEMPLATE_DECISION_RECORD.md", "KOA_TEMPLATE_DESIGN_NOTE.md", "KOA_TEMPLATE_REPORT_BRIEF.md",
                  "KOA_TEMPLATE_WORK_DOCUMENT.md")
KN_TEMPLATES = tuple(f"KOA_KN_{n}.md" for n in (
    "PROFILE", "REQUIREMENT", "DECISION", "RULE", "FLOW", "API", "DATA", "COMPONENT", "TEST", "EVIDENCE", "GLOSSARY",
    "00_INDEX", "SOURCE_REGISTER", "RAID_REGISTER", "GAP_REGISTER", "ARTIFACT_REGISTER", "LESSONS", "GATE_RESULTS",
    "REVIEW_REPORT", "TRACE_MATRIX", "DOCUMENT", "DOCUMENT_REGISTER", "DOCUMENT_TRACE", "WORKFLOW", "WORKFLOW_LOG"))
LIMITS = {
    "instructions": 8000, "name": 100, "description": 1000, "starters": 12, "disclaimer": 500,
    "skills": 8, "skill_chars": 20000, "skill_files": 350, "skill_depth": 3, "package_bytes": 10 * 1024 * 1024,
}
PLACEHOLDER_HOSTS = ("your-tenant.sharepoint.com", "contoso.sharepoint.com")
SECRET_RE = re.compile(r"(api[_-]?key|client[_-]?secret|password|BEGIN (RSA|OPENSSH|EC) PRIVATE KEY)\s*[:=]", re.I)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
EMAIL_OK = {"noreply@anthropic.com"}
TEXT_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml", ".csv", ".py", ".sample", ""}

results: list[tuple[str, str]] = []


def check(ok: bool, what: str) -> None:
    results.append(("PASS" if ok else "FAIL", what))


def frontmatter(text: str) -> tuple[dict, str]:
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        return {}, text
    return yaml.safe_load(m.group(1)) or {}, m.group(2)


def ids_in(text: str) -> set[str]:
    return set(re.findall(r"\b(?:K\d\d-G\d\d|[KSPG]\d\d)\b", text))


def substitute(text: str) -> str:
    # ${{VAR}} placeholders are filled by Agents Toolkit at packaging time; use harmless stand-ins here.
    stand_in = {"KOA_KNOWLEDGE_URL": "https://contoso.sharepoint.com/sites/KOA", "KOA_REPO_URL": "https://github.com/OWNER/REPO",
                "TEAMS_APP_ID": "00000000-0000-4000-8000-000000000000", "APP_NAME_SUFFIX": ""}
    return re.sub(r"\$\{\{(\w+)\}\}", lambda m: stand_in.get(m.group(1), "x"), text)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--schemas", help="json-schemas folder of @microsoft/m365agentstoolkit-cli")
    a = ap.parse_args()

    spec = yaml.safe_load(SPEC.read_text(encoding="utf-8"))
    known = {m["id"] for m in spec["modules"]} | {p["id"] for p in spec["phases"]} | {s["id"] for s in spec["stages"]} \
        | {g["id"] for g in spec["execution_gates"]} | {s["gate"] for s in spec["stages"]} \
        | {g["id"].split("-")[-1] for g in spec["registry_gates"]} | {p["id"].split("-")[-1] for p in spec["constitutional_principles"]} \
        | {p["id"].split("-")[-1] for p in spec["phases"]}
    stage_gates = {s["gate"] for s in spec["stages"]}

    da_text = (APP / "declarativeAgent.json").read_text(encoding="utf-8")
    da = json.loads(da_text)
    manifest = json.loads((APP / "manifest.json").read_text(encoding="utf-8"))
    instr = (APP / "instruction.txt").read_text(encoding="utf-8")

    # Declarative agent limits
    check(da.get("version") == "v1.9" and da.get("$schema", "").endswith("/v1.9/schema.json"), "declarativeAgent.json uses manifest v1.9")
    check(0 < len(instr.strip()) <= LIMITS["instructions"], f"instruction.txt has {len(instr)} chars (max {LIMITS['instructions']})")
    check(da.get("instructions") == "$[file('instruction.txt')]", "instructions are loaded from instruction.txt")
    check(len(substitute(da["name"])) <= LIMITS["name"], "agent name within 100 chars")
    check(len(da["description"]) <= LIMITS["description"], "agent description within 1000 chars")
    check(len(da.get("conversation_starters", [])) <= LIMITS["starters"], "at most 12 conversation starters")
    check(len(da.get("disclaimer", {}).get("text", "")) <= LIMITS["disclaimer"], "disclaimer within 500 chars")
    caps = {c["name"]: c for c in da.get("capabilities", [])}
    sp = caps.get("OneDriveAndSharePoint")
    check(bool(sp and (sp.get("items_by_url") or sp.get("items_by_sharepoint_ids"))),
          "SharePoint knowledge is limited to named locations (without them the agent searches everything the user can open)")
    check(da.get("behavior_overrides", {}).get("special_instructions", {}).get("discourage_model_knowledge") is True,
          "discourage_model_knowledge is on")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    top = re.search(r"^## \[(\d+\.\d+\.\d+)\]", changelog, re.M)
    check(bool(top) and manifest.get("version") == top.group(1),
          f"app version {manifest.get('version')} matches the newest CHANGELOG entry")
    newest = changelog[top.start():].split("\n## ")[0] if top else ""
    check(manifest.get("version") == spec["koa"]["version"],
          f"app version {manifest.get('version')} equals the KOA version in the spec")

    # KOA files shipped in the koa-reference skill match the hashes recorded in core-files.json
    import hashlib
    core = json.loads((ROOT / "koa" / "spec" / "core-files.json").read_text(encoding="utf-8"))
    for name, meta in core.items():
        f = APP / "skills" / "koa-reference" / "core" / name
        if not f.exists():
            f = ROOT / "koa" / "spec" / name
        check(f.exists() and hashlib.sha256(f.read_bytes()).hexdigest() == meta["sha256"],
              f"{name} matches its recorded hash ({meta['package_path']}{', adapted' if meta.get('adapted') else ''})")
    agents = manifest.get("copilotAgents", {}).get("declarativeAgents", [])
    check(len(agents) == 1 and agents[0].get("file") == "declarativeAgent.json", "app manifest points to declarativeAgent.json")

    # The KOA response contract (for Copilot Chat via the cleaned KOA folder) matches the koa-intake skill
    contract = (ROOT / "koa" / "contract" / "KOA_RESPONSE_CONTRACT.md").read_text(encoding="utf-8")
    intake = (APP / "skills" / "koa-intake" / "SKILL.md").read_text(encoding="utf-8")
    c_body = contract[contract.index("## Operating rules"):].rstrip("\n")
    s_body = intake[intake.index("## Operating rules"):intake.index("## Lifecycle phase")].rstrip("\n") if "## Operating rules" in intake else ""
    check(c_body == s_body, "KOA_RESPONSE_CONTRACT.md matches the operating rules, output modes and quality gate in koa-intake")
    for name in ("## Output modes", "## Writing rules", "## Document templates", "## Output quality gate", "## Audit frame"):
        check(name in c_body, f"the response contract has the section {name[3:]}")
    gate_rows = re.findall(r"^\| (\d+) \|", c_body[c_body.index("## Output quality gate"):c_body.index("## Audit frame")], re.M)
    check(gate_rows == [str(i) for i in range(1, 15)], f"the output quality gate has 14 numbered checks ({len(gate_rows)} found)")
    check("n/14" in (APP / "instruction.txt").read_text(encoding="utf-8"), "the agent instruction names the 14-check quality gate")

    # Output document templates: one source in koa/templates, the same bytes in the koa-intake skill, each named in the
    # contract and each ending with the quality gate line
    tpl_src = sorted((ROOT / "koa" / "templates").glob("KOA_TEMPLATE_*.md"))
    check([f.name for f in tpl_src] == sorted(TEMPLATE_NAMES), f"koa/templates holds the {len(TEMPLATE_NAMES)} output templates")
    for f in tpl_src:
        copy = APP / "skills" / "koa-intake" / "templates" / f.name
        body = f.read_text(encoding="utf-8")
        check(copy.exists() and copy.read_bytes() == f.read_bytes() and f.name in c_body and "QA:" in body
              and "## Revision history" in body and "doc_kind:" in body and "based_on:" in body,
              f"{f.name} is in koa-intake, named in the contract, has document control and the QA line")

    # KOA Markdown knowledge standard: one source in koa/knowledge, the same bytes in the koa-evidence skill, a template
    # for every type and register, and a made-up example pack that passes tools/check_knowledge.py
    sys.path.insert(0, str(ROOT / "tools"))
    import check_knowledge as ck
    kdir = ROOT / "koa" / "knowledge"
    kskill = APP / "skills" / "koa-evidence" / "knowledge"
    kfiles = [kdir / "KOA_KNOWLEDGE_STANDARD.md", *sorted((kdir / "templates").glob("KOA_KN_*.md"))]
    check(sorted(f.name for f in kfiles[1:]) == sorted(KN_TEMPLATES),
          f"koa/knowledge/templates holds a template for each of the {len(ck.TYPES)} types, the registers and the index")
    check(all((kskill / f.relative_to(kdir)).exists() and (kskill / f.relative_to(kdir)).read_bytes() == f.read_bytes()
              for f in kfiles), "the koa-evidence skill carries the same knowledge standard and templates")
    check("KOA_KNOWLEDGE_STANDARD.md" in c_body and "## Project knowledge packs" in c_body,
          "the response contract tells KOA to write project packs in the knowledge standard")
    check("## Document control" in c_body and "never edit an APPROVED version" in c_body,
          "the response contract tells KOA to version and trace every document it produces")
    for kind, (prefix, _, heads, _, _, _) in ck.TYPES.items():
        tpl = (kdir / "templates" / f"KOA_KN_{kind.upper()}.md").read_text(encoding="utf-8")
        tfm, tbody = ck.front_matter(tpl)
        if not (tfm and tfm.get("type") == kind and tfm.get("id") == f"{prefix}-001" and ck.headings(tbody) == heads):
            check(False, f"template KOA_KN_{kind.upper()}.md has the front matter and headings of a {kind}")
    example = kdir / "example-pack" / "01_Active_Projects" / "Clinic_Booking_Demo" / "10_KOA_Standard_Knowledge"
    pack = ck.run(example)
    bad = {k: v for k, v in pack.errors.items() if v and k != "KC-12"}
    check(not bad and len(pack.items) >= 11, f"the example pack passes the knowledge checks ({len(pack.items)} items)"
          + (f": {bad}" if bad else ""))
    import shutil
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        broken = pathlib.Path(tmp) / "pack"
        shutil.copytree(example, broken)
        api = next((broken / "02_Knowledge").glob("API-001*.md"))
        api.write_text(api.read_text(encoding="utf-8").replace("trace_up: [FLW-001]", "trace_up: [DEC-001]"), encoding="utf-8")
        tst = next((broken / "07_Assurance").glob("TST-001*.md"))
        tst.write_text(tst.read_text(encoding="utf-8").replace("evidence: [EVD-001]", "evidence: []"), encoding="utf-8")
        rul = next((broken / "02_Knowledge").glob("RUL-001*.md"))
        rul.write_text(rul.read_text(encoding="utf-8").replace("## Exceptions", "## Notes"), encoding="utf-8")
        failed = {k for k, v in ck.run(broken).errors.items() if v}
        check({"KC-04", "KC-06", "KC-09", "KC-10", "KC-11"} <= failed,
              f"check_knowledge.py catches a wrong trace link, a test without evidence and a missing heading ({sorted(failed)})")
    with tempfile.TemporaryDirectory() as tmp:
        docs = pathlib.Path(tmp) / "pack"
        shutil.copytree(example, docs)
        approved = next((docs / "05_Artifacts" / "documents").glob("DOC-001_v1.1.0*.md"))
        approved.write_text(approved.read_text(encoding="utf-8").replace("HTTPS only", "HTTP allowed"), encoding="utf-8")
        next((docs / "05_Artifacts" / "documents").glob("DOC-001_v1.0.0*.md")).unlink()
        rul = next((docs / "02_Knowledge").glob("RUL-002*.md"))
        rul.write_text(rul.read_text(encoding="utf-8").replace("version: 0.1.0", "version: 0.2.0"), encoding="utf-8")
        pk = ck.run(docs, write=True)
        msgs = " ".join(pk.errors["KC-14"] + pk.errors["KC-15"])
        check("changed in place" in msgs and "file is gone" in msgs and "STALE" in msgs,
              "check_knowledge.py catches an approved document edited in place, a deleted version and a stale document, "
              "even after --write")
    check(len(pack.docs) >= 3 and {d["fm"].get("status") for d in pack.docs.values()} >= {"APPROVED", "SUPERSEDED"},
          f"the example pack has versioned documents ({len(pack.docs)} versions)")
    same = []
    for f in sorted(kdir.rglob("*.md")):
        t = f.read_text(encoding="utf-8")
        end = t.find("\n---\n", 4)
        if t.startswith("---\n") and end > 0:
            same.append(ck.plain(ck.yaml.safe_load(t[4:end]) or {}) == ck.plain(ck.mini_yaml(t[4:end])))
    saved, ck.yaml = ck.yaml, None
    try:
        no_yaml = {k: v for k, v in ck.run(example).errors.items() if v and k != "KC-12"}
    finally:
        ck.yaml = saved
    check(all(same) and not no_yaml, f"check_knowledge.py reads the front matter the same without PyYAML "
          f"({len(same)} files; KOA Kit runs without it)" + (f": {no_yaml}" if no_yaml else ""))
    wfl = [i for i in pack.items.values() if i["fm"].get("type") == "workflow"]
    check(len(wfl) == 1 and (example / "00_Project_Profile" / "WORKFLOW.bpmn").is_file()
          and any(i["fm"].get("bpmn") for i in pack.items.values() if i["fm"].get("type") == "flow"),
          "the example pack has a project workflow and a flow drawn in BPMN 2.0, with generated step tables")
    with tempfile.TemporaryDirectory() as tmp:
        wfp = pathlib.Path(tmp) / "pack"
        shutil.copytree(example, wfp)
        bp = next((wfp / "02_Knowledge").glob("FLW-001*.bpmn"))
        bp.write_text(bp.read_text(encoding="utf-8").replace('name="Pick free slot"', 'name="Pick"'), encoding="utf-8")
        wmd = wfp / "00_Project_Profile" / "WORKFLOW.md"
        wmd.write_text(wmd.read_text(encoding="utf-8").replace("| Draft design note |", "| Draft design |"),
                       encoding="utf-8")
        log = wfp / "07_Assurance" / "WORKFLOW_LOG.md"
        log.write_text(log.read_text(encoding="utf-8").replace(
            "| Task_WriteRequirements | DONE |", "| Task_BuildFeature | DONE |"), encoding="utf-8")
        req = next((wfp / "02_Knowledge").glob("REQ-001*.md"))
        req.write_text(req.read_text(encoding="utf-8").replace("book a free appointment slot online.\"",
                                                               "book any slot online.\""), encoding="utf-8")
        brief = wfp.parent / "sources" / "project-brief.md"
        brief.parent.mkdir()
        shutil.copy(example.parent / "sources" / "project-brief.md", brief)
        pw = ck.run(wfp)
        failed = {k for k, v in pw.errors.items() if v}
        check({"KC-16", "KC-17", "KC-19", "KC-20"} <= failed,
              f"check_knowledge.py catches a bad BPMN task name, an edited step table, a quote not in its source and a "
              f"step done out of order ({sorted(failed)})")
        log.write_text(log.read_text(encoding="utf-8").replace("| Task_BuildFeature | DONE |",
                                                               "| Task_WriteRequirements | DONE |").replace(
            "| APPROVED | Product owner |", "| APPROVED | Architect |"), encoding="utf-8")
        check(any("approved by the role Product owner" in m for m in ck.run(wfp).errors["KC-20"]),
              "check_knowledge.py catches an approval recorded by the wrong role")

    # clean_core.py on a sample ZIP (no real data): keeps every core file, redacts in place, adds Markdown versions,
    # keeps only md, json and yaml by default (other formats only as their Markdown version, listed in the manifest),
    # holds back what it cannot redact until an approved deletion, keeps the three root folders and writes a manifest
    import tempfile
    import zipfile
    S = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    xlsx = io.BytesIO()
    with zipfile.ZipFile(xlsx, "w") as x:
        x.writestr("xl/workbook.xml", f'<workbook xmlns="{S}" xmlns:r="{R}"><sheets><sheet name="Samplecorp plan" '
                                      f'sheetId="1" r:id="rId1"/></sheets></workbook>')
        x.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
                   'relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml" Type="x"/></Relationships>')
        x.writestr("xl/worksheets/sheet1.xml", f'<worksheet xmlns="{S}"><sheetData><row r="1"><c r="A1" t="inlineStr">'
                   '<is><t>Item</t></is></c><c r="B1" t="inlineStr"><is><t>Owner</t></is></c></row><row r="2"><c r="A2" '
                   't="inlineStr"><is><t>Gate</t></is></c><c r="B2" t="inlineStr"><is><t>samplecorp</t></is></c></row>'
                   '</sheetData></worksheet>')
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        with zipfile.ZipFile(t / "sample.zip", "w") as z:
            z.writestr("PKG/00_COS_Core/README.md", "generic core")
            z.writestr("PKG/00_COS_Core/private.md", "mentions SampleCorp and " + "a" + "@" + "b.example.com")
            z.writestr("PKG/00_COS_Core/data.csv", "gate,owner\nG01,samplecorp\n")
            z.writestr("PKG/00_COS_Core/registry.json", '{"gates": ["G01"]}')
            z.writestr("PKG/00_COS_Core/book.xlsx", xlsx.getvalue())
            z.writestr("PKG/00_COS_Core/image.png", b"\x89PNG\x00\x00samplecorp")
            z.writestr("PKG/01_Active_Projects/p/readme.md", "project data")
        (t / "terms.txt").write_text("samplecorp\n", encoding="utf-8")
        cmd = [sys.executable, "-I", str(ROOT / "tools" / "clean_core.py"), str(t / "sample.zip"), str(t / "out"),
               "--terms", str(t / "terms.txt")]
        first = subprocess.run(cmd, capture_output=True, text=True)
        base = t / "out" / "PKG"
        core = base / "00_COS_Core"
        ok1 = (first.returncode == 2 and not (core / "image.png").exists()
               and all((core / f).exists() for f in ("README.md", "private.md", "registry.json", "registry.json.md",
                                                       "data.csv.md", "book.xlsx.md"))
               and not (core / "data.csv").exists() and not (core / "book.xlsx").exists()
               and "left out of this build" in (core / "data.csv.md").read_text(encoding="utf-8")
               and "samplecorp" not in (core / "private.md").read_text(encoding="utf-8").lower()
               and "[REDACTED_1]" in (core / "private.md").read_text(encoding="utf-8")
               and "| G01 | [REDACTED_1] |" in (core / "data.csv.md").read_text(encoding="utf-8")
               and "### Sheet: REDACTED_1 plan" in (core / "book.xlsx.md").read_text(encoding="utf-8"))
        (t / "approved.txt").write_text("00_COS_Core/image.png\tbinary with a private term; owner approved\n",
                                        encoding="utf-8")
        second = subprocess.run(cmd + ["--approved-deletions", str(t / "approved.txt")], capture_output=True, text=True)
        man = json.loads((base / "KOA_CLEAN_MANIFEST.json").read_text(encoding="utf-8")) if (base / "KOA_CLEAN_MANIFEST.json").exists() else {}
        counts = man.get("counts", {})
        removed = (man.get("removed_non_standard") or {}).get("files", [])
        csv_sha = hashlib.sha256(b"gate,owner\nG01,samplecorp\n").hexdigest()
        ok2 = (second.returncode == 0 and counts.get("core_files_in_package") == 6 and counts.get("REDACTED") == 1
               and counts.get("REMOVED_NON_STANDARD") == 2 and counts.get("DELETED_WITH_APPROVAL") == 1
               and counts.get("markdown_added") == 3
               and sorted((r["path"], r["markdown"]) for r in removed) == [
                   ("00_COS_Core/book.xlsx", "00_COS_Core/book.xlsx.md"), ("00_COS_Core/data.csv", "00_COS_Core/data.csv.md")]
               and any(r["path"] == "00_COS_Core/data.csv" and r["sha256"] == csv_sha and r["type"] == "csv" for r in removed)
               and "2026-12-31" in (man.get("removed_non_standard") or {}).get("reason", "")
               and all((base / r).is_dir() for r in ("00_COS_Core", "01_Active_Projects", "02_Reference_Knowledge"))
               and not (base / "01_Active_Projects" / "p").exists()
               and (core / "11_Artifact_Contracts_Templates" / "prompt_contracts" / "KOA_RESPONSE_CONTRACT.md").exists()
               and all((core / "11_Artifact_Contracts_Templates" / "output_templates" / n).exists() for n in TEMPLATE_NAMES)
               and (core / "09_Project_Isolation_Adapters" / "project_knowledge_standard_md" / "KOA_KNOWLEDGE_STANDARD.md").exists()
               and len(list((core / "09_Project_Isolation_Adapters" / "project_knowledge_standard_md" / "templates")
                            .glob("KOA_KN_*.md"))) == len(KN_TEMPLATES))
        third = subprocess.run(cmd[:4] + [str(t / "out3")] + cmd[5:] + ["--approved-deletions", str(t / "approved.txt"),
                                                                        "--keep-all-formats"], capture_output=True, text=True)
        core3 = t / "out3" / "PKG" / "00_COS_Core"
        book_ok = False
        if (core3 / "book.xlsx").exists():
            with zipfile.ZipFile(core3 / "book.xlsx") as bk:
                book_ok = bk.testzip() is None and "REDACTED_1 plan" in bk.read("xl/workbook.xml").decode("utf-8")
        ok3 = (third.returncode == 0 and (core3 / "data.csv").exists() and (core3 / "data.csv.md").exists() and book_ok
               and "kept next to this file" in (core3 / "data.csv.md").read_text(encoding="utf-8"))
        check(ok1, "clean_core.py redacts text, CSV and Excel, keeps md and json, keeps CSV and Excel only as Markdown "
                   "versions, and holds back a file it cannot redact (exit 2)")
        check(ok2, "clean_core.py drops a core file only with an approved deletion, keeps the three root folders, "
                   "the contract, the output templates, the knowledge standard and a manifest listing each "
                   "non-standard file with its hash")
        check(ok3, "clean_core.py --keep-all-formats keeps the originals (a valid redacted xlsx) next to their Markdown versions")

    # Claude Code guard layer (.claude): the hook blocks locked paths, protected deletions and banned commands, an
    # approved deletion passes, the settings point to hooks that exist, and GT-GUARD flags the same changes in a PR
    hook = ROOT / ".claude" / "hooks" / "block_protected.py"
    settings = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    cmds = [h["command"] for ev in settings.get("hooks", {}).values() for m in ev for h in m["hooks"]]
    check(all((ROOT / ".claude" / "hooks" / c.split("/hooks/")[1].strip('"')).exists() for c in cmds) and len(cmds) >= 3,
          "the Claude Code settings point to hooks that exist (PreToolUse, Stop, SubagentStop)")
    locked_list = (ROOT / ".claude" / "protected-paths.txt").read_text(encoding="utf-8")
    check(all(x in locked_list for x in ("koa/spec/", "koa/contract/KOA_RESPONSE_CONTRACT.md", ".claude/",
                                         "appPackage/skills/koa-reference/core/")),
          "the locked paths include the spec, the response contract, the KOA copies and .claude")
    check("**/00_COS_Core/" in (ROOT / ".claude" / "no-delete-paths.txt").read_text(encoding="utf-8"),
          "no file in any 00_COS_Core folder may be deleted without approval")

    def hook_exit(tool: str, inp: dict, script: pathlib.Path = hook) -> int:
        payload = json.dumps({"tool_name": tool, "tool_input": inp, "cwd": str(ROOT)})
        env = {k: v for k, v in __import__("os").environ.items() if k != "KOA_PROTECTED_CHANGE_APPROVED"}
        return subprocess.run([sys.executable, str(script)], input=payload, capture_output=True, text=True,
                              env=env).returncode

    cases = [
        ("Edit", {"file_path": str(ROOT / "koa/spec/koa.yaml")}, 2),
        ("Write", {"file_path": str(ROOT / "koa/contract/KOA_RESPONSE_CONTRACT.md")}, 2),
        ("Edit", {"file_path": str(ROOT / "docs/usage.md")}, 0),
        ("Edit", {"file_path": str(ROOT / "koa/templates/KOA_TEMPLATE_REPORT_BRIEF.md")}, 0),
        ("Bash", {"command": "rm koa/templates/KOA_TEMPLATE_REPORT_BRIEF.md"}, 2),
        ("Bash", {"command": "cd /data/KOA/00_COS_Core && rm README.md"}, 2),
        ("Bash", {"command": "git rm appPackage/skills/koa-gates/SKILL.md"}, 2),
        ("Bash", {"command": "find /data/KOA/00_COS_Core -name '*.log' -delete"}, 2),
        ("Bash", {"command": "echo x >> koa/spec/koa.yaml"}, 2),
        ("Bash", {"command": "rm -rf build/"}, 0),
        ("Bash", {"command": "git push -u origin my-branch"}, 0),
        ("Bash", {"command": "git push origin main"}, 2),
        ("Bash", {"command": "git push --force origin my-branch"}, 2),
        ("Bash", {"command": "gh pr merge 8"}, 2),
        ("Bash", {"command": "git tag V0.8.0"}, 2),
    ]
    wrong = [f"{tool} {inp}" for tool, inp, want in cases if hook_exit(tool, inp) != want]
    check(not wrong, f"the guard hook blocks {sum(w == 2 for *_, w in cases)} and allows "
                     f"{sum(w == 0 for *_, w in cases)} sample calls" + (f"; wrong: {wrong}" if wrong else ""))
    import shutil
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        g = pathlib.Path(tmp) / ".claude"
        shutil.copytree(ROOT / ".claude", g)
        (g / "approved-deletions.txt").write_text("koa/templates/old.md\tsuperseded by the new template; owner "
                                                  "approved\n", encoding="utf-8")
        inp = {"command": "rm koa/templates/old.md"}
        payload = json.dumps({"tool_name": "Bash", "tool_input": inp, "cwd": tmp})
        rc_ok = subprocess.run([sys.executable, str(g / "hooks" / "block_protected.py")], input=payload,
                               capture_output=True, text=True).returncode
        payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": "rm koa/templates/other.md"}, "cwd": tmp})
        rc_no = subprocess.run([sys.executable, str(g / "hooks" / "block_protected.py")], input=payload,
                               capture_output=True, text=True).returncode
        check(rc_ok == 0 and rc_no == 2, "a deletion the owner approved with a reason passes; any other is blocked")
    import check_guard as cg
    locked_p, nodel_p = cg.prefixes("protected-paths.txt"), cg.prefixes("no-delete-paths.txt")
    sample = ["M\tdocs/usage.md", "A\tkoa/templates/new.md", "M\tkoa/contract/KOA_RESPONSE_CONTRACT.md",
              "D\tkoa/knowledge/templates/KOA_KN_RULE.md", "R100\tappPackage/skills/koa-gates/SKILL.md\tx/SKILL.md",
              "M\t.github/workflows/ci.yml"]
    found = cg.violations(sample, locked_p, nodel_p)
    check(len(found) == 4 and not any("docs/usage.md" in f or "new.md" in f for f in found),
          f"GT-GUARD flags locked-path changes and protected deletions, and lets other changes through ({len(found)} of 6)")

    # Skills
    skills = da.get("agent_skills", [])
    check(0 < len(skills) <= LIMITS["skills"], f"{len(skills)} skills (max {LIMITS['skills']})")
    referenced = set()
    skill_files = 0
    for s in skills:
        folder = APP / s["folder"]
        referenced.add(folder.resolve())
        md = folder / "SKILL.md"
        if not md.exists():
            check(False, f"{s['folder']}/SKILL.md exists")
            continue
        fm, body = frontmatter(md.read_text(encoding="utf-8"))
        check(fm.get("name") == folder.name, f"{s['folder']}: front matter name matches the folder")
        check(bool(str(fm.get("description", "")).strip()), f"{s['folder']}: has a description")
        check(len(body) <= LIMITS["skill_chars"], f"{s['folder']}: {len(body)} chars of instructions (max {LIMITS['skill_chars']})")
        for f in folder.rglob("*"):
            if f.is_file():
                skill_files += 1
                depth = len(f.relative_to(APP / "skills").parts) - 1
                check(depth <= LIMITS["skill_depth"], f"{f.relative_to(APP)} depth {depth} (max {LIMITS['skill_depth']})")
    check(skill_files <= LIMITS["skill_files"], f"{skill_files} files in skills (max {LIMITS['skill_files']})")
    on_disk = {p.parent.resolve() for p in (APP / "skills").glob("*/SKILL.md")}
    check(on_disk == referenced, "every skill folder is listed in declarativeAgent.json and every listed one exists")

    size = sum(f.stat().st_size for f in APP.rglob("*") if f.is_file() and "build" not in f.relative_to(APP).parts)
    check(size <= LIMITS["package_bytes"], f"app package content {size} bytes (max 10 MB)")

    # Generated reference is current
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "build_reference.py"), "--check"], capture_output=True, text=True)
    check(r.returncode == 0, "koa-reference skill matches koa/spec (tools/build_reference.py --check)")

    # KOA ids used by the agent exist in the spec
    used = ids_in(instr)
    for md in list((APP / "skills").glob("*/SKILL.md")) + list((APP / "skills").glob("*/*.md")):
        used |= ids_in(md.read_text(encoding="utf-8"))
    unknown = sorted(i for i in used if i not in known and not ("-G" in i and i in stage_gates))
    # Kxx-Gyy ids that are not a stage's direct gate are allowed only if their module exists
    unknown = [i for i in unknown if not ("-G" in i and i.split("-")[0] in known)]
    check(not unknown, "KOA ids in instructions and skills are defined in the spec" + (f": unknown {unknown}" if unknown else ""))

    # Privacy: no real tenant URL, no e-mail address, no secrets in committed text
    problems = []
    for f in ROOT.rglob("*"):
        rel = f.relative_to(ROOT)
        if not f.is_file() or rel.parts[0] in {".git", "node_modules"} or "build" in rel.parts:
            continue
        if f.suffix not in TEXT_SUFFIXES or (rel.parts[0] == "env" and not f.name.endswith(".sample")):
            continue
        text = f.read_text(encoding="utf-8", errors="ignore")
        for host in re.findall(r"[\w.-]+\.sharepoint\.com", text, re.I):
            if host.lower() not in PLACEHOLDER_HOSTS:
                problems.append(f"{rel}: real SharePoint host {host}")
        for mail in EMAIL_RE.findall(text):
            if mail.lower() not in EMAIL_OK and not mail.lower().endswith((".png", ".md")):
                problems.append(f"{rel}: e-mail address")
        if SECRET_RE.search(text):
            problems.append(f"{rel}: looks like a secret")
    check(not problems, "no tenant URL, e-mail address or secret in committed files" + (f": {problems}" if problems else ""))

    # COMPACT_V3: the schema copy in the skill equals the spec copy, and the skill's example packet validates
    spec_schema = ROOT / "koa" / "spec" / "compact_prompt_packet.schema.json"
    skill_schema = APP / "skills" / "koa-intake" / "compact_prompt_packet.schema.json"
    check(spec_schema.read_bytes() == skill_schema.read_bytes(), "koa-intake carries the same COMPACT_V3 schema as koa/spec")
    try:
        import jsonschema
        example = re.search(r"```yaml\n(.*?)```", (APP / "skills" / "koa-intake" / "SKILL.md").read_text(encoding="utf-8"), re.S)
        schema = json.loads(spec_schema.read_text(encoding="utf-8"))
        errs = list(jsonschema.Draft202012Validator(schema).iter_errors(yaml.safe_load(example.group(1)))) if example else ["no example"]
        check(not errs, "koa-intake example packet validates against the COMPACT_V3 schema" + (f": {errs[:2]}" if errs else ""))
    except ImportError:
        results.append(("NOT_RUN", "COMPACT_V3 example validation (pip install jsonschema)"))

    # Optional: Microsoft's JSON schemas
    if a.schemas:
        import jsonschema
        base = pathlib.Path(a.schemas)
        for doc, schema_path in ((json.loads(substitute(da_text)), base / "copilot/declarative-agent/v1.9/schema.json"),
                                 (json.loads(substitute((APP / "manifest.json").read_text(encoding="utf-8"))),
                                  base / f"teams/v{manifest['manifestVersion']}/MicrosoftTeams.schema.json")):
            if not schema_path.exists():
                check(False, f"schema {schema_path} found")
                continue
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
            errs = list(jsonschema.validators.validator_for(schema)(schema).iter_errors(doc))
            check(not errs, f"valid against {schema_path.relative_to(base)}" + (f": {[e.message[:120] for e in errs[:3]]}" if errs else ""))
    else:
        results.append(("NOT_RUN", "Microsoft JSON schema validation (pass --schemas)"))

    for status, what in results:
        print(f"{status:8} {what}")
    failed = sum(1 for s, _ in results if s == "FAIL")
    print(f"\n{len(results)} checks, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
