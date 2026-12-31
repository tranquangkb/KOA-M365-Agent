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
import json
import pathlib
import re
import subprocess
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "appPackage"
SPEC = ROOT / "koa" / "spec" / "koa.yaml"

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
    check(c_body == s_body, "KOA_RESPONSE_CONTRACT.md matches the operating rules and answer frame in koa-intake")

    # clean_core.py builds the three root folders, the response contract and the manifest (sample ZIP, no real data)
    import tempfile
    import zipfile
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        with zipfile.ZipFile(t / "sample.zip", "w") as z:
            z.writestr("PKG/00_COS_Core/README.md", "generic core")
            z.writestr("PKG/00_COS_Core/private.md", "mentions samplecorp")
            z.writestr("PKG/01_Active_Projects/p/readme.md", "project data")
        (t / "terms.txt").write_text("samplecorp\n", encoding="utf-8")
        run = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "clean_core.py"), str(t / "sample.zip"),
                              str(t / "out"), "--terms", str(t / "terms.txt")], capture_output=True, text=True)
        base = t / "out" / "PKG"
        man = json.loads((base / "KOA_CLEAN_MANIFEST.json").read_text(encoding="utf-8")) if (base / "KOA_CLEAN_MANIFEST.json").exists() else {}
        paths = {f["path"] for f in man.get("files", [])}
        check(run.returncode == 0
              and all((base / r).is_dir() for r in ("00_COS_Core", "01_Active_Projects", "02_Reference_Knowledge"))
              and "00_COS_Core/11_Artifact_Contracts_Templates/prompt_contracts/KOA_RESPONSE_CONTRACT.md" in paths
              and "00_COS_Core/private.md" not in paths and not (base / "01_Active_Projects" / "p").exists()
              and man.get("left_out_for_terms_or_email") == 1,
              "clean_core.py keeps the three root folders, adds the contract, drops listed terms and project data, writes the manifest")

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
