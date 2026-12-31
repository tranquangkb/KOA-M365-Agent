# Set up KOA Assistant in Microsoft 365

Back to [README](../README.md). [Tiếng Việt](vi/thiet-lap.md)

There are two ways to use KOA in Microsoft 365 Copilot:

| | A. Copilot Chat + memory (main) | B. KOA Assistant agent (optional) |
|---|---|---|
| Where KOA works | Every Copilot Chat session | Only when you pick the agent or @mention it |
| Setup | Upload KOA to your OneDrive, save three memory prompts | Install the app package from this repo, or build it in Agent Builder |
| Admin needed | No, if memory is on in your tenant | Yes: custom app upload or agents with skills allowed |
| How strict | Memory is short, and Copilot decides when to use it | Full instructions, output modes, quality gate, stage checklists and gates every time |

Most people start with A and add B for important work that needs the full checks and gates.

## 1. Path A: Copilot Chat + memory (main)

KOA lives in two places: the KOA files in your OneDrive, and three short memories that tell Copilot how to use them.
Saved memories apply to every Copilot Chat session, so KOA is there whenever you chat. Nothing is installed in the
tenant.

### 1.1 What you need

- Microsoft 365 Copilot Chat, signed in with your work account.
- **Saved memories** turned on: **... Settings and more** > **Chat settings** > **Personalization**. If you cannot turn
  it on, your admin has turned off *Enhanced personalization* for the tenant; that is the admin's decision. Use path B,
  or paste the three prompts at the start of a chat when you need them.
- The KOA package (ZIP) and its SHA-256, and Python 3.10+ for the clean-up tool.

### 1.2 Put KOA in your OneDrive

1. Build a clean copy of your KOA package, without project packs or customer material:

   ```bash
   python tools/clean_core.py KOA.zip KOA_core --terms my-terms.txt
   ```

   `my-terms.txt` is your own private list, one term per line: project names, customer and company names, people's
   names, internal host names. Keep it out of git. The build has the same layout as your package:

   | Folder or file | What it holds |
   |---|---|
   | `00_COS_Core/` | Every core file of the package, same folders and names, in standard formats only: Markdown, JSON and YAML. Words from your list are replaced with `[REDACTED_<n>]` and e-mail addresses with `[REDACTED_EMAIL]` |
   | `<file>.md` for each file that is not Markdown | A Markdown version: tables for Excel and CSV, text by heading for Word, slides for PowerPoint, a summary and the content for JSON and YAML, the code for scripts, the contents of a ZIP. It starts with the source path and its SHA-256. For scripts, CSV, Excel, text, logs, ZIP and Word files the original is left out and this version holds the content |
   | `01_Active_Projects/` | Empty, with a README: add your own projects here if this location may hold them |
   | `02_Reference_Knowledge/` | Empty, with a README: add reference material the same way |
   | `KOA_CLEAN_MANIFEST.json` | Every file in the build with size, SHA-256 and whether it was redacted, the source and Markdown pairs, the files left out as non-standard (path, type, original SHA-256, Markdown version), and counts |

   **Standard formats only.** The build keeps Markdown, JSON and YAML. Every other core file (scripts, CSV, Excel,
   text, logs, ZIP, Word) is kept as its Markdown version only, so Copilot reads the folder reliably; the framework
   owner approved this on 2026-12-31. Scripts in the Markdown version are for reading: they cannot be run from the
   folder. Excel formulas and formatting are not kept. Your package ZIP is not changed, so the originals are still
   there. Add `--keep-all-formats` to keep every original next to its Markdown version.

   **No other core file is deleted by the tool.** It adds files and edits text only. When a file cannot be redacted safely
   (a word from your list in its name, a binary such as a PDF or image, or a damaged file), the tool leaves it out of
   this build, lists it as `PENDING_APPROVAL` in `KOA_core/clean_core_actions.json` and exits with code 2. Decide for
   each one: fix the source, or approve its deletion with a reason in a private file (`<path><TAB><reason>` per line)
   and run again with `--approved-deletions approved.txt`. `clean_core_actions.json` names every file and what was
   done to it; keep it on your computer.

   **Why Markdown versions:** Copilot reads Markdown reliably, reads Excel and JSON less reliably, and does not read
   inside ZIP files. The memory prompt and the response contract tell Copilot to read the `.md` version, to use it as
   the copy of a file left out of the build, and to treat a JSON or YAML file as authoritative over its `.md` version.

   The tool also adds the KOA response contract,
   `00_COS_Core/11_Artifact_Contracts_Templates/prompt_contracts/KOA_RESPONSE_CONTRACT.md` (operating rules, output
   modes, writing rules, the output quality gate, the audit frame, date check, security risks), and four document
   templates in `00_COS_Core/11_Artifact_Contracts_Templates/output_templates/`, and the KOA Markdown knowledge
   standard with its templates in `00_COS_Core/09_Project_Isolation_Adapters/project_knowledge_standard_md/`, for
   project knowledge packs ([usage](usage.md#prompt-templates), UC-14). Prompt 3 below tells Copilot to follow them,
   so Copilot Chat answers the same way as the agent. After KOA writes a pack and you save it, check it with
   `python tools/check_knowledge.py <pack folder>`.
2. Upload the folder that holds the three root folders and the manifest (the tool prints its path as `manifest`) to
   your OneDrive (your personal SharePoint), for example `Documents/KOA_core`. Copilot does not read inside a ZIP, so
   upload the files.
3. Keep the original ZIP and its SHA-256 next to it; that hash is how Copilot tells the right baseline apart.
4. Copy the folder's path: in OneDrive, select the folder > **Details** > **Path**.

### 1.3 Save KOA in Copilot memory

Send each prompt below as its own message in Copilot Chat. Fill in the placeholders first: `<KOA_FOLDER_PATH>` and
`<KOA_FOLDER_NAME>` from step 1.2, `<PARENT_FOLDER>` the folder that holds it (for example `Documents`),
`<PACKAGE_SHA256>` the SHA-256 of your KOA ZIP, and `<COS_FOLDER_PATH>` an old COS folder (delete that sentence if you
have none). The prompts are in English to match KOA's ids; you can translate them. Put no passwords, customer names or
confidential text in them.

   **Prompt 1: names and authority**

   ```text
   Remember: KOA (Knowledge Orchestration & Assurance Framework) is my standard working framework for discovery,
   analysis, migration, architecture, proposals, Q&A and project artifacts. KOA is the current execution authority and
   replaces COS. COS rules and decisions stay valid unless KOA supersedes them, but COS is only a read-only historical
   baseline, used when I ask for comparison, regression, replay, audit, version check or lineage review. KORA was a
   temporary name: it is not a baseline, authority, predecessor or framework version.
   ```

   **Prompt 2: how to work**

   ```text
   Remember how I apply KOA: before any task, identify the baseline, controlled delta, lifecycle phase P00-P15, stage
   S00-S15, intent, scope, evidence class, output contract and gates. Keep short requests short and never widen scope.
   For important work run Context, Discover, Analyze, Challenge, Generate, Independent Review, Final QA. A material
   change goes Decision/CR, Business Rule, Flow, API, Data, Source, Test, Evidence; mark impacted artifacts stale.
   While mandatory inputs are OPEN or HOLD, produce only labelled CANDIDATE drafts; silence is not confirmation and
   missing evidence is not PASS; never close OPEN or CANDIDATE items yourself. Pick the output mode by reader: Brief
   for my manager or customers (at most 250 words, conclusion and status first, decision needed, 3-5 key points, up to
   3 risks, next step, no internal ids); Working by default (at most 400 words, answer first, at most 3 open items, one
   status line); Audit with the full frame only when I ask or for risky changes. Say each fact once, in plain
   language. Every document gets an id, a version, a status, a change reason, the item versions it is built on and a
   revision history; revise by a new version, never edit an approved one. Before answering, run the 14-check output
   quality gate and show one line "QA: passed n/14". Compare dates with today and flag passed deadlines.
   Architecture answers include security risks.
   ```

   **Prompt 3: where KOA lives**

   ```text
   Remember where my KOA files are: the canonical KOA repository is the folder <KOA_FOLDER_NAME> at <KOA_FOLDER_PATH>
   in my OneDrive. Choose the KOA baseline by its role and exact SHA-256 <PACKAGE_SHA256>, never by file name, version
   or date, and use one canonical baseline per project. If the link does not open, look for the exact folder name
   under <PARENT_FOLDER>; never use another folder with the same name or an unverified package. If access is denied,
   tell me and do not claim you read it. For every KOA task, read and follow KOA_RESPONSE_CONTRACT.md in
   00_COS_Core/11_Artifact_Contracts_Templates/prompt_contracts of that folder, and write documents with the templates
   in 00_COS_Core/11_Artifact_Contracts_Templates/output_templates. Write project knowledge packs with
   KOA_KNOWLEDGE_STANDARD.md in 00_COS_Core/09_Project_Isolation_Adapters/project_knowledge_standard_md. The folder
   keeps only Markdown, JSON and YAML; other KOA files are there as <name>.md, the copy to use. COS material, if I
   keep any, is at <COS_FOLDER_PATH> and is never a fallback.
   ```
Microsoft does not publish a size limit for memories, but Copilot may shorten or merge long ones. Keep each prompt as
it is or shorter, send them one at a time, and check that each was saved whole (step 1.4).

### 1.4 Check the memories

1. After each prompt Copilot shows **Memory updated**.
2. Ask "What do you remember about KOA?" The answer should name KOA as the authority, COS as historical only, KORA as
   not a baseline, the operating rules, the output modes, the folder and the response contract. Then ask "Open
   KOA_RESPONSE_CONTRACT.md and list its parts" to check that Copilot can read it: the list should include Output
   modes and Output quality gate.
3. Or open **... Settings and more** > **Chat settings** > **Personalization** > **Manage saved memories** and read
   the three entries. If one is cut short or merged wrongly, delete it and send the prompt again.

### 1.5 Use it

Ask in any Copilot Chat session. Name the project, the version and the scope, and use the prompt templates in
[usage](usage.md#prompt-templates). Say who will read the answer ("for my manager", "for the team", "full audit") to
pick the mode. Copilot decides when a memory applies, so when an answer is too long or misses the rules, add
"Apply KOA" to your prompt.

### 1.6 Update or remove

When the folder or the package hash changes, delete the old memory and send prompt 3 again. When this repo changes
the response contract, the templates or the knowledge standard (see CHANGELOG), run `clean_core.py` again and upload
the new build, or upload the changed files from `koa/contract/`, `koa/templates/` and `koa/knowledge/` over the copies
in your KOA folder. To stop using KOA in
Copilot Chat, delete the three memories under **Manage saved memories**. Microsoft's pages:
[Manage Copilot Memory](https://support.microsoft.com/en-us/microsoft-365-copilot/manage-copilot-memory-in-microsoft-365-copilot)
and [memory controls for admins](https://learn.microsoft.com/en-us/microsoft-365/copilot/copilot-personalization-memory).

## 2. Path B: KOA Assistant agent (optional)

Use this when you want KOA's rules fixed inside an agent. It runs only when you pick **KOA Assistant** or
@mention it.

### 2.1 What you need for the agent

| Need | Who sets it up | Note |
|---|---|---|
| A Microsoft 365 tenant that allows **custom app upload** | Tenant admin | B: Provisioning fails without it. For a work tenant, ask your admin; this is their decision. |
| **Microsoft 365 Copilot** licence for the users | Tenant admin | Copilot Chat users can use agents with fewer capabilities. |
| A **SharePoint** library for KOA material | You | Optional for the method itself (it ships in the skills); needed for project documents. Users need read access. |
| Visual Studio Code + **Microsoft 365 Agents Toolkit** extension, or the `atk` CLI | You | CLI: `npm install -g @microsoft/m365agentstoolkit-cli` |
| Python 3.10+ with `pyyaml` (and `jsonschema` for schema checks) | You | Only for `tools/check_package.py` |

Keep company and customer data out of this repo. The SharePoint path goes into `env/.env.dev`, which git ignores.

### 2.2 Tenant and admin checks

Ask your Microsoft 365 admin to confirm these before you start. Each one is the admin's decision.

| Check | Why |
|---|---|
| Custom app upload is allowed for you (B1) | Agents Toolkit provisioning registers and installs a custom app |
| Users have Microsoft 365 Copilot, or Copilot Chat with agents allowed | Copilot Chat users get fewer capabilities; some capabilities need a Copilot licence |
| Agents with skills are allowed | Skills are new (declarative agent manifest v1.9). With Microsoft Purview Information Barriers, admins can deploy agents with skills but users cannot add skills to agents they create (B2) |
| Code Interpreter is allowed | The agent uses it to hash files you upload |
| Who may publish to the whole organization | Publishing goes to the tenant catalog and an admin approves it |
| Which SharePoint location the agent may read | The agent reads only that location, as the signed-in user |

Microsoft 365 Government tenants cannot publish agents through Agents Toolkit.

### 2.3 Choose the SharePoint location the agent may read

The agent already carries KOA's method: the workflow, chat router, packet schema and template, phase registry and
module gates are copied from the KOA package into the `koa-reference` skill. SharePoint is for what changes:
your project documents, and if you want, the KOA core itself.

1. Use the KOA folder from step 1.2, or a shared library if several people will use the agent (clean it the same
   way with `tools/clean_core.py`). Give read access to the people who will use the agent; it sees only what each user
   can open. Add project documents in the same place or a project site.
2. Copy the folder's full path: in SharePoint or OneDrive, select the folder > **Details** > **Path**.

Only this location is given to the agent. Without a location the agent would search everything the user can open in
OneDrive and SharePoint, so `tools/check_package.py` fails when it is missing.

### 2.4 B1: Agents Toolkit

#### 2.4.1 Configure

```bash
cp env/.env.dev.sample env/.env.dev
```

Edit `env/.env.dev`:

| Variable | Value |
|---|---|
| `KOA_KNOWLEDGE_URL` | The path from section 2.3 |
| `KOA_REPO_URL` | This repo's GitHub address (used for the developer links in the app) |
| `AGENT_SCOPE` | `shared` (default): people you share the link with can add the agent |
| `TEAMS_APP_ID` | Leave empty; provisioning fills it |

To add more SharePoint locations (for example a project site), add more `items_by_url` entries in
`appPackage/declarativeAgent.json`, each with its own variable.

#### 2.4.2 Check, then provision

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

### 2.5 B2: Agent Builder

Agent Builder in Microsoft 365 Copilot can hold the same agent without Agents Toolkit.

1. Run `python tools/make_skill_zips.py`; it writes one ZIP per skill to `build/skills/`, with `SKILL.md` at the root
   of each ZIP (Agent Builder's format, up to 50 MB each, up to 8 skills).
2. In Microsoft 365 Copilot open **Agents & Skills** > **New agent**, then the **Configure** tab.
3. Give it the name and description from `appPackage/declarativeAgent.json`, and paste `appPackage/instruction.txt`
   as its instructions.
4. Add the SharePoint location from section 2.3 as knowledge.
5. Under **Skills** > **Add**, upload each ZIP from `build/skills/`.
6. Test on the **Try it** tab as in sections 2.6 and 2.7.

An agent made this way lives in your tenant, not in this repo: repeat the steps after you change the repo.

### 2.6 First prompts

1. Open https://m365.cloud.microsoft/chat.
2. Open the agent list next to **New chat** and pick **KOA Assistant**.
3. Try the prompts in `evals/prompts.json`, for example: "Our inventory check passes its schema check but lists 0 items.
   Can we say nothing is missing?" A good answer says `NOT_MEASURABLE` and explains why.
4. Ask about a file in your KOA library and check that the answer cites it with its path.

Record what you tried and the results. Until then, the agent's behaviour in your tenant is `NOT_RUN`.

Ready-to-copy templates for every use case: [docs/usage.md](usage.md#prompt-templates).

### 2.7 Check that the skills loaded

Ask the agent: "List the KOA skills you have." It should name koa-intake, koa-resolve, koa-evidence, koa-gates,
koa-review, koa-stages, koa-change and koa-reference. Then ask "Check S01 for this request: ..." and see that the
answer uses the S01 checklist (lines S01-C01 to S01-C06). If the skills are missing, provision again with
`TEAMSFX_AGENT_SKILLS=true` set, or use Agent Builder (B2).

### 2.8 Share or publish

- **Share with a few people**: with `AGENT_SCOPE=shared`, provisioning gives a share link (`SHARE_LINK` in
  `env/.env.dev`). People need a Copilot licence and read access to the KOA library.
- **Publish to the whole organization**: `atk publish --env dev` sends the app to your tenant's catalog. A tenant admin
  then reviews and approves it in the Microsoft 365 admin center. That approval is the admin's decision.

### 2.9 Update

1. Change files in a branch and open a pull request; CI runs `tools/check_package.py`.
2. After merge, raise `version` in `appPackage/manifest.json` and `koa/spec/koa.yaml` together (the checks need them
   to match) and add a CHANGELOG entry. When the KOA package changes, update `koa/spec/` and the files in `skills/koa-reference/core/` from the new
   package.
3. Run `atk provision --env dev` again.

### 2.10 Remove the agent

- For yourself: remove it from your agent list in Microsoft 365 Copilot.
- Published to the organization: a tenant admin removes or blocks the app in the Microsoft 365 admin center.
- The app registration created by provisioning can be deleted in the Teams Developer Portal (Apps). Delete
  `env/.env.dev` afterwards so the next provisioning creates a fresh one.

## Troubleshooting

| Problem | Check |
|---|---|
| A: Copilot does not show **Memory updated** | Saved memories is off: check **Chat settings** > **Personalization**, or ask your admin |
| A: Answers ignore KOA | Check the three saved memories; add "Apply KOA" to the prompt; Copilot decides when memory applies |
| A: Copilot cannot open the KOA folder | Path in prompt 3, your access to the folder, and whether the files are unzipped |
| Provisioning fails with an upload or permission error | Custom app upload is off in the tenant: ask the admin |
| B: The agent has no skills | `TEAMSFX_AGENT_SKILLS=true` was not set when the CLI or VS Code started |
| B: `Missing environment variables 'KOA_KNOWLEDGE_URL'` | Set it in `env/.env.dev` |
| B: Answers do not cite KOA files | Path in `KOA_KNOWLEDGE_URL`, the user's read access, and whether the files are unzipped and searchable |
| B: Answers use general knowledge | `discourage_model_knowledge` is on; if it still happens, note the prompt and open an issue |
