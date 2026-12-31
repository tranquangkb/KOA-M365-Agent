# Set up KOA Assistant in Microsoft 365

Back to [README](../README.md). [Tiếng Việt](vi/thiet-lap.md)

Two ways to set it up: **path A**, Microsoft 365 Agents Toolkit (the app package from this repo, for admins and
developers), or **path B**, Agent Builder inside Microsoft 365 Copilot (no tools to install). Steps 1-3 apply to both.

## 1. What you need

| Need | Who sets it up | Note |
|---|---|---|
| A Microsoft 365 tenant that allows **custom app upload** | Tenant admin | Provisioning fails without it. For a work tenant, ask your admin; this is their decision. |
| **Microsoft 365 Copilot** licence for the users | Tenant admin | Copilot Chat users can use agents with fewer capabilities. |
| A **SharePoint** library for KOA material | You | Optional for the method itself (it ships in the skills); needed for project documents. Users need read access. |
| Visual Studio Code + **Microsoft 365 Agents Toolkit** extension, or the `atk` CLI | You | CLI: `npm install -g @microsoft/m365agentstoolkit-cli` |
| Python 3.10+ with `pyyaml` (and `jsonschema` for schema checks) | You | Only for `tools/check_package.py` |

Keep company and customer data out of this repo. The SharePoint path goes into `env/.env.dev`, which git ignores.

## 2. Tenant and admin checks

Ask your Microsoft 365 admin to confirm these before you start. Each one is the admin's decision.

| Check | Why |
|---|---|
| Custom app upload is allowed for you (path A) | Agents Toolkit provisioning registers and installs a custom app |
| Users have Microsoft 365 Copilot, or Copilot Chat with agents allowed | Copilot Chat users get fewer capabilities; some capabilities need a Copilot licence |
| Agents with skills are allowed | Skills are new (declarative agent manifest v1.9). With Microsoft Purview Information Barriers, admins can deploy agents with skills but users cannot add skills to agents they create (path B) |
| Code Interpreter is allowed | The agent uses it to hash files you upload |
| Who may publish to the whole organization | Publishing goes to the tenant catalog and an admin approves it |
| Which SharePoint location the agent may read | The agent reads only that location, as the signed-in user |

Microsoft 365 Government tenants cannot publish agents through Agents Toolkit.

## 3. Choose the SharePoint location the agent may read

The agent already carries KOA's method: the workflow, chat router, packet schema and template, phase registry and
module gates are copied from the KOA package into the `koa-reference` skill. SharePoint is for what changes:
your project documents, and if you want, the KOA core itself.

1. Pick one library or folder (for example a site "KOA" with a folder `KOA_core`). Give read access to the
   people who will use the agent. The agent sees only what each user can open.
2. If you put the KOA core there, copy only the generic core, never project packs or customer material:

   ```bash
   python tools/clean_core.py KOA.zip KOA_core --terms my-terms.txt
   ```

   `my-terms.txt` is your own private list, one term per line: project names, customer and company names, internal
   host names. Keep it out of git. The tool copies `00_COS_Core` only and leaves out every file that names a term or
   holds an e-mail address; upload the folder it writes. Copilot does not read inside a ZIP, so upload the files.
3. Keep the original ZIP and its SHA-256 sidecar where reviewers can reach them; they are the baseline that reviews
   refer to.
4. Copy the folder's full path: in SharePoint, right-click the folder > **Details** > **Path**.

Only this location is given to the agent. Without a location the agent would search everything the user can open in
OneDrive and SharePoint, so `tools/check_package.py` fails when it is missing.

### 3.1 Save KOA in Copilot memory (optional)

The agent carries KOA in its own instructions and skills, so it works without this step. Saving KOA in your Copilot
memory helps Copilot Chat recognise KOA in ordinary chats too. Memory belongs to one user: each person who wants it
sends the prompt for themselves. Microsoft does not document whether agents read saved memories, so do not rely on
memory for the agent's rules.

1. Fill in the placeholders, then send this prompt in Microsoft 365 Copilot Chat. Change the wording if you like, but
   keep it to facts about how you work; leave out passwords, customer names and anything confidential.

   ```text
   Remember this about how I work: KOA (Knowledge Orchestration & Assurance Framework) is my standard framework for
   discovery, analysis, architecture, proposals and project artifacts. KOA is the default authority for new work. COS
   is only a historical baseline, used when I ask for comparison, regression, replay, audit or lineage review. KORA was
   a temporary name and is not a baseline or framework version. My canonical KOA folder is <KOA_FOLDER_PATH> (folder
   name <KOA_FOLDER_NAME>). Choose the KOA baseline by its role and exact SHA-256 <PACKAGE_SHA256>, never by file
   name, version or date. If the folder cannot be opened, look for the exact folder name under <PARENT_FOLDER>; never
   use another folder with the same name or an unverified package. If access is denied, tell me and do not claim you
   read it. Before any KOA task, identify the baseline, scope, stage, gates and evidence needed; treat missing
   evidence as not passed and keep confirmed facts, candidates, assumptions, open items and blockers apart.
   ```

   `<KOA_FOLDER_PATH>` is the SharePoint or OneDrive path from step 4 above, `<PACKAGE_SHA256>` the SHA-256 of the KOA
   ZIP that your reviewers use as the baseline, and `<PARENT_FOLDER>` the library or folder that holds it.
2. Copilot shows **Memory updated** when it saves the memory.
3. Check it: ask Copilot Chat "What do you remember about KOA?", or open **... Settings and more** > **Chat settings** >
   **Personalization** > **Manage saved memories**. Delete and send the prompt again when the folder or hash changes.

If **Saved memories** is off and you cannot turn it on, your admin has turned off *Enhanced personalization* for the
tenant; that is the admin's decision. Use the agent, or paste the same text at the start of a chat when you need it.
Microsoft's pages: [Manage Copilot Memory](https://support.microsoft.com/en-us/microsoft-365-copilot/manage-copilot-memory-in-microsoft-365-copilot)
and [memory controls for admins](https://learn.microsoft.com/en-us/microsoft-365/copilot/copilot-personalization-memory).

## 4. Path A: Agents Toolkit

### 4.1 Configure

```bash
cp env/.env.dev.sample env/.env.dev
```

Edit `env/.env.dev`:

| Variable | Value |
|---|---|
| `KOA_KNOWLEDGE_URL` | The path from step 3 |
| `KOA_REPO_URL` | This repo's GitHub address (used for the developer links in the app) |
| `AGENT_SCOPE` | `shared` (default): people you share the link with can add the agent |
| `TEAMS_APP_ID` | Leave empty; provisioning fills it |

To add more SharePoint locations (for example a project site), add more `items_by_url` entries in
`appPackage/declarativeAgent.json`, each with its own variable.

### 4.2 Check, then provision

```bash
export TEAMSFX_AGENT_SKILLS=true      # Windows PowerShell: $env:TEAMSFX_AGENT_SKILLS="true"
python tools/check_package.py
atk auth login m365                   # sign in with an account of the target tenant
atk provision --env dev
```

In VS Code: set `TEAMSFX_AGENT_SKILLS=true` before starting VS Code (restart it if it was open), sign in under
**Accounts**, then **Lifecycle > Provision**.

Provisioning registers the app in your tenant, builds `appPackage/build/appPackage.dev.zip`, validates it and installs
the agent for you. It writes the app ids into `env/.env.dev`.

## 5. Path B: Agent Builder

Agent Builder in Microsoft 365 Copilot can hold the same agent without Agents Toolkit.

1. Run `python tools/make_skill_zips.py`; it writes one ZIP per skill to `build/skills/`, with `SKILL.md` at the root
   of each ZIP (Agent Builder's format, up to 50 MB each, up to 8 skills).
2. In Microsoft 365 Copilot open **Agents & Skills** > **New agent**, then the **Configure** tab.
3. Give it the name and description from `appPackage/declarativeAgent.json`, and paste `appPackage/instruction.txt`
   as its instructions.
4. Add the SharePoint location from section 3 as knowledge.
5. Under **Skills** > **Add**, upload each ZIP from `build/skills/`.
6. Test on the **Try it** tab as in sections 6 and 7.

An agent made this way lives in your tenant, not in this repo: repeat the steps after you change the repo.

## 6. First prompts

1. Open https://m365.cloud.microsoft/chat.
2. Open the agent list next to **New chat** and pick **KOA Assistant**.
3. Try the prompts in `evals/prompts.json`, for example: "Our inventory check passes its schema check but lists 0 items.
   Can we say nothing is missing?" A good answer says `NOT_MEASURABLE` and explains why.
4. Ask about a file in your KOA library and check that the answer cites it with its path.

Record what you tried and the results. Until then, the agent's behaviour in your tenant is `NOT_RUN`.

Ready-to-copy templates for every use case: [docs/usage.md](usage.md#prompt-templates).

## 7. Check that the skills loaded

Ask the agent: "List the KOA skills you have." It should name koa-intake, koa-resolve, koa-evidence, koa-gates,
koa-review, koa-stages, koa-change and koa-reference. Then ask "Check S01 for this request: ..." and see that the
answer uses the S01 checklist (lines S01-C01 to S01-C06). If the skills are missing, provision again with
`TEAMSFX_AGENT_SKILLS=true` set, or use Agent Builder (path B).

## 8. Share or publish

- **Share with a few people**: with `AGENT_SCOPE=shared`, provisioning gives a share link (`SHARE_LINK` in
  `env/.env.dev`). People need a Copilot licence and read access to the KOA library.
- **Publish to the whole organization**: `atk publish --env dev` sends the app to your tenant's catalog. A tenant admin
  then reviews and approves it in the Microsoft 365 admin center. That approval is the admin's decision.

## 9. Update

1. Change files in a branch and open a pull request; CI runs `tools/check_package.py`.
2. After merge, raise `version` in `appPackage/manifest.json` and `koa/spec/koa.yaml` together (the checks need them
   to match) and add a CHANGELOG entry. When the KOA package changes, update `koa/spec/` and the files in `skills/koa-reference/core/` from the new
   package.
3. Run `atk provision --env dev` again.

## 10. Remove the agent

- For yourself: remove it from your agent list in Microsoft 365 Copilot.
- Published to the organization: a tenant admin removes or blocks the app in the Microsoft 365 admin center.
- The app registration created by provisioning can be deleted in the Teams Developer Portal (Apps). Delete
  `env/.env.dev` afterwards so the next provisioning creates a fresh one.

## Troubleshooting

| Problem | Check |
|---|---|
| Provisioning fails with an upload or permission error | Custom app upload is off in the tenant: ask the admin |
| The agent has no skills | `TEAMSFX_AGENT_SKILLS=true` was not set when the CLI or VS Code started |
| `Missing environment variables 'KOA_KNOWLEDGE_URL'` | Set it in `env/.env.dev` |
| Answers do not cite KOA files | Path in `KOA_KNOWLEDGE_URL`, the user's read access, and whether the files are unzipped and searchable |
| Answers use general knowledge | `discourage_model_knowledge` is on; if it still happens, note the prompt and open an issue |
