# Open items

Things that are not settled yet. Each stays OPEN until someone closes it with evidence.

| Id | What | Who can close it |
|---|---|---|
| KOA-OPEN-006 | K04, K05, K06 and K10 have different names in `module_manifest.json` and `policy.yaml`. The spec uses `module_manifest.json` and shows the other name. | Knowledge owner |
| KOA-OPEN-007 | The explanatory gates G00-G11 do not match the package registry gates COSK3-G00..G11 with the same numbers, and their source (the architecture review) is not in the package. The agent keeps the two apart by prefix. | Knowledge owner |
| KOA-OPEN-008 | Constitutional principle ids COSK3-P01..P18 use the same P prefix as lifecycle phases COSK3-P00..P15. | Knowledge owner |
| KOA-OPEN-009 | The COMPACT_V3 template has `profile: COMPACT_V3`, which the schema rejects. | Knowledge owner, through a controlled change |
| M365-OPEN-001 | The agent has not been tested in a real tenant: provisioning, skills loading, SharePoint grounding and the prompts in `evals/prompts.json` are NOT_RUN. | Owner with a test tenant |
| M365-OPEN-002 | `atk validate` (Microsoft's online validation) not run; only the offline JSON schemas bundled with Agents Toolkit CLI 1.1.19 were checked. | Runs during `atk provision` |
| M365-OPEN-003 | Icons are simple placeholders. | Owner |
| M365-OPEN-004 | Skills need declarative agent manifest v1.9 and, in Agents Toolkit, `TEAMSFX_AGENT_SKILLS=true`; whether the model reads `catalog.md` and the `core` files inside a skill is not tested. | Test tenant |
| M365-OPEN-005 | The rule reference matrix (`RULE_REFERENCE_MATRIX.csv`) is not shipped because it names projects; S07 rule resolution needs the package in SharePoint or a person. | Knowledge owner: a generic matrix |
| M365-OPEN-006 | The agent cannot yet validate a COMPACT_V3 packet itself (a script in the skill sandbox is planned). Eval prompts use long expected answers. | Next version |
| KIT-OPEN-001 | KOA Kit's `gates/koa-gate-map.yaml` labels modules K05-K13 differently from the package and maps the explanatory G00-G11, not the registry gates. | Pull request on KOA Kit |
| M365-OPEN-007 | Path A: whether Copilot saves each of the three memory prompts whole and applies them consistently is not measured; Microsoft publishes no size limit for memories. | Owner, by checking saved memories and sample answers |
