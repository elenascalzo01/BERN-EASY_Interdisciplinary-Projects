# CDR speaker script (long version)

Deck: `PDFs/CDR_Team_E_v1.pdf` (10 slides). CDR on 21/12/2026. Time limit: 8 minutes.

This is the long version, meant to be cut down. Each slide has:

- **Say**: the text to speak, in full.
- **Requirement reminders**: what each requirement on the slide actually says (from SysReq v2,
  frozen at SRR on 23/11), so you can explain it if asked.
- **Discarded options** (slides 6 to 8): for every option you did not choose, which criteria it meets
  and which it fails, and why.
- **If asked**: likely questions and short answers.

At the end there is a one-page requirements cheat sheet and a rough time budget for the 8-minute cut.

> Note on the score bars (slides 6 to 8): the slide shows a score for each option (for example 3/4)
> but does not say *which* criterion a discarded option fails. The mapping below is the most
> defensible reading, taken from the trade-offs we showed at the PDR. If whoever drew the slides
> meant a different criterion, align the script with them before Monday.

---

## Slide 1: Title

**Say**

> Good morning. We are Team E, and this is the Critical Design Review of BERN-EASY, an AI assistant
> for the Bernese GNSS Software. The team is Elena Scalzo, Maryam Zamani, Ji Yu, Mengjiao Han and
> Qingying Fan, and our tutors are Professor Piras and Professor Di Pietra.
>
> As required, we declare our use of AI: Claude Sonnet 5.5 drafted the slide layout, and the team
> revised the content.
>
> At the PDR, on 30 November, we presented a preliminary architecture with some open choices. Today
> we present the final design: every open choice is now closed, and we show how each choice traces
> back to the requirements we froze at the SRR.

**If asked**

- *What exactly did the AI do?* It proposed the layout and the visual style of the slides. The
  content, the decisions and the numbers are ours and were checked by the team.

---

## Slide 2: Final design overview

**Say**

> The presentation has three parts.
>
> First, the design baseline. The requirements were frozen at the SRR: 7 user requirements, 10
> functional requirements and 11 technical requirements. They have not changed since. The design is
> split into seven blocks, B1 to B7, the same seven we showed at the PDR.
>
> Second, the final design. The key idea is that the deterministic parts, meaning the rules and the
> templates, do the real work: they decide whether the input is valid and they produce the Bernese
> files. The AI proposes and automates: it turns the user's message into parameters and explains the
> findings, but it never decides pass or fail. Everything is deployed with Docker.
>
> Third, verification. We will check the system in three ways: test campaigns with seeded errors,
> where we deliberately break files and check that the rules catch them; comparison of the
> generated configuration with an expert configuration prepared by hand; and question sets for the
> AI assistant, to measure how well it finds the right part of the manual and extracts parameters.
>
> The goal of the whole system, shown at the bottom, is to help with Bernese campaign set-up and with
> the analysis of the logs after a run.

**Background for you (not necessarily to say)**

- The three verification methods map to the three KPIs fixed at SRR and shown at PDR:
  - **Errors caught > 80 %**: seeded errors in test campaigns, count how many B5 flags before BPE
    starts. WP3 has built 20 seeded errors (E01 to E20), which is the minimum we set (≥ 20).
  - **Configuration accuracy > 90 %**: generated PCF, STA and panel values compared field by field
    with an expert reference on 3 campaigns. This is also FREQ_09.
  - **Setup time −50 %**: same campaign set up by hand and with BERN-EASY on 3 campaigns, median
    must be ≤ 50 % of manual.
  - The question sets are T2.2's gold sets: 31 retrieval questions (5 of them unanswerable on
    purpose) and 24 extraction messages.
- "Post-run log analysis" is UREQ_07 / FREQ_08, which the SysReq marks as **optional, if in scope**.
  If the professor asks, say it is designed for (B7 reads logs, B3 explains them) but it is the
  optional part.

**If asked**

- *Why does the AI not decide pass/fail?* Because a language model can be wrong or inconsistent, and a
  wrong "pass" would send bad data into Bernese. The rule engine is deterministic and tested with
  pytest (TREQ_06), so the same input always gives the same result. This is also UREQ_04: the user
  must be able to tell rule-verified results from AI suggestions.

---

## Slide 3: System architecture

**Say**

> This is the final architecture. Compared with the PDR, the structure is the same; what changed is
> that the open choices, marked with question marks at the PDR, are now closed.
>
> The user only needs a web browser, nothing to install. They talk to **B1, the web interface**,
> built with Streamlit: there is a chat, a file upload, a task page that shows progress, and the
> validation report.
>
> B1 talks only to **B2, the backend and orchestrator**, built with FastAPI. B2 is the only block
> that calls the others. It keeps the state of each task, handles retries, and exposes a REST API.
> It stores everything in an application database and in a per-task workspace folder.
>
> Below B2 there are five blocks, colour-coded.
>
> In pink, the LLM layer: **B3, the AI assistant**. B2 calls it to turn the user's text into
> parameters and to explain findings. It uses the Claude API and a ChromaDB vector database that
> contains the Bernese documentation.
>
> In green, the deterministic core. **B4, data and RINEX**, checks, decompresses and renames the
> observation files and downloads the products: orbits, clocks, Earth rotation parameters and biases
> from CODE, IGS and CDDIS. **B5, the rule engine**, runs the deterministic checks from the rule
> catalogue. **B6, the configuration generator**, builds the Bernese campaign tree and the PCF, STA,
> ABB and panel files from templates. The rule catalogue and the template library are versioned in
> Git and tested with pytest.
>
> In blue, the integration with Bernese: **B7, the Bernese hand-off**, writes the files into the
> Bernese campaign, starts the BPE, reads the logs, and if Bernese is not available it gives the user
> a ZIP package instead.

**Requirement reminders**

| Block | Main requirements | What they say, in short |
|---|---|---|
| B1 | UREQ_01 to UREQ_04, TREQ_04 | Chat in natural language with follow-up questions; step-by-step guidance; summary of input problems before running; each finding shows file, severity, action and whether it is rule or AI. Streamlit + FastAPI web app, standard browsers, restricted access, files kept separate per user. |
| B2 | FREQ_10, TREQ_03, TREQ_04 | After confirmation, run the steps and show progress; on a blocking issue pause the dependent steps and let the user retry them. Relational DB (SQLite prototype, PostgreSQL deployment). |
| B3 | FREQ_01, FREQ_06, FREQ_08, TREQ_01, TREQ_02 | Extract stations, period, constellations, sampling, strategy and ask for what is missing; explain using Bernese docs and show the source, or say the docs do not cover it; optional log analysis. Commercial LLM via API with JSON output and tool calling, key in environment variables; vector DB with source and version on every chunk. |
| B4 | FREQ_02, FREQ_03, TREQ_05, TREQ_10 | Accept uploads or download from authorised sources, keep originals, list received/missing files; read compressed and uncompressed RINEX and check they match stations and dates, record what could not be checked. georinex, Hatanaka decompression; HTTPS/SFTP to CODE, IGS, CDDIS with timeouts and logs. |
| B5 | FREQ_03, FREQ_05, TREQ_06 | Show check results including checks not completed, separate blocking / warning / info, say what to do next. Deterministic Python module, separate from the LLM, pytest suite. |
| B6 | FREQ_04, FREQ_09 | Organise files into a Bernese campaign, generate configuration from templates, never overwrite without confirmation; support test scenarios and export for comparison with a manual reference. |
| B7 | FREQ_07, FREQ_08, UREQ_05, UREQ_06, TREQ_08 | Download package once checks pass; start Bernese only after the user confirms; write to the campaign directory, start BPE, report status from the real logs, ZIP as fallback. Interface through BPE command-line scripts. |

**If asked**

- *Why must B2 be the only orchestrator?* So that every result goes back to one place and is stored
  in the task record. That is what lets us pause and retry from the exact step that failed (FREQ_10)
  instead of restarting everything. If modules called each other, nobody would know where the task
  stopped.
- *How do the blocks exchange data?* Through typed objects defined with Pydantic in T2.1
  (`TaskRequest`, `ProcessingRequest`, `FileInventory`, `ValidationReport`, `CampaignPackage`,
  `JobStatus`, `Explanation`, `ModuleError`), each with a JSON Schema. Unknown fields are rejected.

---

## Slide 4: B2 orchestrates the workflow

**Say**

> This slide shows how a task flows through the system. B2 is in the centre; the numbers show the
> order of the steps and the state the task is in after each step.
>
> **Step 1, Describe.** The user describes the goal in the chat, in B1, for example "process MEDI on
> 26 February 2026, GPS plus Galileo, 30-second sampling". B3 extracts the request: stations, period,
> constellations, sampling and strategy. If something is missing, the assistant asks. The task is in
> **DRAFT** until the request is complete and the user confirms it; then it becomes **CONFIRMED**.
>
> **Step 2, Prepare.** B4 collects the files: uploaded RINEX, plus orbits, clocks, ERP and biases
> downloaded from the product servers. It decompresses and renames them and builds an inventory of
> what is ready and what is missing. State: **PREPARED**.
>
> **Step 3, Validate.** B5 runs the rule catalogue on the files and the request. State:
> **VALIDATED**, but only if there is no blocking finding.
>
> **Step 4, Generate.** B6 creates the campaign tree and the configuration files. State:
> **GENERATED**.
>
> **Step 5, Hand-off.** After the user confirms, B7 writes the campaign to Bernese and starts the
> BPE. State: **RUNNING**, then **DONE** when the BPE finishes or the ZIP is delivered.
>
> **Step 6, Explain.** At any time, B3 can explain a finding or a BPE error, citing the Bernese
> documentation.
>
> Two important rules. On the left: **any step can fail**. Then the task goes to FAILED, the log is
> kept, and the user can rerun from that step, not from the beginning. On the right: **there are two
> kinds of findings**, rule checks and AI suggestions, and **only the rules decide pass or fail**.

**Requirement reminders**

- **FREQ_10, Workflow automation and retry**: after confirmation, run the supported steps and show
  progress; if a blocking issue occurs, pause the dependent steps and let the user retry the affected
  steps after fixing it. This is the FAILED box.
- **UREQ_04, Transparent findings**: every issue shows the affected file or setting, its severity, a
  recommended action, and whether it is rule-verified or an AI suggestion. This is the "two kinds of
  findings" box.
- **FREQ_01 / UREQ_01**: extraction and follow-up questions in step 1.
- **FREQ_07 / UREQ_06**: Bernese is started only after the user confirms (step 5).

**Background for you**

- These rules are enforced by the schema, not just by convention (T2.1): an `ai_suggestion` finding
  cannot have a rule ID and **cannot be blocking**; `can_continue` is false while any blocking
  finding has failed; a task can only resume at the step where it failed, never skipping ahead.
- Two confirmations by the user: confirming the request (DRAFT → CONFIRMED) and confirming the run
  (before RUNNING). This protects against a wrong extraction (risk R3) and against starting Bernese
  by accident.

**If asked**

- *What happens if the AI extracts the wrong station?* The user sees the extracted request and must
  confirm it; Pydantic rejects invalid values; and the rule engine checks the files independently of
  the AI.
- *Can the user skip a warning?* Yes; warnings are shown and the user can continue. Only blocking
  findings stop the flow.

---

## Slide 5: Error handling

**Say**

> For every type of error we defined a response, and each one traces back to requirements.
>
> **Request incomplete or ambiguous**: B2 asks the user and the task stays in DRAFT. This is UREQ_01
> and FREQ_01: the chatbot must ask for missing information.
>
> **Missing or corrupt RINEX file**: the file is flagged and the user can re-upload it or drop that
> station. This covers UREQ_03, the input summary before running; FREQ_02, the list of received and
> missing files; FREQ_03, recording unreadable files; and FREQ_05, reporting it on the task page.
>
> **Blocking rule violation**: we stop before B6, so no configuration is generated from bad input,
> and we show the finding with an explanation. That is UREQ_04 and FREQ_05 for how the finding is
> shown, and FREQ_10 for pausing the dependent steps.
>
> **Warning**: shown to the user, who can decide to continue. FREQ_05 requires us to separate
> blocking errors, warnings and informational findings.
>
> **Template render error**: the task goes to FAILED and no partial package is delivered. A half
> written campaign would be worse than none. This follows FREQ_04, files must match the confirmed
> stations and point to the correct files, and FREQ_07, the package is offered only once checks pass.
>
> **BPE step error**: FAILED at that BPE step, with the log excerpt and an explanation. That is
> UREQ_06, status from the actual logs; UREQ_07 and FREQ_08, the optional log explanation; and
> FREQ_10, retry from that step.
>
> **Claude API down or timeout**: B2 retries a few times; if it still fails, the user fills the
> fields by hand. The rule checks still run, because they do not depend on the AI. This is why
> TREQ_06 requires the rule engine to be separate from the LLM.

**Requirement reminders (everything on the slide)**

| ID | Says |
|---|---|
| UREQ_01 | User describes the goal in natural language; the chatbot asks follow-up questions for missing information. |
| UREQ_03 | Before running Bernese, user gets a summary of missing, unreadable, inconsistent or incompatible input data. |
| UREQ_04 | Each issue shows affected file/setting, severity, recommended action; rule results distinguishable from AI suggestions. |
| UREQ_06 | Once checks pass, write the campaign to the Bernese directory, start BPE after confirmation, report status from the real logs; ZIP if no Bernese. |
| UREQ_07 | (Optional) Explanation of Bernese log errors and suggested corrections. |
| FREQ_01 | Chatbot extracts stations, period, constellations, sampling, strategy; asks for missing info; passes confirmed details on. |
| FREQ_02 | Accept uploads or download from authorised sources; keep originals; list received / missing / inaccessible files. |
| FREQ_03 | Read compressed and uncompressed RINEX; check stations, dates, workflow; record unreadable files and checks not completed. |
| FREQ_04 | Organise files in a campaign, generate config from templates, check they match stations and sessions; no overwrite without confirmation. |
| FREQ_05 | Show file list and check results (including checks not completed); blocking / warning / info; what to do next and whether to continue. |
| FREQ_07 | Package download once checks pass; if direct execution is supported, start Bernese only after confirmation. |
| FREQ_08 | (Optional) Analyse logs of a real run, explain errors, suggest fixes, check expected outputs. |
| FREQ_10 | Run steps after confirmation, show progress, pause dependent steps on a blocking issue, allow retry. |
| TREQ_01 | Commercial LLM through an API, JSON output and tool calling, keys in environment variables. |
| TREQ_06 | Validation is a deterministic Python module, separate from the LLM, with a pytest suite. |

**If asked**

- *Is a "check that could not be run" treated as passed?* No. `not_checked` is a separate result from
  `passed` (FREQ_03 and FREQ_05 both require us to report checks we could not complete).
- *What happens to temporary files on failure?* The task folder is kept for diagnosis; on success
  intermediate files are deleted, and the folder is cleaned some days after DONE (shown at PDR).
- *How many rules are there?* The WP3 catalogue (draft v0.2) has 25 rules; 20 are tested by the
  seeded errors E01 to E20, the other 5 have no seeded error yet. (Earlier documents said 21; 25 is
  the current number.)

---

## Slide 6: Design decisions, Bernese side

### Decision 1: Bernese runs on a NUC, reached over SSH

**Say**

> The first decision is where Bernese runs. We chose to run it on a NUC, a small dedicated computer,
> and our backend reaches it over SSH. At the PDR we proposed running Bernese on the same host as the
> application; we changed this after discussing it with our tutor, for logistic reasons: the NUC
> holds the licensed installation and is available to us, while the department server is not.
>
> The option meets all four criteria: TREQ_07, a licensed Bernese installation; TREQ_08, we drive
> Bernese through the BPE command line and read its logs; TREQ_11, the deployment rule for where
> Bernese runs; and UREQ_06, writing the campaign and starting the BPE.
>
> Running on the same machine as the app also scores 4 out of 4, so on requirements it is a tie. We
> chose the NUC for practical reasons. A separate container scores 3 out of 4, because it depends on
> the licence allowing Bernese to be containerised.

**Requirement reminders**

- **TREQ_07, Bernese environment**: needs a *licensed* installation of Bernese 5.4 on Linux, Windows
  or macOS, with a Fortran compiler (gfortran) and Perl for the BPE, *provided by the department*.
- **TREQ_08, Bernese integration**: the backend interfaces with Bernese through scripts that call the
  BPE command line, write to the campaign directory (`$P`) and read log and output files.
- **TREQ_11, Containerisation**: the web app, PostgreSQL and the vector DB run in Docker Compose;
  *Bernese runs on the host or in a separate container, depending on licence conditions*.
- **UREQ_06, Bernese hand-off and execution**: once checks pass, write the campaign to the Bernese
  directory, start BPE after confirmation, report status from the actual logs; ZIP if no Bernese.

**Discarded options**

| Option | Score | Meets | Fails | Why |
|---|---|---|---|---|
| **Same machine as the app** (the PDR proposal "On the host") | 4/4 | TREQ_07, TREQ_08, TREQ_11, UREQ_06 | none | Equal on requirements. Not chosen for logistics: it needs the app and the licensed Bernese on one machine, and our containers would need direct access to the host's Bernese folders. The NUC is the machine we actually have, agreed with the tutor. |
| **Separate container** (Bernese, gfortran and Perl in their own Docker container) | 3/4 | TREQ_08 (BPE scripts run inside the container), TREQ_11 (it is one of the two layouts TREQ_11 allows), UREQ_06 | **TREQ_07, licence** | TREQ_07 needs a licensed installation, and TREQ_11 allows a container only "depending on licence conditions". We have no confirmation that the Bernese licence allows packaging it in a container image, so we cannot count on it. Its advantages (reproducible, easy to move) do not outweigh that. |

**If asked**

- *What do you lose with SSH?* Network, credentials and file sync between the app and the NUC (this
  was the minus we listed at PDR). B7 copies the campaign over SSH/SFTP and reads the logs back the
  same way; the SSH key is kept in environment variables, like the API key.
- *Why does "TREQ_11 remote" count for the NUC?* TREQ_11 lets Bernese run on its own host rather than
  in our Docker Compose stack; the NUC is that host, and only the web app, database and vector DB are
  containerised.
- *Has a BPE run actually been done?* Answer honestly with the current status. (The PDR mitigation for
  risks R1/R2 was to run one example campaign from a BPE script before CDR. In the repository, the
  WP4 hand-off was tested in simulation and T4.3 has not started; check with Qingying what is true on
  the day.)

### Decision 2: Templates built from the Bernese example PCFs

**Say**

> The second decision is where the configuration templates come from. We build them from the
> example PCFs that ship with Bernese, such as RNX2SNX and PPP: we turn them into Jinja2 templates
> where only the variables, sessions and stations change.
>
> The reason is that these examples are already validated by AIUB, the institute in Bern that
> develops Bernese. Writing templates from scratch risks drifting away from Bernese defaults, and
> templating only the variables gives the user too few options.
>
> This option meets all five criteria: FREQ_04, configuration generated from templates; FREQ_09,
> predefined test scenarios that we can compare with a manual reference; TREQ_05, Jinja2 templates;
> UREQ_01, the user can set the options they describe in the chat; and our KPI of more than 90 %
> configuration accuracy, because we start from a configuration that is already correct.

**Requirement reminders**

- **FREQ_04, Campaign setup and configuration generation**: organise files into a Bernese campaign,
  generate config files from templates, check they match the confirmed stations and sessions and
  point to the right files; no overwrite without confirmation.
- **FREQ_09, Scenario testing support**: support predefined test scenarios and export the generated
  configuration so it can be compared with a manually prepared reference.
- **TREQ_05, Processing libraries**: Pydantic for the parameter schema, Jinja2 for configuration
  templates, georinex for RINEX, Hatanaka decompression.
- **UREQ_01, Chatbot interaction**: the user describes stations, period, constellations, sampling and
  *strategy*; the system must be able to act on these choices.
- **KPI, configuration accuracy > 90 %**: generated PCF, STA and panel values compared field by field
  with an expert reference on 3 campaigns.

**Discarded options**

| Option | Score | Meets | Fails | Why |
|---|---|---|---|---|
| **From scratch** (we write every PCF and panel template ourselves) | 4/5 | FREQ_04, FREQ_09, TREQ_05, UREQ_01 (full control, any strategy) | **KPI accuracy > 90 %** | Every default we write by hand is a chance to differ from what Bernese expects. The expert reference will be based on Bernese's own settings, so drift directly lowers the field-by-field accuracy. It is also a much bigger effort to build and maintain. |
| **Variables only** (standard PCFs kept unchanged, templates only for PCF variables and the station files STA, ABB, CRD) | 4/5 | FREQ_04, FREQ_09, TREQ_05, KPI (lowest risk, closest to Bernese) | **UREQ_01, user options** | The user can only change a few variables. Choices the user describes in the chat, such as the strategy, could not be applied without editing the PCF by hand, so the chatbot would collect options it cannot act on. |

**If asked**

- *What is the downside of your choice?* We are limited to the strategies Bernese ships as examples.
  For a prototype that is acceptable; the list of supported strategies comes from T4.2 (for now the
  backend accepts only `baseline_daily`).
- *How will you measure the 90 %?* Same inputs, generated configuration exported (FREQ_09), compared
  field by field with an expert-prepared configuration, on 3 campaigns.

---

## Slide 7: Design decisions, AI side

### Decision 3: The LLM is called directly, with tool calling

**Say**

> On the AI side, the first decision is how we call the language model. We call the Claude API
> directly, with tool calling: the model fills a structured form, its JSON output is checked by
> Pydantic before we use it, and if it is invalid we retry once. We chose this for control: we write
> the prompts, the tools, the conversation memory and the retries ourselves, and B2 stays in charge
> of the workflow.
>
> It meets all four criteria: TREQ_01, a commercial LLM with tool calling; FREQ_01, extraction of
> the request with follow-up questions; TREQ_05, Pydantic for the parameter schema; and FREQ_10,
> because retries stay in B2.
>
> An agent framework, such as LangGraph or LlamaIndex, scores 3 out of 4, and so does a single call
> per step.

**Requirement reminders**

- **TREQ_01, LLM service**: commercial LLM through an API (such as the Claude API), with structured
  JSON output and tool/function calling; API keys in environment variables, not in the code.
- **FREQ_01, AI chatbot and request interpretation**: extract stations, observation period,
  constellations, sampling interval and strategy from the message; ask for missing information; pass
  the confirmed details on.
- **TREQ_05**: Pydantic for the parameter schema (also Jinja2, georinex, Hatanaka).
- **FREQ_10**: run steps, show progress, pause and retry the affected steps. Here: B2 controls retries.

**Discarded options**

| Option | Score | Meets | Fails | Why |
|---|---|---|---|---|
| **Agent framework** (LangGraph or LlamaIndex manage the agent loop and the conversation memory) | 3/4 | TREQ_01 (it runs on top of the same API), FREQ_01, TREQ_05 (it can output Pydantic models) | **FREQ_10, retries in B2** | The framework runs its own loop and decides the next step, so control leaves B2. Our design needs B2 to be the only orchestrator so that it can pause and retry from the exact step (FREQ_10). It also adds a layer of fast-changing APIs that is harder to debug and test. |
| **One call per step** (one structured call for extraction, one per explanation, no conversation) | 3/4 | TREQ_01, TREQ_05, FREQ_10 (most predictable, B2 decides everything) | **FREQ_01, extraction with follow-up** | Without conversation memory, every message is treated alone. FREQ_01 (and UREQ_01) require asking for missing information and combining the answer with what the user said before; a single isolated call makes those follow-up questions unnatural. Our extractor instead merges each new answer into the earlier draft. |

**If asked**

- *Has it been tested with the real API?* Not yet: we have no API key in the project environment.
  The extraction gold set (24 messages, including refusals to guess, an injected instruction, German,
  multi-turn) and the scoring harness are ready and tested with stand-ins; real accuracy will be
  measured as soon as we have a key. This is one of our questions to the tutors.
- *Which model?* Two tiers: a small model for extraction and a larger one for explanations, chosen
  on measured accuracy and cost (PDR decision). The model IDs are set by environment variables.
- *What if the model invents a value?* The harness measures a "false fill rate"; the schema rejects
  unknown fields; and the user confirms the request before anything runs.

### Decision 4: The manual is searched by keyword and by meaning

**Say**

> The second AI decision is how the assistant searches the Bernese documentation. We split the
> manual into section-aware chunks, so a chunk never cuts a section in half, and each chunk keeps its
> source: document, version, section and page. Then we search in two ways at once: by keyword, with
> BM25, and by meaning, with vector search in ChromaDB, and we merge the two rankings.
>
> This meets all three criteria: TREQ_02, a vector database with the source stored on every chunk;
> FREQ_06, the answer shows its source; and FREQ_06 again for exact names: keyword search finds
> program names like GPSEST or ORBGEN exactly, which pure meaning-based search often misses.
>
> Section-aware chunks alone score 2 out of 3, and fixed-size chunks score 1 out of 3.

**Requirement reminders**

- **TREQ_02, Knowledge base (RAG)**: a vector database (such as ChromaDB) and an embedding model
  index the Bernese 5.4 manual and documentation, storing the *source document and version for each
  chunk*.
- **FREQ_06, Guidance based on Bernese documentation**: use the documentation to explain why a file
  or setting is needed and how to fix an issue; *show the source used*; *say when the documentation
  does not answer the question*.

**Discarded options**

| Option | Score | Meets | Fails | Why |
|---|---|---|---|---|
| **Section-aware only** (split by chapter / program / panel, search by meaning only) | 2/3 | TREQ_02, FREQ_06 sources (each chunk belongs to one section, so the citation is precise) | **FREQ_06, exact names** | Embeddings capture the topic, not exact strings. A question about ORBGEN can return a chunk about a related program. Keyword search fixes this, so we added it on top. |
| **Fixed-size chunks** (split every N tokens, pure semantic search; the SRR baseline) | 1/3 | TREQ_02 | **FREQ_06 sources, FREQ_06 exact names** | A chunk can start in one section and end in another, so the answer cannot be cited to one section reliably. And it has the same exact-name problem as above. |

**If asked**

- *What did you change since the PDR?* At PDR, "section-aware" and "hybrid" were two separate
  options. In the final design we combine them: section-aware chunks, searched in a hybrid way.
- *Which documents are in the knowledge base?* The Bernese 5.4 tutorial "Terminal Session" (150
  pages, about 235 chunks in 54 sections) and the Bernese 5.2 reference manual (858 pages, about 2250
  chunks). There is no 5.4 manual available to us, so 5.2 citations are labelled with their version
  and treated as background.
- *How good is the search?* Keyword-only baseline on 31 questions: the right section is first 61 % of
  the time, in the top 3 81 %, in the top 5 84 %; all 5 unanswerable questions are correctly
  refused. The hybrid version with ChromaDB has not been measured on the gold set yet.
- *What if the docs do not cover the question?* A gate checks if any passage is relevant enough; if
  not, the model is not called and the assistant says the documentation does not cover it. An
  answer without a citation is downgraded.

---

## Slide 8: Design decisions, other blocks

### Decision 5: Products downloaded on demand, then cached

**Say**

> For the GNSS products, meaning orbits, clocks, Earth rotation parameters and biases, we download
> them on demand, only for the days a task needs, and keep them in a local cache so that a second task
> on the same days does not download them again. We do not keep a daily mirror of the servers: that
> would need to be maintained and would use a lot of server storage.
>
> This meets FREQ_02, file acquisition from authorised sources; TREQ_10, connection to CODE and IGS;
> and TREQ_09, our disk budget.

**Requirement reminders**

- **FREQ_02, File acquisition**: accept uploaded files or retrieve them from authorised sources,
  store them in the session workspace, keep the originals, list received / missing / inaccessible
  files.
- **TREQ_10, External data access**: HTTPS/SFTP to CODE/AIUB (orbits, clocks, biases), IGS data
  centres and CDDIS (NASA Earthdata account), with timeout handling and structured logs.
- **TREQ_09, Server hardware**: at least 4 CPU cores, 16 GB RAM and **100 GB of storage for
  campaigns and GNSS products**.

**Discarded option**

| Option | Score | Meets | Fails | Why |
|---|---|---|---|---|
| **Daily local mirror** (download every day's products in advance) | 2/3 | FREQ_02, TREQ_10 | **TREQ_09, disk budget** | Products for every day would fill the 100 GB, which must also hold the campaigns, mostly with days nobody asks for. It also needs a scheduled job to keep running and to be maintained. |

### Decision 6: Header check on every file, full parsing only for gaps

**Say**

> For RINEX checks, we read the header of every file, which is fast, and we parse the full
> observation data only when we need it: to find data gaps and to check the real sampling interval.
>
> This meets FREQ_03 for the header checks, FREQ_03 for gaps and sampling, and TREQ_09 for runtime on
> our hardware.

**Requirement reminders**

- **FREQ_03, RINEX reading and input validation**: read compressed and uncompressed RINEX, check
  that the files match the requested stations, dates and workflow, record unreadable files, missing
  supporting files and checks not completed.
- **TREQ_09**: the server has 4 cores and 16 GB of RAM; checks must run within that.

**Discarded options**

| Option | Score | Meets | Fails | Why |
|---|---|---|---|---|
| **Header only** | 2/3 | FREQ_03 header checks, TREQ_09 runtime | **FREQ_03 gaps and sampling** | Several of our seeded errors are only visible in the data, not in the header: a 3-hour gap (E09), a header interval of 1 s while data is 30 s (E06), only 12 hours of data (E17), a header with no epochs (E18), a truncated file (E01). A header-only check would miss them and lower the "errors caught > 80 %" KPI. |
| **Parse every file** (full epoch parsing for all files) | 2/3 | FREQ_03 header checks, FREQ_03 gaps and sampling | **TREQ_09 runtime** | A 24-hour, 30-second, multi-constellation file is large; parsing every epoch of every station for every task is slow and memory-heavy on a 4-core, 16 GB machine, and most checks do not need it. |

### Decision 7: Long runs are background tasks with status polling

**Say**

> Finally, long steps, especially Bernese runs that can take a long time, run as background tasks.
> The interface polls the task status and shows progress, and the user can keep using it. If we used
> synchronous requests, the interface would be blocked until the Bernese run finished.
>
> This meets FREQ_10 for progress, FREQ_10 for pause and retry, and TREQ_04 for a responsive web
> application.

**Requirement reminders**

- **FREQ_10, Workflow automation and retry**: carry out the steps, **show their progress**, pause on
  a blocking issue, let the user retry.
- **TREQ_04, Application architecture**: client-server web app, FastAPI backend with REST API,
  Streamlit frontend in standard browsers, restricted access, per-user files.

**Discarded option**

| Option | Score | Meets | Fails | Why |
|---|---|---|---|---|
| **Synchronous requests** (the browser waits for each step to finish) | 2/3 | FREQ_10 pause and retry (a failed request can be sent again) | **TREQ_04, responsive** (and, during a long run, progress) | One request that lasts as long as a BPE run blocks the Streamlit page and can hit the HTTP timeout. The user sees nothing until it ends. Progress can only be shown between steps, not during the Bernese run. |

**If asked**

- *How does polling work?* B1 calls `GET /tasks/{id}` every few seconds; B2 returns the stored task
  record with its state and the current BPE step.
- *Why not a task queue like Celery?* For a prototype with few users, FastAPI background tasks are
  enough and add no extra service; the REST interface would not change if we switched later.

---

## Slide 9: Gantt chart, week level

**Say**

> This is our plan at week level, from the kick-off on 19 October to the final review on 22 March.
> There are five work packages.
>
> **WP1, requirements and validation**, led by Ji: requirements were defined and frozen at the SRR;
> the test plan and the module and end-to-end validation come in the second half.
>
> **WP2, AI assistant and interface**, led by Elena: the architecture and JSON schema (T2.1) are
> done; the LLM/RAG assistant (T2.2) and the Streamlit interface (T2.3) started before the CDR and
> continue in January; the validation report view (T2.4) follows.
>
> **WP3, data set-up and QC**, led by Maryam: test data, conversion and the rule catalogue are done
> for the CDR; the automated QC checks (T3.4) are implemented in January and February.
>
> **WP4, Bernese configuration and interoperability**, led by Qingying: the study of the Bernese
> formats and workflow and the PCF catalogue and templates are done; configuration generation and the
> Bernese hand-off (T4.3) are the main work from January.
>
> **WP5, integration, DevOps and management**, led by Mengjiao: CI and Docker deployment started
> before the CDR, with integration tests in February, and project management running throughout.
>
> We are now at week 10, the CDR. The grey band is the Christmas holidays and the yellow band is the
> exam session, where we planned less work. The next milestones are the Test Readiness Review on
> 1 March and the Final Review on 22 March, with tutor meetings on 22 February and 15 March.

**Background for you**

- Milestones: KO 19/10, SRR 16/11, PDR 30/11, CDR 21/12, TRR 01/03, FR 22/03. Tutor meetings:
  09/11, 23/11, 14/12, 22/02, 15/03.
- What actually exists in the repo today: T2.1 schema and decisions D1 to D5; T2.2 assistant with 31
  passing tests, retrieval measured (keyword only), extraction not measured (no API key); T2.3
  Streamlit app with Dockerfile; WP3 data for DOY 057 and 060, 4 stations, CODE final products, 20
  seeded errors, 25-rule catalogue; WP4 T4.1 and T4.2 drafts; T4.3 not started; T5.2 Docker Compose
  and GitHub Actions CI skeleton.

**If asked**

- *Why does T1.2 (test plan) start after T1.3 (module tests)?* Be ready for this: on the chart, T1.3
  starts in week 13 and T1.2 in week 18. Module tests can start from the KPIs and seeded errors
  already defined at SRR/PDR; T1.2 formalises the end-to-end scenarios before the TRR. If this is not
  the intended reading, fix the chart.
- *What is the biggest schedule risk?* Bernese access (risks R1 and R2) and the API key: T4.3 and the
  real extraction measurements depend on them. The ZIP fallback keeps the product usable without
  BPE.

---

## Slide 10: Thank you

**Say**

> To summarise: the architecture is final, every open choice from the PDR is closed and traced to the
> frozen requirements, the deterministic core decides and the AI assists, and we have a verification
> plan for each KPI. Thank you; we are happy to take your questions.

---

## Requirements cheat sheet (SysReq v2, frozen at SRR)

### User requirements

| ID | Name | In one line |
|---|---|---|
| UREQ_01 | Chatbot interaction | User describes stations, period, constellations, sampling, strategy in natural language; chatbot asks for what is missing. |
| UREQ_02 | Guided workflow | New users guided step by step, options explained in plain language. |
| UREQ_03 | Input review | Before running Bernese, a summary of missing, unreadable, inconsistent or incompatible inputs. |
| UREQ_04 | Transparent findings | Each issue: file/setting, severity, recommended action; rule results vs AI suggestions distinguishable. |
| UREQ_05 | Campaign setup in Bernese | Verified campaign set up directly in Bernese; user confirms, starts processing, follows status; ZIP fallback. |
| UREQ_06 | Bernese hand-off and execution | After checks pass: write campaign to Bernese directory, start BPE on confirmation, status from real logs; ZIP if no Bernese. |
| UREQ_07 | Error support (optional) | Explanation of Bernese log errors and suggested corrections. |

### Functional requirements

| ID | Name | In one line |
|---|---|---|
| FREQ_01 | AI chatbot and request interpretation | Extract stations, period, constellations, sampling, strategy; ask for missing info; pass on confirmed details. |
| FREQ_02 | File acquisition | Uploads or downloads from authorised sources; originals kept; list of received / missing / inaccessible files. |
| FREQ_03 | RINEX reading and input validation | Read compressed and uncompressed RINEX; match stations, dates, workflow; record unreadable files and checks not done. |
| FREQ_04 | Campaign setup and config generation | Campaign from selected files; config from templates matching stations and sessions; no overwrite without confirmation. |
| FREQ_05 | Validation results and issue reporting | File list and results on the task page; blocking / warning / info; affected item; next step; can it continue. |
| FREQ_06 | Guidance from Bernese documentation | Explain using the docs, show the source, say when the docs do not answer. |
| FREQ_07 | Package download and optional execution | Download campaign, inputs, configs, report once checks pass; start Bernese only after confirmation. |
| FREQ_08 | Optional log and output analysis | Analyse real BPE logs, explain errors, suggest fixes, check expected outputs. |
| FREQ_09 | Scenario testing support | Predefined test scenarios; export generated config to compare with a manual reference. |
| FREQ_10 | Workflow automation and retry | Run steps after confirmation, show progress, pause dependent steps on blocking issue, retry affected steps. |

### Technical requirements

| ID | Name | In one line |
|---|---|---|
| TREQ_01 | LLM service | Commercial LLM via API, JSON output and tool calling, API keys in environment variables. |
| TREQ_02 | Knowledge base (RAG) | Vector DB (ChromaDB) + embedding model over the Bernese docs, source and version on every chunk. |
| TREQ_03 | Application database | SQLite (prototype) / PostgreSQL (deployment) for sessions, parameters, results, file metadata. |
| TREQ_04 | Application architecture | Python 3.11+, FastAPI REST backend, Streamlit frontend, standard browsers, restricted access, per-user files. |
| TREQ_05 | Processing libraries | Pydantic schema, Jinja2 templates, georinex (RINEX 2/3/4), Hatanaka decompression. |
| TREQ_06 | Rule engine | Deterministic Python module, separate from the LLM, rule catalogue, pytest suite. |
| TREQ_07 | Bernese environment | Licensed Bernese 5.4 on Linux/Windows/macOS, gfortran and Perl, provided by the department. |
| TREQ_08 | Bernese integration | Scripts calling the BPE command line, writing to `$P`, reading logs and outputs. |
| TREQ_09 | Server hardware | Linux/Windows/macOS with Docker, ≥ 4 cores, 16 GB RAM, 100 GB storage. |
| TREQ_10 | External data access | HTTPS/SFTP to CODE/AIUB, IGS, CDDIS, with timeouts and structured logs. |
| TREQ_11 | Containerisation | Web app, PostgreSQL and vector DB in Docker Compose; Bernese on the host or a separate container, depending on licence. |

### KPIs (set at SRR, measured as shown at PDR)

| KPI | Target | Test |
|---|---|---|
| Setup time | −50 % | 3 campaigns, median time with BERN-EASY ≤ 50 % of manual |
| Configuration accuracy | > 90 % | 3 campaigns, generated fields compared with an expert reference |
| Errors caught before the run | > 80 % | ≥ 20 seeded errors, share flagged by B5 before BPE |

---

## Rough budget for the 8-minute cut

| Slide | Suggested time | What to keep |
|---|---|---|
| 1 Title | 0:20 | Names, AI-use declaration, "every PDR choice is now closed". |
| 2 Overview | 0:40 | Rules decide, AI proposes; three verification methods. |
| 3 Architecture | 1:00 | B2 only orchestrator; colours = LLM / deterministic / integration. |
| 4 Workflow | 1:00 | Steps 1 to 6 with states; FAILED reruns from that step; only rules decide. |
| 5 Error handling | 0:50 | Pick 3 rows: blocking violation, BPE error, Claude API down. |
| 6 Bernese side | 1:10 | NUC over SSH (changed from PDR, tutor); container fails on licence. Templates from AIUB examples; scratch fails accuracy, variables-only fails user options. |
| 7 AI side | 1:10 | Direct calls keep control in B2; framework breaks B2 retries, one-call breaks follow-ups. Hybrid search for exact names and sources. |
| 8 Other blocks | 0:50 | One sentence per decision plus the failed criterion of each discarded option. |
| 9 Gantt | 0:50 | Where we are (week 10), what is done, what comes in Jan to Mar, TRR and FR dates. |
| 10 Thank you | 0:10 | One-sentence summary. |
| **Total** | **8:00** | |
