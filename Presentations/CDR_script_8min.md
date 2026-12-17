# CDR speaker script, 8-minute version

Deck: `PDFs/CDR_Team_E_v1.pdf`. CDR 21/12/2026. About 1,100 spoken words: 8 minutes at a steady pace
(about 140 words a minute). If a rehearsal runs long, cut slide 5 to one example first. The long version with background and likely questions is
`CDR_script.md`.

---

## Slide 1: Title (0:20)

> Good morning. We are Team E, and this is the Critical Design Review of BERN-EASY, an AI assistant
> for the Bernese GNSS Software. Claude Sonnet drafted the slide layout; the content was written and
> checked by the team. At the PDR we showed a preliminary architecture with open choices. Today every
> choice is closed, and each one traces back to the requirements we froze at the SRR.

## Slide 2: Final design overview (0:40)

> Three parts. First, the baseline: the requirements frozen at the SRR, and seven blocks, B1 to B7.
> Second, the final design. Its key idea is that rules and templates do the work: they decide whether
> the input is valid and they produce the Bernese files. The AI proposes and automates, but it never
> decides pass or fail. Everything is deployed with Docker. Third, verification: test campaigns with
> seeded errors, comparison with an expert configuration, and question sets for the assistant. These
> match our three KPIs: more than 80 % of errors caught, more than 90 % configuration accuracy, and
> half the setup time.

## Slide 3: System architecture (1:00)

> The user only needs a browser. They use B1, the Streamlit web interface: chat, file upload, a task
> page and the validation report. B1 talks only to B2, the FastAPI backend. B2 is the only block that
> calls the others: it keeps the state of each task, handles retries, and stores everything in the
> database and in a workspace folder for each task.
>
> In pink, B3, the AI assistant, uses the Claude API and a ChromaDB database of the Bernese
> documentation. In green, the deterministic core: B4 checks and prepares the RINEX files and downloads
> orbits, clocks and biases; B5 runs the rule catalogue; B6 generates the campaign and the PCF, STA and
> ABB files from templates. In blue, B7 hands the campaign to Bernese, starts the BPE and reads the
> logs, or gives a ZIP package if Bernese is not available.

## Slide 4: B2 orchestrates the workflow (1:00)

> This is how a task moves through the system. First, the user describes the goal and B3 extracts
> stations, period, constellations, sampling and strategy, asking for anything missing. The task stays
> DRAFT until the user confirms it. Second, B4 prepares the files: PREPARED. Third, B5 validates:
> VALIDATED. Fourth, B6 generates the configuration: GENERATED. Fifth, after a second confirmation, B7
> starts Bernese: RUNNING, then DONE. At any point B3 can explain a finding, citing the manual.
>
> Two rules. Any step can fail: the log is kept and the task reruns from that step, not from the start.
> And there are two kinds of findings, rule checks and AI suggestions, but only the rules decide pass or
> fail. These rules are enforced in the data schema itself: for example, an AI suggestion cannot be
> blocking.

## Slide 5: Error handling (0:50)

> Every error has a defined response, traced to the requirements. Three examples. A blocking rule
> violation stops the task before B6, so no configuration is generated from bad input, and the user
> sees the finding, its severity and what to do. A BPE error marks the task FAILED at that step, with
> the log excerpt and an explanation. And if the Claude API is down, B2 retries, then lets the user
> type the parameters by hand, and the rule checks still run, because the rule engine is separate from
> the AI, as TREQ_06 requires.

## Slide 6: Design decisions, Bernese side (1:10)

> On the right of these slides, each option is scored against the requirements below it.
>
> Bernese runs on a NUC, a small dedicated computer, reached over SSH. At the PDR we proposed running
> it on the same machine as the app. That option also meets all four requirements, but we changed after
> talking with our tutor, for practical reasons: the NUC holds the licensed installation. A separate
> container fails on the licence: TREQ_07 requires a licensed installation, and we have no confirmation
> that the licence allows putting Bernese in a container.
>
> The templates are built from the example PCFs shipped with Bernese, which AIUB has already validated.
> Writing them from scratch fails our accuracy KPI, because hand-written defaults drift from what
> Bernese expects. Templating only the variables fails UREQ_01: the user could not change options such as
> the strategy that they describe in the chat.

## Slide 7: Design decisions, AI side (1:10)

> We call the language model directly, with tool calling, and Pydantic checks its output. This keeps
> control in our code. An agent framework such as LangGraph fails FREQ_10, because the framework runs
> its own loop, so B2 can no longer pause and retry from the exact step. One isolated call per step
> fails FREQ_01, because without memory of the conversation the assistant cannot ask natural follow-up
> questions.
>
> The manual is split into chunks that follow its sections, and each chunk keeps its source. We search
> by keyword and by meaning together. Searching by meaning alone misses exact program names like
> ORBGEN or GPSEST. Fixed-size chunks also cut sections in half, so the assistant could not cite one
> clear source, which FREQ_06 requires.

## Slide 8: Design decisions, other blocks (0:50)

> Products are downloaded only when a task needs them, then cached. A daily mirror fails our disk
> budget, TREQ_09, which is 100 GB for campaigns and products together.
>
> We check the header of every file, and parse the full data only for gaps and sampling. A header-only
> check would miss errors such as data gaps or missing epochs. Parsing every file in full is too slow
> for our hardware.
>
> Long Bernese runs are background tasks, and the interface polls their status. Synchronous requests
> would block the interface until the run ends, so we could not show progress.

## Slide 9: Gantt chart (0:50)

> We are at week 10 of 23. WP1, led by Ji, froze the requirements; the test plan and validation come
> after the exams. In WP2, which I lead, the architecture is done and the assistant and interface
> continue in January. WP3, led by Maryam, has delivered the test data, 20 seeded errors and the rule
> catalogue; the automated checks come next. WP4, led by Qingying, has mapped the Bernese workflow and
> the templates; configuration generation and the hand-off start in January. WP5, led by Mengjiao,
> has CI and Docker in place, with integration in February. The next milestones are the Test Readiness
> Review on 1 March and the Final Review on 22 March.

## Slide 10: Thank you (0:10)

> To sum up: the design is final, every choice traces to the requirements, the rules decide and the AI
> assists. Thank you; we are happy to take your questions.
