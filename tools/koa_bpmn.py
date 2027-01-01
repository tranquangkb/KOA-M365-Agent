#!/usr/bin/env python3
"""Read a BPMN 2.0 workflow, check it, and write it as a step list in Markdown.

Shared by KOA-M365-Agent (tools/) and KOA Kit (tools/koa/); koa-shared.json keeps the two copies the same.

  python koa_bpmn.py check FILE.bpmn            # BPMN rules (exit 1 on a problem)
  python koa_bpmn.py md FILE.bpmn               # print the step table
  python koa_bpmn.py next FILE.bpmn LOG.md      # steps that can run now, from a workflow log

The BPMN file is the source of the workflow. The Markdown step table is generated from it, so people and agents read
the same steps; check_knowledge.py fails when the two differ. KOA follows the file step by step; it is not a BPMN
engine: nothing here runs tasks, timers or messages.

Rules checked (after the OMG BPMN 2.0.2 specification, ISO/IEC 19510, and the bpmnlint recommended rules):
  B01 the file is BPMN 2.0 XML without a DOCTYPE or entities
  B02 ids are unique and every sequence flow points to existing elements
  B03 each process has at least one start event and one end event
  B04 every activity has an owner: a lane, or else a named pool (participant)
  B05 every activity has a name of at least two words (verb and noun: "Approve design")
  B06 a gateway that splits names a condition on every outgoing flow except its default flow
  B07 every element after a start has an incoming flow, every element before an end an outgoing flow, and all of them
      can be reached from a start event
  B08 the diagram has a shape for each element and an edge for each flow, so modelling tools can open it

An approval step is a task with the attribute koa:approval="true" (xmlns:koa="urn:koa:workflow:1"). Modelling tools
such as bpmn.io and Camunda Modeler keep the attribute.
"""
from __future__ import annotations

import hashlib
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

BPMN = "http://www.omg.org/spec/BPMN/20100524/MODEL"
BPMNDI = "http://www.omg.org/spec/BPMN/20100524/DI"
KOA = "urn:koa:workflow:1"
ACTIVITIES = ("task", "userTask", "serviceTask", "manualTask", "scriptTask", "businessRuleTask", "sendTask",
              "receiveTask", "callActivity", "subProcess")
GATEWAYS = ("exclusiveGateway", "inclusiveGateway", "parallelGateway", "eventBasedGateway", "complexGateway")
EVENTS = ("startEvent", "endEvent", "intermediateCatchEvent", "intermediateThrowEvent", "boundaryEvent")
KIND = {"startEvent": "start", "endEvent": "end", "exclusiveGateway": "decision", "inclusiveGateway": "decision",
        "parallelGateway": "parallel", "eventBasedGateway": "decision", "complexGateway": "decision",
        "intermediateCatchEvent": "wait", "intermediateThrowEvent": "signal", "boundaryEvent": "event"}
COLUMNS = ["Step", "Id", "Kind", "Name", "Owner", "Inputs", "Outputs", "Next"]
LOG_COLUMNS = ["Step", "Status", "By", "Date", "Evidence"]
LOG_STATUSES = ("STARTED", "DONE", "APPROVED", "REJECTED", "BLOCKED")
COMPLETE = ("DONE", "APPROVED", "REJECTED")
MAX_BYTES = 2_000_000


def local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def cell(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "")).replace("|", "/").strip()


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Workflow:
    """A parsed BPMN file: nodes, flows, owners and problems found."""

    def __init__(self, path: pathlib.Path):
        self.path = pathlib.Path(path)
        self.problems: list[str] = []
        self.nodes: dict[str, dict] = {}     # id -> {tag, name, kind, owner, approval, inputs, outputs, process}
        self.flows: dict[str, dict] = {}     # id -> {source, target, name, condition}
        self.default_flows: set[str] = set()
        self.order: list[str] = []
        self._parse()
        if not self.problems:
            self._check()
            self._number()

    # ---------- reading ----------

    def _parse(self) -> None:
        raw = self.path.read_bytes()
        if len(raw) > MAX_BYTES:
            self.problems.append(f"B01 the file is larger than {MAX_BYTES} bytes")
            return
        if re.search(rb"<!DOCTYPE|<!ENTITY", raw, re.I):
            self.problems.append("B01 the file has a DOCTYPE or entity declarations; remove them")
            return
        try:
            root = ET.fromstring(raw)
        except ET.ParseError as e:
            self.problems.append(f"B01 not well-formed XML: {e}")
            return
        if root.tag != f"{{{BPMN}}}definitions":
            self.problems.append("B01 the root element is not BPMN 2.0 <definitions> "
                                 f"(namespace {BPMN})")
            return
        self.root = root
        ids = [e.get("id") for e in root.iter() if e.get("id")]
        dup = sorted({i for i in ids if ids.count(i) > 1})
        if dup:
            self.problems.append(f"B02 ids used twice: {', '.join(dup)}")
        self.participants = {p.get("processRef"): p.get("name", "")
                             for p in root.iter(f"{{{BPMN}}}participant") if p.get("processRef")}
        self.processes = list(root.iter(f"{{{BPMN}}}process"))
        if not self.processes:
            self.problems.append("B03 the file has no process")
        data_names = {e.get("id"): e.get("name", e.get("id"))
                      for t in ("dataObjectReference", "dataStoreReference", "dataObject")
                      for e in root.iter(f"{{{BPMN}}}{t}")}
        for proc in self.processes:
            pid = proc.get("id", "")
            lanes = {}
            for lane in proc.iter(f"{{{BPMN}}}lane"):
                for ref in lane.findall(f"{{{BPMN}}}flowNodeRef"):
                    lanes[(ref.text or "").strip()] = lane.get("name", "")
            for el in proc:
                tag = local(el.tag)
                if tag in ACTIVITIES or tag in GATEWAYS or tag in EVENTS:
                    nid = el.get("id", "")
                    ins = [data_names.get((a.findtext(f"{{{BPMN}}}sourceRef") or "").strip(), "")
                           for a in el.findall(f"{{{BPMN}}}dataInputAssociation")]
                    outs = [data_names.get((a.findtext(f"{{{BPMN}}}targetRef") or "").strip(), "")
                            for a in el.findall(f"{{{BPMN}}}dataOutputAssociation")]
                    approval = str(el.get(f"{{{KOA}}}approval", "")).lower() == "true"
                    kind = ("approval" if approval else "task") if tag in ACTIVITIES else KIND[tag]
                    self.nodes[nid] = {"tag": tag, "name": el.get("name", ""), "kind": kind, "approval": approval,
                                       "owner": lanes.get(nid) or self.participants.get(pid, ""),
                                       "in_lane": nid in lanes, "has_lanes": bool(lanes),
                                       "inputs": [i for i in ins if i], "outputs": [o for o in outs if o],
                                       "process": pid}
                    if el.get("default"):
                        self.default_flows.add(el.get("default"))
                elif tag == "sequenceFlow":
                    cond = el.find(f"{{{BPMN}}}conditionExpression")
                    self.flows[el.get("id", "")] = {"source": el.get("sourceRef", ""),
                                                    "target": el.get("targetRef", ""), "name": el.get("name", ""),
                                                    "condition": (cond.text or "").strip() if cond is not None else ""}

    # ---------- rules ----------

    def out(self, nid: str) -> list[dict]:
        return [f | {"id": k} for k, f in self.flows.items() if f["source"] == nid]

    def inc(self, nid: str) -> list[dict]:
        return [f | {"id": k} for k, f in self.flows.items() if f["target"] == nid]

    def _check(self) -> None:
        p = self.problems
        for fid, f in self.flows.items():
            for end in ("source", "target"):
                if f[end] not in self.nodes:
                    p.append(f"B02 sequence flow {fid} has {end} {f[end] or '(none)'} that is not an element")
        for proc in self.processes:
            tags = [n["tag"] for n in self.nodes.values() if n["process"] == proc.get("id")]
            if "startEvent" not in tags or "endEvent" not in tags:
                p.append(f"B03 process {proc.get('id')} needs a start event and an end event")
        for nid, n in self.nodes.items():
            label = f"{nid} ({n['name'] or n['tag']})"
            if n["tag"] in ACTIVITIES:
                if not n["owner"]:
                    p.append(f"B04 {label} has no owner: put it in a lane or in a named pool")
                elif n["has_lanes"] and not n["in_lane"]:
                    p.append(f"B04 {label} is in no lane")
                if len(n["name"].split()) < 2:
                    p.append(f"B05 {nid} needs a name of a verb and a noun, e.g. 'Approve design'")
            if n["tag"] in GATEWAYS and n["tag"] != "parallelGateway" and len(self.out(nid)) > 1:
                for f in self.out(nid):
                    if f["id"] not in self.default_flows and not (f["name"] or f["condition"]):
                        p.append(f"B06 flow {f['id']} out of gateway {label} needs a condition or a name")
            if n["tag"] not in ("startEvent", "boundaryEvent") and not self.inc(nid):
                p.append(f"B07 {label} has no incoming flow")
            if n["tag"] != "endEvent" and not self.out(nid):
                p.append(f"B07 {label} has no outgoing flow")
        seen = self._reach()
        for nid in self.nodes:
            if nid not in seen and self.nodes[nid]["tag"] != "boundaryEvent":
                p.append(f"B07 {nid} cannot be reached from a start event")
        shapes = {e.get("bpmnElement") for e in self.root.iter(f"{{{BPMNDI}}}BPMNShape")}
        edges = {e.get("bpmnElement") for e in self.root.iter(f"{{{BPMNDI}}}BPMNEdge")}
        if not list(self.root.iter(f"{{{BPMNDI}}}BPMNDiagram")):
            p.append("B08 the file has no diagram (BPMNDiagram); draw it in a modelling tool and save again")
        else:
            missing = sorted(set(self.nodes) - shapes) + sorted(set(self.flows) - edges)
            if missing:
                p.append(f"B08 no shape or edge for: {', '.join(missing)}")

    def _reach(self) -> list[str]:
        """Breadth-first order from the start events, following flows in file order."""
        queue = [n for n, v in self.nodes.items() if v["tag"] == "startEvent"]
        seen: list[str] = []
        while queue:
            nid = queue.pop(0)
            if nid in seen:
                continue
            seen.append(nid)
            queue += [f["target"] for f in self.out(nid) if f["target"] in self.nodes]
        return seen

    def _number(self) -> None:
        self.order = self._reach()

    # ---------- the step table ----------

    def step_no(self, nid: str) -> int:
        return self.order.index(nid) + 1

    def rows(self) -> list[list[str]]:
        rows = []
        for nid in self.order:
            n = self.nodes[nid]
            nxt = []
            for f in self.out(nid):
                if f["target"] not in self.nodes:
                    continue
                label = f["name"] or f["condition"]
                if f["id"] in self.default_flows:
                    label = (label + ", default").strip(", ") if label else "default"
                no = str(self.step_no(f["target"]))
                nxt.append(f"{no} ({cell(label)})" if label and len(self.out(nid)) > 1 else no)
            rows.append([str(self.step_no(nid)), nid, n["kind"], cell(n["name"]) or "-", cell(n["owner"]) or "-",
                         cell(", ".join(n["inputs"])) or "-", cell(", ".join(n["outputs"])) or "-",
                         "; ".join(nxt) or "end"])
        return rows

    def table(self) -> str:
        lines = ["| " + " | ".join(COLUMNS) + " |", "|" + "|".join("---" for _ in COLUMNS) + "|"]
        lines += ["| " + " | ".join(r) + " |" for r in self.rows()]
        return "\n".join(lines) + "\n"

    def steps(self) -> list[str]:
        """Activities (tasks and approval steps), the steps a person or agent does."""
        return [n for n in self.order if self.nodes[n]["tag"] in ACTIVITIES]

    def before(self, nid: str) -> list[tuple[str, str]]:
        """The nearest activities before nid, walking back through gateways and events, each with the names and
        conditions of the flows on the way (for example "rejected")."""
        found, seen = [], set()
        stack = [(f["source"], f"{f['name']} {f['condition']}".strip()) for f in self.inc(nid)]
        while stack:
            s, label = stack.pop()
            if (s, label) in seen or s not in self.nodes:
                continue
            seen.add((s, label))
            if self.nodes[s]["tag"] in ACTIVITIES:
                found.append((s, label.lower()))
            else:
                stack += [(f["source"], f"{label} {f['name']} {f['condition']}".strip()) for f in self.inc(s)]
        return found


def follows(wf: Workflow, prev: tuple[str, str], status: str) -> bool:
    """True when a completed step prev leads on along this path: after an approval step, a path named "approved"
    follows APPROVED and a path named "rejected" follows REJECTED; a path with neither word follows either."""
    step, label = prev
    if not wf.nodes[step]["approval"]:
        return True
    words = set(re.findall(r"[a-z]+", label))
    if "approved" in words or "rejected" in words:
        return status.lower() in words
    return True


# ---------- the workflow log ----------

def log_rows(text: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|") and not re.match(r"^\|[\s:|-]+\|$", s):
            rows.append([c.strip() for c in s.strip("|").split("|")])
    return rows[1:] if rows and rows[0] == LOG_COLUMNS else rows


def check_log(wf: Workflow, rows: list[list[str]]) -> list[str]:
    """Problems in a workflow log: unknown steps, wrong statuses, a step done before the step before it, an approval
    step closed by someone outside its lane."""
    problems, last = [], {}   # last: step -> (row number, status) of its latest completion
    steps = set(wf.steps())
    for n, row in enumerate(rows, 1):
        if len(row) < len(LOG_COLUMNS):
            problems.append(f"row {n}: needs {len(LOG_COLUMNS)} columns")
            continue
        step, status, by = row[0], row[1], row[2]
        if step not in steps:
            problems.append(f"row {n}: {step} is not a task in the workflow")
            continue
        node = wf.nodes[step]
        if status not in LOG_STATUSES:
            problems.append(f"row {n}: status {status} is not one of {', '.join(LOG_STATUSES)}")
            continue
        if node["approval"] and status == "DONE":
            problems.append(f"row {n}: {step} is an approval step; record APPROVED or REJECTED")
        if not node["approval"] and status in ("APPROVED", "REJECTED"):
            problems.append(f"row {n}: {step} is not an approval step; record DONE")
        if status in COMPLETE and not by:
            problems.append(f"row {n}: {step} {status} needs By")
        if node["approval"] and status in ("APPROVED", "REJECTED") and node["owner"].lower() not in by.lower():
            problems.append(f"row {n}: {step} is approved by the role {node['owner']}; By is {by or 'empty'}")
        if status in COMPLETE:
            if not ready(wf, step, last):
                names = ", ".join(sorted({p for p, _ in wf.before(step)}))
                problems.append(f"row {n}: {step} is {status} before the step before it ({names}) let it run")
            last[step] = (n, status)
    return problems


def ready(wf: Workflow, step: str, last: dict) -> bool:
    """A step can run when it has nothing before it and has not run, or when a step before it completed (along a
    path that follows that step's result) after this step last completed."""
    prev = wf.before(step)
    mine = last.get(step, (0, ""))[0]
    if not prev:
        return step not in last
    return any(p in last and last[p][0] > mine and follows(wf, (p, lbl), last[p][1]) for p, lbl in prev)


def completions(rows: list[list[str]]) -> dict:
    last = {}
    for n, row in enumerate(rows, 1):
        if len(row) > 1 and row[1] in COMPLETE:
            last[row[0]] = (n, row[1])
    return last


def next_steps(wf: Workflow, rows: list[list[str]]) -> list[str]:
    """Steps that can run now, from the log."""
    last = completions(rows)
    return [s for s in wf.steps() if ready(wf, s, last)]


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("check", "md", "next"):
        print(__doc__)
        return 2
    wf = Workflow(pathlib.Path(argv[1]))
    if wf.problems:
        for p in wf.problems:
            print(f"FAIL {p}")
        return 1
    if argv[0] == "check":
        print(f"PASS {argv[1]}: {len(wf.steps())} steps, {len(wf.flows)} flows")
    elif argv[0] == "md":
        print(wf.table(), end="")
    else:
        rows = log_rows(pathlib.Path(argv[2]).read_text(encoding="utf-8")) if len(argv) > 2 else []
        for p in check_log(wf, rows):
            print(f"FAIL {p}")
        for s in next_steps(wf, rows):
            n = wf.nodes[s]
            print(f"NEXT {wf.step_no(s)} {s}: {n['name']} ({n['owner']}{', approval' if n['approval'] else ''})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
