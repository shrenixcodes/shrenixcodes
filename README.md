<img src="assets/animations/ascii-hero.svg" width="100%" alt="Shreyan Bag — AI/ML, backend and real-time systems. A slowly turning Schwarz-P lattice sculpture drawn in ASCII characters sits beside the name." />

<p align="center">
  <a href="https://shrenixcodesportfolio.vercel.app/"><b>portfolio</b></a> &nbsp;✦&nbsp;
  <a href="https://www.linkedin.com/in/shreyan-bag-a81328351"><b>linkedin</b></a> &nbsp;✦&nbsp;
  <a href="mailto:subhoberh2004@gmail.com"><b>email</b></a>
</p>

<div align="center">

<!-- recent:start -->
<sub>lately pushed to &nbsp; [sonora](https://github.com/shrenixcodes/sonora) HTML · dec 06 &nbsp;·&nbsp; [Paisa-trail](https://github.com/shrenixcodes/Paisa-trail) Kotlin · dec 06 &nbsp;·&nbsp; [Driver-drowsiness-detectionNNDL](https://github.com/shrenixcodes/Driver-drowsiness-detectionNNDL) Python · dec 01</sub>
<!-- recent:end -->

</div>

&nbsp;

Hey, I'm **Shreyan** `(｡•̀ᴗ-)✧` — a CS (AI & ML) student at **SRM IST, Chennai**, usually found convincing neural networks and distributed backends to behave in production.

Most of what I build lives where models collide with real-world chaos: vision pipelines that actually have to keep up with a webcam, LLM tools honest enough to say *"I don't know"* instead of hallucinating with supreme confidence, and backends built to survive retries, restarts, and whatever creative payload the frontend just sent.

I also have a chronic habit of popping the hood open to see how things tick — which is my excuse for writing terminal monitors in Rust, Android apps in Kotlin, FiveM mods, and the occasional browser game way past bedtime.

<sub>**interests** &nbsp; `applied ML & vision` · `LLM systems` · `async & distributed backends` · `Android` · `developer tools` · `creative frontend`</sub><br/>
<sub>† **currently** &nbsp; turning caffeine into side quests · refusing to ship unverified code</sub>

&nbsp;

## portfolio

<p align="center">
  <a href="https://shrenixcodesportfolio.vercel.app/"><img src="assets/portfolio.jpg" width="48%" alt="Projected 3D room in shrenixcodesportfolio.vercel.app: a deep-blue room with ABOUT in oversized black type folding seamlessly across the floor and walls." /></a>&nbsp;<a href="https://shrenixcodesportfolio.vercel.app/?cosmic=1"><img src="assets/portfolio-cosmic.jpg" width="48%" alt="Cosmic orbital project showcase behind the red corridor: refractive glass sculptures orbiting beneath green auroras and stars." /></a><br/>
  <a href="https://shrenixcodesportfolio.vercel.app/?basement=1"><img src="assets/portfolio-basement.jpg" width="48%" alt="The basement archive behind the left wall: an amber-lit CRT terminal, desk, chalkboard equations, and a flickering CHECK CONTENTS filing cabinet." /></a>&nbsp;<a href="https://shrenixcodesportfolio.vercel.app/?level94=1"><img src="assets/portfolio-backrooms.png" width="48%" alt="Backrooms Level 94 past the filing cabinet: low-resolution PSX rolling green hills, winding grey road, white houses, and water tower." /></a><br/>
  <sub><code>01</code> projected 3D room &nbsp;·&nbsp; <code>02</code> cosmic orbit <i>(beyond the red corridor)</i> &nbsp;·&nbsp; <code>03</code> the basement <i>(CRT archive)</i> &nbsp;·&nbsp; <code>04</code> Backrooms Level 94 <i>(past the filing cabinet)</i></sub>
</p>

**[shrenixcodesportfolio.vercel.app](https://shrenixcodesportfolio.vercel.app/)** &nbsp;·&nbsp; because a sensible two-page PDF felt way too sane: press <kbd>L</kbd> to step inside a deep-blue 3D room where my resume scrolls floor-to-ceiling in giant type. Keep looking around and things escalate fast — behind one wall is a flickering red corridor into a **cosmic orbital** project galaxy, and behind the other hides a chalk-marked **basement** with a humming CRT credential archive and a suspicious filing cabinet that drops you straight into **Backrooms Level 94** *(and a surprisingly peaceful hilltop picnic, if you go looking for it)*.

&nbsp;

## selected work

### [Real-time visual voice activity detection](https://github.com/shrenixcodes/Real-Time-Visual-Voice-Activity-Detection)

> Deciding whether the person in front of a ticket kiosk is speaking — using only video and zero audio.

- **Primary speaker lock:** selects one subject via face area and centrality, then tracks via IoU so a curious bystander can't hijack the session.
- **Anti-chatter hysteresis:** measures lip motion from MediaPipe landmarks through separate start/end thresholds and hold times; lost faces register as uncertainty rather than silence.
- **On-demand ASR & async API:** optional local Whisper transcribes *only* while visual state says someone is talking; a [standalone version](https://github.com/shrenixcodes/standalone-Visual-Voice-Activity-Detection) exposes the pipeline as bounded `asyncio.Queue` stages.

`Python` · `OpenCV` · `MediaPipe` · `NumPy` · `asyncio` · `Whisper`

<a href="assets/animations/ascii-secondary.gif"><img src="assets/animations/ascii-secondary.png" width="100%" alt="Still from an ASCII scope: a mouth drawn in characters beside a scrolling mouth-aspect-ratio trace that crosses a start threshold of 0.45 and an end threshold of 0.24, with the current state and last event below. Synthetic input. Links to the animated version." /></a>

<sub>the same hysteresis state machine rendered in ASCII on a synthetic signal · [watch the live animated scope ↗](assets/animations/ascii-secondary.gif)</sub>

### [RepoLens](https://github.com/shrenixcodes/Repolens)

> Local-first codebase intelligence that analyses first and explains second *(novel concept, I know)*.

- **Static-first dependency graph:** Tree-sitter and `ast` extract symbols, imports, and call edges explicitly marked `resolved` or `unresolved` instead of pasting raw files into a model and hoping for vibes.
- **Hybrid offline retrieval:** blends lexical, semantic, and structural signals; runs offline by default, with an optional LLM strictly to explain verified analysis findings.

`Python` · `TypeScript` · `Tree-sitter` · `Docker`

### [Shipyard](https://github.com/shrenixcodes/shipyard)

> A deliberately tiny API wrapped in an unreasonably serious delivery pipeline.

- **Gated CI/CD:** unit, integration, and container smoke tests followed by Trivy scanning — images publish to GHCR *only* after passing their own scan, paired with scripted deploy and automatic rollback.
- **Production telemetry:** genuine liveness vs. readiness probe separation wired into a Prometheus and Grafana observability stack.

`FastAPI` · `PostgreSQL` · `SQLAlchemy` · `Alembic` · `Docker` · `GitHub Actions` · `Prometheus` · `Grafana`

### [Distributed job scheduler](https://github.com/shrenixcodes/Distributed-Job-Scheduler--codity-assignment)

> Background jobs that survive crashes, retries, and impatient clients.

- **Resilient execution:** priority queues with concurrency limits, delayed and cron-scheduled jobs, fixed / linear / exponential retry policies, and a dead-letter queue.
- **Worker supervision:** heartbeats with graceful shutdown and a React ops dashboard on top.

`FastAPI` · `async SQLAlchemy` · `PostgreSQL` · `React` · `Docker`

### [Neon Rush](https://github.com/shrenixcodes/neon-rush)

> Procedural endless runner — zero image or audio files committed to git.

- **Strict engine boundary:** React and Phaser 3 never touch each other's objects and communicate solely through a typed event bus.
- **Zero-asset performance:** lazy-loading Phaser cut the initial bundle from **1.58 MB → 382 KB**; every sprite is drawn procedurally, every sound is synthesised via Web Audio, and daily runs include seeded challenges plus ghost replays.

`TypeScript` · `React` · `Phaser 3` · `Web Audio`

<details>
<summary><b>more projects · 7 more side quests</b></summary>
<br/>

| project | what it is | stack |
|---|---|---|
| [multi-agent research pipeline](https://github.com/shrenixcodes/agent-research-pipeline-mercor-capstone) | researcher → analyst → critic → writer, with a critic-driven revision loop and evidence traced back to source passages | `Python` · `Pydantic` · `Claude API` |
| [WindLens](https://github.com/shrenixcodes/q7mx2vk9) | how reliable was a day-ahead UK wind forecast *at the time a buyer had to decide*; no look-ahead, MAE / RMSE / bias against metered generation | `FastAPI` · `React` · `Elexon API` |
| [CivicPulse](https://github.com/shrenixcodes/civicpulse-civic-intelligence) | citizen complaints classified and clustered across English, Hindi and Tamil, ranked by a transparent priority formula | `Next.js` · `Prisma` · `PostgreSQL` |
| [DeepFER](https://github.com/shrenixcodes/deepFER) | facial emotion recognition with a CNN baseline and MobileNetV2 transfer learning on images, video and webcam | `TensorFlow` · `OpenCV` · `Flask` |
| [prism_multichar](https://github.com/shrenixcodes/prism_multichar) | cinematic character selector for FiveM across Qbox, QBCore and ESX, with server-side validation on every write | `Lua` · `JavaScript` |
| [legal case registry](https://github.com/shrenixcodes/Legal-Case-Analysis-Registry-) | full-stack case management and registry | `Flask` · `MySQL` |
| [Ferrite](https://github.com/shrenixcodes/ferrite) | terminal system monitor; pre-1.0, see below | `Rust` · `Ratatui` |

</details>

&nbsp;

## currently exploring

- **[PINNs vs neural operators](https://github.com/shrenixcodes/pinn-vs-operators)** &nbsp;`research` — when does training a neural operator beat re-solving parametric PDEs with FEM or retraining PINNs? Benchmarking PINN, DeepONet, FNO, and PINO against FEM across Burgers, Darcy flow, and heat conduction (research-foundation phase; no models trained yet).
- **[Ferrite](https://github.com/shrenixcodes/ferrite)** &nbsp;`v0.2 · actively breaking things` — a Rust TUI system monitor with CPU, memory, disk, and network panels, a sortable process table, and threshold alerts. Next up: decoupling collection from the render loop and metric export.

&nbsp;

## toolbox

| area | tools |
|---|---|
| **languages** | `Python` · `TypeScript` · `JavaScript` · `Java` · `C / C++` · `Kotlin` · `Rust` · `Lua` · `SQL` |
| **ml & vision** | `PyTorch` · `TensorFlow / Keras` · `scikit-learn` · `XGBoost` · `OpenCV` · `MediaPipe` · `Whisper` |
| **llm systems** | `RAG` · `multi-agent pipelines` · `typed tool contracts` · `Claude / Gemini / Vertex AI APIs` |
| **backend** | `FastAPI` · `Flask` · `Node.js` · `asyncio` · `SQLAlchemy + Alembic` · `PostgreSQL` · `Prisma` |
| **frontend** | `React` · `Next.js` · `Vite` · `Tailwind` · `Three.js / React Three Fiber` · `Phaser 3` |
| **mobile & desktop** | `Kotlin` · `Jetpack Compose` · `Room` · `WorkManager` · `Electron` · `Ratatui` |
| **infra** | `Docker` · `GitHub Actions` · `Prometheus` · `Grafana` · `Google Cloud` · `Linux` |

&nbsp;

## experience

| role | when | what |
|---|---|---|
| **Junior AI Intern** · BlockRank | Jul – Oct 2026 | fine-tuned and deployed LLMs; built RAG systems, AI APIs and agent workflows |
| **AI/ML Intern** · Labmentix | Jul – Sep 2026 | EDA through to models on vaccination, tourism, EMI, facial emotion and Flipkart data |
| **Data Science Intern** · Yuva Intern × Henry Harvin | Jul – Sep 2026 | the full data science lifecycle, ending in an end-to-end capstone |
| **Robotics & Controls job simulation** · Johnson & Johnson MedTech | Jun 2026 | debugged control-system delays with Python tooling |
| **AI Research Intern** · Agnirva Space Community | Feb – Apr 2025 | report on AI for space exploration and satellite systems |
| **B.Tech CSE (AI & ML)** · SRM IST, Chennai | 2023 – present | main storyline † still loading... |

<sub>**certifications** &nbsp; JPMorgan software engineering simulation ✦ Google: Applying AI Principles, Generative AI ✦ Vertex AI prompt design ✦ Deloitte data analytics ✦ Tata GenAI analytics ✦ Mercor: intro to agents ✦ NPTEL machine learning (IIT Kharagpur) ✦ Cisco networking ✦ C &amp; C++ (Udemy)</sub>

&nbsp;

## activity

<img src="assets/signal.svg" width="100%" alt="GitHub numbers for the last 12 months: contributions, commits, current and longest streak, public repositories, and the share of each main language across public repositories. Refreshed every 6 hours." />

<img src="assets/activity.svg" width="100%" alt="Line chart of daily contributions over the last 31 days, with the peak day marked. Refreshed every 6 hours." />

<sub>live-pulled from the GitHub GraphQL API by [scripts/stats.py](scripts/stats.py) and refreshed every 6 hours via GitHub Actions — zero third-party stat servers were harmed</sub>

&nbsp;

---

<div align="center">

<sub>still scrolling? same. if you're building something weird, useful, or mildly over-engineered — say hi (my inbox is open, and so are 47 terminal tabs).</sub>

**[portfolio](https://shrenixcodesportfolio.vercel.app/)** &nbsp;✦&nbsp; **[linkedin](https://www.linkedin.com/in/shreyan-bag-a81328351)** &nbsp;✦&nbsp; **[email](mailto:subhoberh2004@gmail.com)**

<br/>

<img src="assets/cat.svg" width="320" alt="ASCII cat typing on a laptop: it types 'konnichiwa, i'm shrenixcodes'." />

<sub>konnichiwa `(｡•̀ᴗ-)✧` · powered by caffeine, curiosity &amp; questionable sleep schedules</sub>

</div>
