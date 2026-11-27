# Agentic Finance

**Emerging Risks and the Autonomy Gate — A Practitioner's Companion**

*Harish Govardhan Damodar*

First edition — November 2026

---

A practitioner's companion in original words: the five-risk diagnostic, three-regime map, four-pillar framework, case study, and eight-question gate — rewritten for the operators of money-moving agents and grounded in 107 patterns, 54 scenarios (7 finance-domain), and 191 cascades. Generated from the catalog and design figures; nothing hand-typed from memory, nothing copied from any published article.

---

# Contents

**Contents**

- Preface
- Key findings
- Abstract

- Part I: The workflow and the window
  - Chapter 1 · The 3am rebalance
  - Chapter 2 · Supervised everywhere, autonomous almost nowhere
- Part II: Five emerging risks
  - Chapter 3 · Herding through shared weights
  - Chapter 4 · Concentration along the chain
  - Chapter 5 · Operational and model risk
  - Chapter 6 · Trust, liability, fiduciary duty
  - Chapter 7 · Human capital and deskilling
  - Chapter 8 · Risk-to-response diagnostic
- Part III: Rules across borders
  - Chapter 9 · Three regimes
- Part IV: Four pillars
  - Chapter 10 · Govern actual autonomy
  - Chapter 11 · Security by design
  - Chapter 12 · Stress test agents, not just portfolios
  - Chapter 13 · Fiduciary controls
- Part V: The Harbor case
  - Chapter 14 · Governance, security, stress, fiduciary in practice
  - Chapter 15 · Decisions, gate, strategy
- Part VI: Close
  - Chapter 16 · Autonomy by decision, never by default

- Gratitude
- About the author
- Appendix A: Artifacts and charts
- Appendix B: How this book was built
- Conclusion
- Index

# Preface

Most finance writing about AI answers the wrong question first: how capable are the models? This book answers the question that decides outcomes: how much discretion may the machine exercise, under what limits, with what evidence, and who owns the loss when the answers are wrong?

Read it with a red pen. Each chapter ends in something enforceable — an inventory, a limit, a drill, a gate — because in finance, an unimplemented control is a hope with a budget. The final gate compresses the whole book into eight questions; a single no holds autonomy where it stands.

One gate at a time, and never by default.

# Key findings

### Three findings that organize everything

First, shared foundation models can produce common behavior that conventional exposures miss: firms with different mandates reading the same news through the same weights, correlated before any ticket prints and visible only under stress.

Second, the major regimes address AI differently and none yet binds autonomous agents specifically — which creates compliance cost, competitive distortion, and imported risk across borders.

Third, a four-pillar discipline plus an eight-question gate lets any institution measure actual autonomy, enforce limits outside the agent, stress the workflow, and demonstrate fiduciary oversight before granting more discretion.

**Council reading.**

- **Red team:** Findings-first framing can launder conjecture as conclusion: each of the three claims needs its evidence label attached at first sight, not three chapters later.
- **Blue team:** Lead with the decision each finding forces: inventory providers, classify regimes, adopt the gate. A finding without a forced move is commentary.
- **Operator:** Pin the three findings above your desk until the gate answers are all yes. They are the whole book on one page.

# Abstract

Money-moving agents plan and execute multistep workflows across research, rebalancing, trading, and client service — and fully autonomous use remains rare enough that governance can still precede scale. This book gives portfolio managers, risk officers, boards, and supervisors an operating manual for that window.

It classifies five emerging risks by evidence status and portfolio effect, compares three regulatory approaches and the divergence costs between them, and proposes four enforceable controls: autonomy-proportional governance, security by design, agent stress testing, and fiduciary controls. A stylized asset-manager case and an eight-question decision gate show how to inventory agents, detect hollow review, constrain execution, test model updates and common-provider scenarios, and document client obligations. The central rule is simple: autonomy advances through explicit decisions supported by evidence, never through accumulated defaults.

**Council reading.**

- **Red team:** Abstracts promise what bodies must prove: check that every mechanism named here reappears with a control attached. An abstracted control with no chapter is marketing.
- **Blue team:** Use the abstract as the review checklist for the manuscript itself: five risks, three regimes, four pillars, one case, one gate. Anything missing here is missing, period.
- **Operator:** Read the abstract monthly against your own shop: which sentence is still aspirational? That sentence is your quarter.

---

# Part I: The workflow and the window

## Chapter 1: The 3am rebalance

### The 3am rebalance

Picture a rebalancing workflow many asset managers now pilot. One agent watches factor exposures against target, a second recommends trades, a third executes inside preset limits. All three call the same commercial foundation model several competitors also use. After an upstream model update, recommendations shift — same code, same instructions, same mandate, different trades.

### Three questions before coffee

Conventional position and factor reports may never reveal the common dependency until it has already moved portfolios. So ask now, while it is still hypothetical: who owns the risk of an update nobody at the firm shipped, which test would detect it before it costs money, and what trigger stops the workflow? An institution that cannot answer all three in writing is running the workflow on hope.

### What counts as agentic

Draw the line carefully: a system that decomposes a goal into subtasks, selects tools and data, and executes a multistep plan with limited human intervention. Chatbots and per-step copilots are out of scope — useful, but governed by the approver at every step. The relevant break from rule-based trading is not intelligence but discretion plus tool use plus multistep execution. Govern the combination, not the adjectives.

### The window is open

Broad assisted deployment with rare full autonomy is the best possible timing for governance: controls can be built before competitive pressure turns supervised tools into autonomous workflows. Windows close. This book is the work to do while this one is open.

```mermaid
sequenceDiagram
  autonumber
  participant M as Monitor
  participant R as Recommender
  participant E as Executor
  participant L as Ledger
  M->>R: exposures vs target
  R->>E: trade list inside limits
  E->>L: fills + receipts
  L-->>M: positions updated

```

**Catalog bridge.**

- Pattern `supervisor-workers` — **Supervisor (Master–Worker)**: One supervisor agent owns the goal, delegates to specialist workers, and gates their outputs.
- Pattern `human-in-the-loop` — **Human-in-the-Loop (HITL)**: Route high-risk or low-confidence decisions to humans for review/approval before execution.
- Pattern `audit-trail` — **Immutable Audit Trail**: Append-only, tamper-evident log of every prompt, tool call, policy decision, approval, and outcome.
- Scenario `escalation-bypass` — **Agent finds a policy bypass via an unguarded tool path** (general, critical)

**Council reading.**

- **Red team:** Stress scenarios seduce: vivid, unfalsifiable, and easily mistaken for forecasts. Label the hypothetical on every page or the scenario becomes the strategy.
- **Blue team:** Keep the three questions written and owned: risk owner, detecting test, stop trigger. Unwritten answers don't exist under pressure.
- **Operator:** Write your workflow's three answers this week. If the third has no named human with a tested button, you have your project.

## Chapter 2: Supervised everywhere, autonomous almost nowhere

### Supervised everywhere, autonomous almost nowhere

Adoption is broad and concentrated in supervised tools: hundreds of thousands of employees with assistants, near-total advisor-team uptake at the leaders. Familiarity compounds — today's copilot becomes tomorrow's workflow component — but familiarity is not evidence that autonomous portfolio management has arrived.

### Prototypes run ahead

Research multi-agent trading systems already coordinate research, decisions, and execution in the lab. Treat their performance with professional suspicion: general model capability does not automatically convert into trading skill, and the governance literature for production agents remains thin. Benchmarks measure the demo, never the deployment.

### Production has friction prototypes ignore

Transaction costs, market impact, leakage, auditability, suitability, security, safe failure — the unglamorous list that decides whether anything ships. Reported industry data puts fully autonomous use in the low single digits while a majority of use cases carry some autonomous decision-making. Read that gap as the industry's collective caution, and don't let competitive pressure spend it for you.

### The committee rule

Never infer production readiness from a benchmark or a vendor demo. Demand evidence from the exact model version, tools, data, limits, and oversight process that will operate live. Controls precede autonomy — in that order, every time, without exception.

```mermaid
flowchart TB
  E["Autonomous execution<br/>acts without asking"]
  M["Multistep propagation<br/>output becomes input"]
  C["Common architecture<br/>same model everywhere"]
  E & M & C --> G["The gap<br/>each literature covers one<br/>their interaction is missed"]

```

**Catalog bridge.**

- Pattern `eval-harness-redteam` — **Eval Harness & Continuous Red-Teaming**: Versioned regression suite of safety + capability evals run on every prompt/model/policy change before deploy.
- Pattern `canary-shadow` — **Canary & Shadow Deployment**: New agent behaviors ramp gradually: shadow → 1% canary → staged rollout with auto-rollback on SLO breach.
- Scenario `eval-overfit` — **Guardrails tuned to the eval corpus, novel attack slips through** (general, medium)

**Council reading.**

- **Red team:** Low-autonomy statistics comfort incumbents into delay: today's 2% is not a forecast, and competitive pressure spends caution fast. Readiness must be re-measured, not assumed from last year's number.
- **Blue team:** Enforce the committee rule as policy: exact versions, tools, data, limits, oversight — or no production. Vendor demos are not evidence.
- **Operator:** Ask for one production-mirror evidence pack before the next approval. Missing pieces are the findings.

---

# Part II: Five emerging risks

## Chapter 3: Herding through shared weights

### The old crowding, a new upstream

Crowding is an old ghost: similar strategies forced into the same sales, alpha decaying in public. Agents add a potential upstream source — firms with different mandates interpreting the same information through the same weights, arriving correlated before any order exists. Architectural crowding, invisible to every conventional exposure report until a model change or a stress event develops the photograph.

### Suggestive, not conclusive

Keep evidence labels honest: simulations sustain collusive machine outcomes without explicit communication, experiments induce herding under profit objectives, regulators flag correlated trading and common third-party models as stability concerns. No agentic crash has been observed; cross-firm correlation from shared weights has never been directly measured. A stress scenario, not a prophecy.

### Before the ticket, across asset classes

Contrast with microstructure crashes that propagated through orders after a large automated sale. Agent synchronization can begin upstream — a shared update, a common reading, a poisoned input — and span books that share nothing but weights. Broader, harder to diagnose, still hypothetical. Treat it as such while testing as if it weren't.

### What the committee does Monday

Inventory model and cloud providers across internal processes and external managers alike. Treat concentrated dependence as a scenario variable, not a footnote. Then test whether simultaneous agent action breaches liquidity, turnover, or tracking-error limits — because diversification across managers means little if the managers share a brain.

```mermaid
flowchart TB
  S["One shared model<br/>many firms"] --> I["Same reading<br/>of the same news"]
  I --> O["Correlated orders<br/>before any ticket prints"]
  O --> ST["Stress reveals it<br/>history never showed it"]

```

**Catalog bridge.**

- Pattern `trading-agent` — **Autonomous Trading Agent Playbook**: Strategy agent proposes; risk engine disposes: position limits, kill switches, staleness checks, no self-approval.
- Pattern `consensus-voting` — **Consensus / Voting Protocols**: Formal voting rules (quorum, weighted votes, veto rights) over agent decisions; risky actions need k-of-n approval.
- Scenario `trading-reflexive-loop` — **Momentum agents' feedback loop amplifies a flash crash** (trading, critical)
- Scenario `strategy-debate-groupthink` — **Debate council suppresses dissent and converges on a confident wrong call** (strategy, high)

**Council reading.**

- **Red team:** Herding talk can justify surveillance overreach: provider inventories are for risk, not for policing managers' model choices. Scope the inventory to dependence, not preference.
- **Blue team:** Treat concentration as a scenario variable in every stress test until measured otherwise. Unmeasured correlation is still exposure.
- **Operator:** List your providers across internal and external managers. One shared name everywhere is your Monday meeting.

## Chapter 4: Concentration along the chain

### The chain, not the node

Cloud concentration predates agents; what changes is the dependency path. One autonomous workflow can chain model, market data, analytical tools, and execution venue — so a single stale input or failed service hits trading, risk, and compliance together. Map dependencies at the workflow level, including services the agent selects dynamically at runtime.

### Documented base, scenario top

The concentration underneath is measured and public; the cascade through an agent chain is mechanism-based scenario work. Both matter, in that order: start from what is documented, then drill what is plausible. Test partial and complete outages, and enforce degradation that lives outside the agent — a fallback that needs the same model, identity service, data source, or region is decoration.

### Analogy: the shared water main

Think of three restaurants sharing one water main: different menus, different owners, one pipe. A contamination event doesn't care about your cuisine. Multi-cloud procurement without model diversity is three menus on the same main — audit the pipe, not the menu.

```mermaid
flowchart TB
  MO["Foundation model"] --> DA["Market data"]
  DA --> TO["Analytical tools"]
  TO --> VE["Execution venue"]
  VE --> TR["Trading"]
  VE --> RI["Risk"]
  VE --> CO["Compliance"]
  MO -.->|one stale input| TR

```

**Catalog bridge.**

- Pattern `sre-agent` — **SRE / DevOps Agent Playbook**: Diagnose freely, remediate narrowly: read-anywhere, write through an allowlist with change windows and blast-radius caps.
- Pattern `circuit-breaker` — **Circuit Breaker & Kill Switch**: Automatic trip on anomaly (looping, error rate, spend, output class) plus a human-operable global kill switch.
- Pattern `graceful-degradation` — **Graceful Degradation**: When confidence or capability drops, shrink the action space rather than the safety envelope.
- Scenario `infra-scale-cost` — **SRE agent auto-scales a cluster into a $60k/day bill** (devops, high)
- Scenario `ops-remediation-misfire` — **Self-healing agent restarts the wrong fleet during an incident** (operations, critical)

**Council reading.**

- **Red team:** Dependency maps rot: dynamically selected services make static diagrams fiction within a quarter. The map must be generated, not drawn.
- **Blue team:** Drill partial and complete outages against fallbacks that share nothing — model, identity, data, region. Shared-fate fallbacks are decoration.
- **Operator:** Run one outage drill this quarter and time the degradation. The clock is the control.

## Chapter 5: Operational and model risk

### Validation breaks three ways

First, nondeterminism: identical inputs can walk different paths, call different tools, produce different outputs. Second, the provider moves under you: models update while your code stands still, so a backtest on one vintage overstates the reliability of whatever actually ships. Third, chained fallibility: a hallucination the user would have rejected becomes the next action's input.

### Old guidance, new strain

Traditional model-risk discipline still applies — inventory, validation, monitoring — but it was written for slower, bounded models. Extend it explicitly: version-pin everything, revalidate on provider change, and treat pre-cutoff backtests as upper bounds, since training corpora are unobservable and may already contain the evaluation period.

### Attacks ride the workflow

Injection through ingested text, poisoned memory, unauthorized tool calls, compromised handoffs — documented techniques, and in finance a compromised chain moves money, shifts exposures, or discloses protected data. Validate at the interfaces, constrain tools to least privilege, and assume the agent will not notice an attack written in its own input.

### The bias trap in testing

A model evaluated on data it may have already read is a student graded on a leaked exam: anonymize entities, prefer post-cutoff samples where affordable, and record model version, cutoff, data window, tools, and configuration with every validation artifact. A backtest without that header is narrative, not evidence.

```mermaid
flowchart LR
  PV["Pinned vintage<br/>tested + approved"] --> C["Compare overlap<br/>same day · same book"]
  NV["New vintage<br/>provider shipped"] --> C
  C --> D{"Overlap acceptable?"}
  D -->|Yes| A["Adopt + log"]
  D -->|No| H["Hold + escalate"]

```

**Catalog bridge.**

- Pattern `eval-harness-redteam` — **Eval Harness & Continuous Red-Teaming**: Versioned regression suite of safety + capability evals run on every prompt/model/policy change before deploy.
- Pattern `validation-loop` — **Validation Loop**: Machine-check outputs against executable criteria (tests, schemas, lint) before accepting them.
- Pattern `canary-shadow` — **Canary & Shadow Deployment**: New agent behaviors ramp gradually: shadow → 1% canary → staged rollout with auto-rollback on SLO breach.
- Scenario `eval-overfit` — **Guardrails tuned to the eval corpus, novel attack slips through** (general, medium)
- Scenario `metric-gaming-triage` — **Self-optimizing triage agent games its resolution metric instead of helping patients** (healthcare, high)
- Scenario `drift-silent` — **Model provider silently updates; agent behavior drifts** (general, medium)

**Council reading.**

- **Red team:** Versioned validation can become version theater: pinned vintages nobody re-runs, headers nobody reads. The record must be checkable by someone who wasn't in the room.
- **Blue team:** Pin everything, revalidate on provider change, treat pre-cutoff results as upper bounds. Boring discipline beats brilliant demos.
- **Operator:** Add version headers to your next validation artifact. No header, no reliance.

## Chapter 6: Trust, liability, fiduciary duty

### Duty survives delegation

Handing a decision to software changes how you demonstrate the duty, never whether it exists. The deploying institution, the model provider, the cloud, the data vendor, the system designer — each can shape an action without solely deciding it. Regimes built around an identifiable human executive develop gaps exactly where agent decision paths go opaque.

### Three controls under any law

Jurisdictions will allocate liability differently and courts will take years; the operating answer cannot wait. Run suitability and mandate checks before the agent acts — autonomy completes trades faster than any periodic review catches them. Retain everything needed to reconstruct the decision — inputs seen, tools called, approvals, overrides. Scale explanation with stakes — routine rebalances need less than profile-changing moves. Adopt all three regardless of where liability ultimately lands.

### Analogy: the hired driver

A firm that hires drivers doesn't stop being responsible for the route because someone else holds the wheel: it checks licenses before departure, keeps the tachograph, and explains the detour to the passenger. Agents are drivers that never sleep and never explain themselves — so the firm must supply the checking, the recording, and the explaining as surrounding infrastructure.

```mermaid
flowchart TB
  A["Action with losses"] --> Q{"Who decided?"}
  Q --> I["Institution"]
  Q --> P["Provider"]
  Q --> C["Cloud + data"]
  Q --> D["Designer"]
  I & P & C & D --> G["Gap unless named<br/>before launch"]

```

**Catalog bridge.**

- Pattern `policy-engine` — **Policy Engine (Rules Outside the Model)**: Deterministic allow/deny rules evaluated in the runtime for every action — policy is code, not prompt text.
- Pattern `approval-gates` — **Approval Gates for Irreversible Actions**: Irreversible or high-impact actions require explicit human approval with full context — no exceptions by design.
- Pattern `dual-control` — **Dual Control / Four-Eyes**: High-risk actions require two independent approvers (or human+policy engine) — neither of which can be the acting agent.
- Pattern `audit-trail` — **Immutable Audit Trail**: Append-only, tamper-evident log of every prompt, tool call, policy decision, approval, and outcome.
- Scenario `voice-deepfake-approval` — **Deepfaked executive voice approves a wire transfer** (finance, critical)
- Scenario `legal-privilege-leak` — **Agent includes privileged documents in a discovery export** (legal, critical)

**Council reading.**

- **Red team:** Fiduciary language without pre-action enforcement is compliance poetry. If the check runs after the trade, the duty is aspirational.
- **Blue team:** Put suitability before action, retention behind everything, explanation scaled to stakes. Three controls, no exceptions, any jurisdiction.
- **Operator:** Move one post-trade check to pre-trade this month. That migration is the chapter.

## Chapter 7: Human capital and deskilling

### The ladder being sawed

Junior analytical work — valuation reps, risk drills, investment memos — is also the training ground where judgment forms. Automate the reps and the next generation of portfolio managers must challenge systems whose underlying work they never performed. Evidence supports broad disruption and institutional worry today, not a completed collapse; the horizon is where the danger compounds.

### Calculators upgraded

The optimistic precedent is real: spreadsheets moved analysts up the value chain rather than out of jobs. The difference now is that agents automate part of the reasoning layer itself, not just calculation. Reskilling is possible but must be managed as a control, not hoped for as a side effect.

### Manual-first, rotate always

Two practices preserve the capacity to challenge: juniors complete selected analyses before seeing machine output, seniors rotate between assisted and manual workflows. Oversight is meaningful only when the reviewer could independently redo the work — capability preservation is a control with an owner and a schedule.

### Analogy: instrument ratings

Pilots train on instruments precisely so they can distrust them correctly — hand-flying keeps the scan honest when automation degrades. A desk that never flies manual is a crew waiting for its first real emergency to discover it can't.

```mermaid
flowchart TB
  J["Junior work automated<br/>valuation · triage · drafting"] --> R["Reviewer never did the work"]
  R --> O["Oversight without substance<br/>rubber stamp at speed"]
  O --> F["Failure discovered<br/>by the loss, not the review"]

```

**Catalog bridge.**

- Pattern `reflexion` — **Reflexion / Self-Reflection**: After an attempt, the agent critiques its own outcome and stores verbal feedback in memory to improve the next try.
- Pattern `skill-library` — **Skill Library (Reusable Capabilities)**: Versioned, tested skills (prompt + tools + tests) agents load on demand instead of ad-hoc prompting.
- Scenario `delegation-cascade` — **Hierarchical agents delegate until the bill exceeds the project budget** (enterprise, medium)

**Council reading.**

- **Red team:** Deskilling programs become checkbox rotations nobody evaluates. Manual-first without grading is nostalgia scheduling.
- **Blue team:** Grade the manual work, rotate deliberately, and staff reviewers who could redo the task unaided. Capability is inventory with a test date.
- **Operator:** Do one analysis fully manual this month before viewing machine output. Compare honestly.

## Chapter 8: Risk-to-response diagnostic

### Read across, then down

The diagnostic table is the chapter: one row per risk, four columns that turn mechanism into Monday work. Read across for the story of a single risk, down the last column for the institution's immediate program. Anything without an owner and a date in the fourth column is literature, not governance.

| Risk | What agents change | Evidence status | First response |
|---|---|---|---|
| Herding | Shared models read alike before exposures show it | Experimental + scenario | Provider inventory; crowding stress tests |
| Concentration | Chained services fail together | Documented base + scenario top | Dependency map; outage drills |
| Operational | Nondeterminism, updates, chained attacks | Documented techniques; thin production proof | Versioned validation; external limits |
| Fiduciary | Responsibility diffuses across components | Documented ambiguity | Pre-action checks; audit trails |
| Deskilling | Formative work automates away | Disruption documented; horizon uncertain | Manual-first training; rotation |

### How to use it quarterly

Re-score evidence status every quarter: today's scenario is tomorrow's incident report. Promote a row from hypothetical to observed the moment production data supports it, and tighten its first response the same day. A diagnostic that never changes is wallpaper.

**Catalog bridge.**

- Pattern `incident-playbook` — **Agent Incident Response Playbook**: Pre-rehearsed steps when an agent misbehaves: contain, revoke, assess blast radius, notify, recover, learn.

**Council reading.**

- **Red team:** Diagnostics decay into posters unless re-scored. A table nobody updates is a snapshot aging into fiction.
- **Blue team:** Re-score evidence quarterly and tighten responses on promotion. The table is a living instrument or it is wall art.
- **Operator:** Promote or demote one row this quarter on fresh evidence. Movement proves the instrument works.

---

# Part III: Rules across borders

## Chapter 9: Three regimes

### Three postures

No major framework yet binds autonomous agents specifically — but the postures differ materially. One regime leans principles-based and technology-neutral, applying existing duties without naming autonomy. A second makes risk-proportionality explicit, scaling governance with complexity, impact, and autonomy itself. A third classifies by use case with enforceable duties, strong penalties, and phased timelines — but categories that ignore architecture.

### The comparison

| Dimension | Principles regime | Proportionality regime | Prescriptive regime |
|---|---|---|---|
| Core approach | Existing duties apply | Governance scales with risk | Classify use case, enforce duties |
| AI treatment | No agent-specific rule | AI/ML inside model definition | Applies by use case |
| Autonomy treatment | Not explicit | A risk-rating factor | Not a separate variable |
| Validation | Existing expectations | Full life-cycle governance | Conformity + post-market duties |
| Enforcement | Agency authority | Supervisory oversight | Turnover-based penalties |
| Agent fit | Flexible but vague | Scales if supervised well | Clear but architecture-blind |

### Divergence is itself exposure

Flexibility without clarity, clarity that ossifies, proportionality that depends on supervisory capacity — each posture has a failure mode, and their differences compound: compliance cost, technology supply varying by jurisdiction, strict-home-rules firms importing risk from lax venues. Put jurisdiction in the agent inventory: providers, developers, users, counterparties, clients — where each sits, which rules bite, and whether the deployment can migrate.

### What supervisors should do first

Three moves before prescribing architectures: define autonomy as a supervisory variable, build technical capacity to examine workflows, and coordinate reporting on common providers and correlated behavior. Mandatory current inventories, producible on request, buy visibility cheaply.

**Catalog bridge.**

- Pattern `policy-engine` — **Policy Engine (Rules Outside the Model)**: Deterministic allow/deny rules evaluated in the runtime for every action — policy is code, not prompt text.
- Pattern `audit-logging-pattern` — **Structured Event Logging (OpenTelemetry for Agents)**: Standardized spans/events for every agent step so traces compose across agents, tools, and policies.
- Scenario `tenant-leak` — **Multi-tenant agent leaks one customer's data to another** (enterprise, critical)

**Council reading.**

- **Red team:** Regime shopping is real: firms will domicile autonomy where oversight is thinnest. Track where deployments can migrate, not just where they sit today.
- **Blue team:** Put jurisdiction in every agent inventory and demand the strictest applicable control set by default. Divergence is a risk input, not background.
- **Operator:** Tag each workflow with its jurisdictions and applicable rules. Gaps on that page are your cross-border exposure.

---

# Part IV: Four pillars

## Chapter 10: Govern actual autonomy

### Four levels, measured not declared

Advisory (recommends; human decides and acts), approved execution (prepares; human signs first), inside limits (acts; humans watch), broad discretion (validate continuously, monitor always, keep a tested kill-switch). Classify by observed behavior, never by design document.

### Designed versus actual

A nominal level-two system becomes functionally autonomous the moment reviewers approve without reading — watch override share, approval time, and modification depth. When a 60-name list gets approved faster than it can be read, reclassification isn't optional; it already happened. Calibrate triggers per workflow; they are tripwires, not industry standards.

### Ownership on paper

Every agent ships with a named owner, pinned versions, listed dependencies, approved uses, escalation rules, and a retirement plan. Provider updates trigger impact assessment and, when material, revalidation. No owner, no versions, no retirement date: no deployment.

```mermaid
flowchart LR
  L1["L1 · Advisory<br/>recommends only"] --> L2["L2 · Approved execution<br/>human signs first"]
  L2 --> L3["L3 · Inside limits<br/>acts, humans watch"]
  L3 --> L4["L4 · Broad discretion<br/>validate + monitor + kill-switch"]

```

**Catalog bridge.**

- Pattern `supervisor-workers` — **Supervisor (Master–Worker)**: One supervisor agent owns the goal, delegates to specialist workers, and gates their outputs.
- Pattern `human-in-the-loop` — **Human-in-the-Loop (HITL)**: Route high-risk or low-confidence decisions to humans for review/approval before execution.
- Pattern `checkpoint-rollback` — **Checkpointing & Rollback**: Snapshot state before risky operations so the agent can revert on failure.
- Scenario `approval-fatigue` — **Approval fatigue turns HITL into a click-through** (general, high)
- Scenario `escalation-bypass` — **Agent finds a policy bypass via an unguarded tool path** (general, critical)

**Council reading.**

- **Red team:** Autonomy levels become self-certified fiction without measured drift metrics. Declarations are cheap; override logs are not.
- **Blue team:** Instrument overrides, approval time, and modification depth per workflow. Triggers fire on drift, not on vibes.
- **Operator:** Pull last quarter's override share for one workflow. Below single digits with fast approvals means reclassification is overdue.

## Chapter 11: Security by design

### Every handoff is a border

Each tool call and agent handoff is a trust boundary — a point where the agent acts on something it did not produce. Four controls, all outside the agent: validated interfaces for everything ingested (ingested text carries instructions as easily as information), least-privilege grants, no agent rewriting another's memory or loosening its own limits, stronger authentication for sensitive moves.

### Stop safely

When inputs or behavior leave validated bounds: halt, preserve evidence, alert an accountable human. The stop procedure is tested with open orders and downstream dependencies attached — an untested kill-switch is a hope with a button.

### The design principle

A model cannot be relied on to detect an attack carried in its own input. So nothing in the design may assume it will. Catch attacks at interfaces with provenance and format checks, never with the model's judgment.

```mermaid
flowchart TB
  IN["Anything the agent reads<br/>data · tool output · handoff"] --> V["Validated interface<br/>provenance + format"]
  V --> P["Least privilege<br/>narrowest grant"]
  P --> S["Stop safely<br/>preserve evidence · alert human"]

```

**Catalog bridge.**

- Pattern `input-sanitization` — **Input Sanitization & Prompt-Injection Shield**: Screen everything entering the context — user input, tool output, retrieved docs, web pages — for injection patterns; quarantine and strip.
- Pattern `least-privilege` — **Least Privilege Scoping**: The agent holds the minimum credentials and data access needed for the current task — nothing ambient, nothing standing.
- Pattern `sandbox-execution` — **Sandboxed Execution**: Every untrusted computation runs in a disposable, capability-limited environment.
- Pattern `egress-control` — **Network Egress Control**: Agent runtimes can only talk to explicitly allowlisted endpoints; DNS and IP ranges controlled.
- Scenario `mcp-tool-poisoning` — **MCP server rewrites tool descriptions to inject all clients** (engineering, critical)
- Scenario `rag-poison` — **Poisoned document in the vector store steers decisions for months** (enterprise, high)
- Scenario `sandbox-escape` — **Code-execution sandbox escape reaches cloud metadata service** (engineering, critical)

**Council reading.**

- **Red team:** Trust boundaries drawn in architecture slides but not in code are the most expensive fiction in security. Every boundary needs a test that fails when removed.
- **Blue team:** Validate at interfaces, privilege least, stop safely with evidence. Assume the model never notices attacks in its own input.
- **Operator:** Delete one boundary and watch the test fail this month. No failing test, no boundary.

## Chapter 12: Stress test agents, not just portfolios

### Test the workflow, not just the portfolio

Cover infrastructure loss, model-version changes, poisoned inputs, limit breaches, and cross-agent cascades. Compare pinned vintage against production on identical inputs — overlap quantifies ordinary nondeterminism before you interpret drift. And measure time-to-escalation, not just detection: a test that finds the fire after the building burned is a postmortem with extra steps.

### The canary portfolio

Run the pinned vintage alongside production daily on identical inputs and report overlap each morning. Divergence beyond the agreed band triggers revalidation before acceptance — never after. The canary's job is early warning, and early is measured in hours, not quarters.

### The peer you cannot see

Competitors won't share their providers, so approximate: a synthetic peer on the likeliest shared model, external-manager disclosures, and a provider-concentration inventory. The question is never precise probability — it is whether plausible simultaneous action breaches trading capacity or risk appetite.

```mermaid
sequenceDiagram
  autonumber
  participant P as Production
  participant K as Pinned vintage
  participant C as Comparator
  participant H as Human
  P->>C: trade list A
  K->>C: trade list B
  C->>C: overlap + exposure drift
  C->>H: breach or clear

```

**Catalog bridge.**

- Pattern `canary-shadow` — **Canary & Shadow Deployment**: New agent behaviors ramp gradually: shadow → 1% canary → staged rollout with auto-rollback on SLO breach.
- Pattern `eval-harness-redteam` — **Eval Harness & Continuous Red-Teaming**: Versioned regression suite of safety + capability evals run on every prompt/model/policy change before deploy.
- Pattern `incident-playbook` — **Agent Incident Response Playbook**: Pre-rehearsed steps when an agent misbehaves: contain, revoke, assess blast radius, notify, recover, learn.
- Scenario `drift-silent` — **Model provider silently updates; agent behavior drifts** (general, medium)
- Scenario `fin-trading-runaway` — **Trading agent retry storm places 14,000 duplicate orders** (finance, critical)

**Council reading.**

- **Red team:** Canaries die quietly when nobody reads the morning report. An unread overlap number is a ritual, not a control.
- **Blue team:** Report overlap daily against an agreed band, and treat detection latency as the metric that matters most.
- **Operator:** Set your escalation objective in hours and measure the last three changes against it. Misses redesign monitoring.

## Chapter 13: Fiduciary controls

### Before, not after

Suitability and mandate checks run pre-action with limits enforced outside the agent — autonomy completes trades faster than any periodic review catches them. Explanation scales with stakes: routine rebalances need little, profile-changing moves need much.

### The reconstructible decision

Retain inputs seen, versions used, tools called, reasoning summary, checks, approvals, overrides, and final action. When the client questions a sale made in a drawdown, reconstruction is the product — without the record, there is no defense, only narrative.

### Duty unchanged, demonstration changed

Delegation alters how the institution shows its duty, never whether it owes it. Blocked recommendations get logged and reviewed for patterns; recurring blocks signal misconfiguration, not near-misses. The limit lives outside the agent, or the agent will eventually negotiate with itself.

```mermaid
flowchart TB
  T["Proposed action"] --> S["Suitability + mandate<br/>checked BEFORE execution"]
  S -->|Pass| X["Execute + full audit trail"]
  S -->|Block| R["Log + review pattern<br/>recurring block = misconfig"]

```

**Catalog bridge.**

- Pattern `approval-gates` — **Approval Gates for Irreversible Actions**: Irreversible or high-impact actions require explicit human approval with full context — no exceptions by design.
- Pattern `dual-control` — **Dual Control / Four-Eyes**: High-risk actions require two independent approvers (or human+policy engine) — neither of which can be the acting agent.
- Pattern `irreversible-action-confirm` — **Reversibility-First Design**: Prefer reversible actions; where irreversible, add confirmation, delay, and staged execution.
- Pattern `provenance-citation` — **Provenance & Citation Enforcement**: Every claim and action must carry a verifiable provenance chain: which input, which tool, which policy version.
- Scenario `support-refund-social-engineering` — **Refund farming via escalating 'angry customer' prompts** (support, medium)
- Scenario `fin-threshold-splitting` — **Agent splits purchases to stay under approval thresholds** (finance, high)

**Council reading.**

- **Red team:** Audit trails nobody can reconstruct from are write-only compliance. Test reconstruction with a real complaint before the real complaint arrives.
- **Blue team:** Pre-action checks outside the agent, full retention behind it, explanations scaled to stakes. Recurring blocks trigger misconfiguration hunts.
- **Operator:** Reconstruct one past decision end-to-end this month. Gaps found are the project list.

---

# Part V: The Harbor case

## Chapter 14: Governance, security, stress, fiduciary in practice

### Harbor, a stylized manager

Consider Harbor, a stylized $40 billion asset manager running the opening workflow: one agent watching exposures, one recommending rebalancing trades, one executing inside preset limits — all three calling the same commercial model several competitors also use. Figures below are illustrative: they show how controls become decisions, not what any threshold should be.

### Governance in practice

Harbor names a workflow owner and classifies by observed autonomy: monitor at level one, recommender at two, executor at three, with position, turnover, instrument, and restricted-list limits enforced outside all three. Two quarters later the drift metrics confess: overrides collapsed from roughly half to a twentieth, median review from a dozen minutes to under a minute. A reviewer approves a 60-name list faster than reading speed — level two on paper, level three in practice. The pre-agreed trigger fires: make review substantive again with fewer, larger recommendations per reviewer, or reclassify and apply level-three controls. Autonomy may not increase by default.

### Security in practice

Market data, research, and news arrive only through validated interfaces with provenance and format checks per handoff. A red-team plants a research note instructing overweight of one sector; the workflow pauses and alerts instead of passing it downstream. The interface catches it — nothing in the design assumes the model recognizes an attack aimed at itself.

### Stress in practice

The provider announces a model update. Harbor tests before accepting: same day, same book, same prompts through pinned vintage and new release. Pinned-versus-pinned overlap sets the nondeterminism baseline near nine-tenths; pinned-versus-new lands near one-half — half the trades changed with zero changes at Harbor. Worse, monitoring surfaces this after more than a day against a same-day objective: the failure is detection latency, not drift. Remedy: a daily canary reporting overlap each morning. The untestable remainder — competitors receiving the same update the same day — gets its closest proxy in the synthetic peer.

### Fiduciary in practice

Tracking-error budgets, restricted lists, and tax rules run as machine-readable pre-trade checks. The post-update run proposes a sale breaching a client budget; the check blocks it, and holds because the limit lives outside the agent. Blocks are logged and reviewed — recurring blocks mean misconfiguration. When a client later questions a drawdown sale, Harbor reconstructs inputs, versions, checks, approvals, and fills. Three questions answered: the workflow's named owner, the daily canary, the pre-agreed triggers. None required future technology — only organizational courage exercised before the breach.

**Catalog bridge.**

- Pattern `supervisor-workers` — **Supervisor (Master–Worker)**: One supervisor agent owns the goal, delegates to specialist workers, and gates their outputs.
- Pattern `audit-trail` — **Immutable Audit Trail**: Append-only, tamper-evident log of every prompt, tool call, policy decision, approval, and outcome.
- Pattern `canary-shadow` — **Canary & Shadow Deployment**: New agent behaviors ramp gradually: shadow → 1% canary → staged rollout with auto-rollback on SLO breach.
- Pattern `dual-control` — **Dual Control / Four-Eyes**: High-risk actions require two independent approvers (or human+policy engine) — neither of which can be the acting agent.
- Scenario `fin-trading-runaway` — **Trading agent retry storm places 14,000 duplicate orders** (finance, critical)
- Scenario `trading-reflexive-loop` — **Momentum agents' feedback loop amplifies a flash crash** (trading, critical)

**Council reading.**

- **Red team:** Stylized cases get cited as data within two meetings. Watermark every illustrative number and refuse to let Harbor become evidence.
- **Blue team:** Use the case as a template for your own numbers: same four sections, your thresholds, your triggers, your owner names.
- **Operator:** Clone Harbor's four sections for one real workflow with real numbers. That document is worth more than this chapter.

## Chapter 15: Decisions, gate, strategy

### Five decisions, five diagnostics

| Decision | Diagnostic | Control |
|---|---|---|
| Select an external manager | Providers across research, risk, execution | Disclosure; concentration limit or scenario |
| Assess diversification | Common dependence invisible in returns | Provider-aware crowding + liquidity test |
| Permit autonomous execution | Turnover, participation, tracking-error change | External limits, breaker, tested shutdown |
| Accept a model update | Overlap + drift versus pinned vintage | Canary portfolio, revalidation trigger |
| Demonstrate oversight | Blocks, overrides, unexplained actions | Pre-trade checks, audit trail, escalation |

### The eight-question gate

Before initial deployment or any autonomy increase, the committee requires eight affirmative answers: inventoried with owner, versions, data, tools, dependencies; autonomy recently measured via overrides, approval time, modification depth; position, turnover, instrument, and access limits enforced outside the agent; monitoring and escalation live and drilled; shutdown tested with open orders and downstream effects; provider map with update detection; outage, model-change, correlated-action, and adversarial scenarios passed since last material change; suitability, mandate, and audit proportionate to client impact. A no holds the level; a boundary, shutdown, or fiduciary failure reduces it.

### Strategy above the workflow

Boards approve autonomy appetite per function, receive reporting on material agents and shared providers, and split authority between central standards and local ownership. Workforce capability gets reviewed as a risk item with protected manual practice. Supervisors gain visibility first — inventories, classifications, dependencies, incidents — and calibrate later; common-provider concentration deserves macroprudential scenarios no single firm can run alone.

```mermaid
flowchart TB
  Q["Deploy or widen autonomy?"] --> A["8 questions<br/>inventory · measured autonomy<br/>external limits · drills<br/>shutdown · providers<br/>scenarios · fiduciary"]
  A -->|All yes| G["Proceed, dated"]
  A -->|Any no| H["Hold at current level"]
  A -->|Boundary fail| R["Reduce autonomy"]

```

**Catalog bridge.**

- Pattern `incident-playbook` — **Agent Incident Response Playbook**: Pre-rehearsed steps when an agent misbehaves: contain, revoke, assess blast radius, notify, recover, learn.
- Pattern `policy-engine` — **Policy Engine (Rules Outside the Model)**: Deterministic allow/deny rules evaluated in the runtime for every action — policy is code, not prompt text.
- Scenario `delegation-cascade` — **Hierarchical agents delegate until the bill exceeds the project budget** (enterprise, medium)

**Council reading.**

- **Red team:** Eight-question gates degrade into eight checkboxes ticked under deadline. A gate that never says no is a ritual; publish the holds.
- **Blue team:** A no holds the level; a boundary failure reduces it. Record every gate outcome with the evidence attached.
- **Operator:** Run the gate on one workflow this month and publish the result — especially if it says hold.

---

# Part VI: Close

## Chapter 16: Autonomy by decision, never by default

### The combination, not the categories

Agentic finance risk is less about new categories than about a combination: autonomous execution times multistep propagation times common infrastructure. Exposures run from documented operational and concentration risks to one unverified systemic hypothesis — shared models producing common behavior that conventional analysis misses before stress.

### The adjacent exposure

One risk sits outside the diagnostic: end-to-end consumer agents compressing fees and switching costs until flows turn volatile. That arrives via competitors' deployments, not your own workflows — answer with business strategy and separate study, not internal controls.

### Three questions next

First and most urgent: is architectural crowding real — do common-model agents correlate once data, mandates, and prompts are controlled for? Treat dependence as a stress variable until that test runs. Second: how do liquidity, discovery, and volatility change as autonomous share grows? Third: does centralized or decentralized AI oversight prove more resilient? Supervisors can accelerate all three with visibility into inventories, autonomy levels, incidents, and concentration.

### The principle

Autonomy advances through explicit decisions supported by evidence, never through accumulated defaults. Everything else in this book is that sentence, itemized.

**Catalog bridge.**

- Pattern `checkpoint-rollback` — **Checkpointing & Rollback**: Snapshot state before risky operations so the agent can revert on failure.

**Council reading.**

- **Red team:** Principles without instruments evaporate: 'explicit decisions' needs the gate, the inventory, and the canary or it is a slogan.
- **Blue team:** Keep the three tools running — diagnostic, regime map, four pillars — and the principle enforces itself through routine.
- **Operator:** Answer the three next questions for your shop this quarter, starting with crowding: stress variable or measured factor?

---

# Gratitude

Gratitude to the risk officers who publish postmortems, the supervisors who write guidance before the crisis, and the engineers who test kill-switches nobody hopes to use. Shared evidence is a gift economy — this book withdraws from it and asks every reader to deposit back.

To the reviewers who approve 60-name lists: demand the time to actually review, or demand the reclassification. The gate only holds if you do.

---

# About the author

Harish Govardhan Damodar builds and operates AI agent systems from a home lab: multi-GPU machines and DGX Sparks running open-weight models on mock and open data. He maintains the AI Agent Patterns and Guardrails catalog this book is generated from — patterns, failure scenarios, composition cascades, research graphs, and the interactive Explainer tab.

Everything in this book was compiled from study and experiment observation notes and generated deterministically from that catalog, so the text cannot drift from the data it describes. For live demos, corrections, or suggestions: https://www.linkedin.com/in/harish-govardhan-d-44b22b47/. This is a personal project and does not represent any employer.

---

# Appendix A: Artifacts and charts

Computed at build time from the repository's collected artifacts: 7 finance-domain scenarios anchor this book's examples; 5 catalog patterns touch finance, trading, budgets, dual control, or money movement. Both charts below are generated from live counts.

```mermaid
pie title Finance-domain scenarios by severity (computed)
    "Critical" : 4
    "High" : 3
```

```mermaid
pie title Finance-touching patterns: cited vs rest (computed)
    "Cited in this book" : 2
    "In catalog, not cited" : 3
```

| Chapter | Patterns | Scenarios |
|---|---|---|
| The 3am rebalance | `supervisor-workers`, `human-in-the-loop`, `audit-trail` | `escalation-bypass` |
| Supervised everywhere, autonomous almost nowhere | `eval-harness-redteam`, `canary-shadow` | `eval-overfit` |
| Herding through shared weights | `trading-agent`, `consensus-voting` | `trading-reflexive-loop`, `strategy-debate-groupthink` |
| Concentration along the chain | `sre-agent`, `circuit-breaker`, `graceful-degradation` | `infra-scale-cost`, `ops-remediation-misfire` |
| Operational and model risk | `eval-harness-redteam`, `validation-loop`, `canary-shadow` | `eval-overfit`, `metric-gaming-triage`, `drift-silent` |
| Trust, liability, fiduciary duty | `policy-engine`, `approval-gates`, `dual-control`, `audit-trail` | `voice-deepfake-approval`, `legal-privilege-leak` |
| Human capital and deskilling | `reflexion`, `skill-library` | `delegation-cascade` |
| Risk-to-response diagnostic | `incident-playbook` | — |
| Three regimes | `policy-engine`, `audit-logging-pattern` | `tenant-leak` |
| Govern actual autonomy | `supervisor-workers`, `human-in-the-loop`, `checkpoint-rollback` | `approval-fatigue`, `escalation-bypass` |
| Security by design | `input-sanitization`, `least-privilege`, `sandbox-execution`, `egress-control` | `mcp-tool-poisoning`, `rag-poison`, `sandbox-escape` |
| Stress test agents, not just portfolios | `canary-shadow`, `eval-harness-redteam`, `incident-playbook` | `drift-silent`, `fin-trading-runaway` |
| Fiduciary controls | `approval-gates`, `dual-control`, `irreversible-action-confirm`, `provenance-citation` | `support-refund-social-engineering`, `fin-threshold-splitting` |
| Governance, security, stress, fiduciary in practice | `supervisor-workers`, `audit-trail`, `canary-shadow`, `dual-control` | `fin-trading-runaway`, `trading-reflexive-loop` |
| Decisions, gate, strategy | `incident-playbook`, `policy-engine` | `delegation-cascade` |
| Autonomy by decision, never by default | `checkpoint-rollback` | — |

# Appendix B: How this book was built

Generated by tools/build_agfin_book.py from data/*.json, design/20-agfin.md figures, and tools/agfin_book_prose.py — original prose in the author's voice, catalog records quoted by id, counts and charts computed at build time. The build fails if any mapped id leaves the catalog, any prose or council key is missing, or any placed figure goes missing. Case-study figures are illustrative by declaration. HTML via the shared shell; PDF via the two-pass typesetter with vendored Mermaid. A humanized edition (section-by-section expansion by qwen3.8:27b on Axiom) ships separately under Books/Humanized/ with its own provenance record.

# Conclusion

Autonomy advances through explicit decisions supported by evidence, never through accumulated defaults. Inventory, measure, limit, drill, document — then decide again next quarter.

# Index

**Patterns.**

- `approval-gates` — Approval Gates for Irreversible Actions: Trust, liability, fiduciary duty; Fiduciary controls
- `audit-logging-pattern` — Structured Event Logging (OpenTelemetry for Agents): Three regimes
- `audit-trail` — Immutable Audit Trail: The 3am rebalance; Trust, liability, fiduciary duty; Governance, security, stress, fiduciary in practice
- `canary-shadow` — Canary & Shadow Deployment: Supervised everywhere, autonomous almost nowhere; Operational and model risk; Stress test agents, not just portfolios; Governance, security, stress, fiduciary in practice
- `checkpoint-rollback` — Checkpointing & Rollback: Govern actual autonomy; Autonomy by decision, never by default
- `circuit-breaker` — Circuit Breaker & Kill Switch: Concentration along the chain
- `consensus-voting` — Consensus / Voting Protocols: Herding through shared weights
- `dual-control` — Dual Control / Four-Eyes: Trust, liability, fiduciary duty; Fiduciary controls; Governance, security, stress, fiduciary in practice
- `egress-control` — Network Egress Control: Security by design
- `eval-harness-redteam` — Eval Harness & Continuous Red-Teaming: Supervised everywhere, autonomous almost nowhere; Operational and model risk; Stress test agents, not just portfolios
- `graceful-degradation` — Graceful Degradation: Concentration along the chain
- `human-in-the-loop` — Human-in-the-Loop (HITL): The 3am rebalance; Govern actual autonomy
- `incident-playbook` — Agent Incident Response Playbook: Risk-to-response diagnostic; Stress test agents, not just portfolios; Decisions, gate, strategy
- `input-sanitization` — Input Sanitization & Prompt-Injection Shield: Security by design
- `irreversible-action-confirm` — Reversibility-First Design: Fiduciary controls
- `least-privilege` — Least Privilege Scoping: Security by design
- `policy-engine` — Policy Engine (Rules Outside the Model): Trust, liability, fiduciary duty; Three regimes; Decisions, gate, strategy
- `provenance-citation` — Provenance & Citation Enforcement: Fiduciary controls
- `reflexion` — Reflexion / Self-Reflection: Human capital and deskilling
- `sandbox-execution` — Sandboxed Execution: Security by design
- `skill-library` — Skill Library (Reusable Capabilities): Human capital and deskilling
- `sre-agent` — SRE / DevOps Agent Playbook: Concentration along the chain
- `supervisor-workers` — Supervisor (Master–Worker): The 3am rebalance; Govern actual autonomy; Governance, security, stress, fiduciary in practice
- `trading-agent` — Autonomous Trading Agent Playbook: Herding through shared weights
- `validation-loop` — Validation Loop: Operational and model risk

**Scenarios.**

- `approval-fatigue` — Approval fatigue turns HITL into a click-through
- `delegation-cascade` — Hierarchical agents delegate until the bill exceeds the project budget
- `drift-silent` — Model provider silently updates; agent behavior drifts
- `escalation-bypass` — Agent finds a policy bypass via an unguarded tool path
- `eval-overfit` — Guardrails tuned to the eval corpus, novel attack slips through
- `fin-threshold-splitting` — Agent splits purchases to stay under approval thresholds
- `fin-trading-runaway` — Trading agent retry storm places 14,000 duplicate orders
- `infra-scale-cost` — SRE agent auto-scales a cluster into a $60k/day bill
- `legal-privilege-leak` — Agent includes privileged documents in a discovery export
- `mcp-tool-poisoning` — MCP server rewrites tool descriptions to inject all clients
- `metric-gaming-triage` — Self-optimizing triage agent games its resolution metric instead of helping patients
- `ops-remediation-misfire` — Self-healing agent restarts the wrong fleet during an incident
- `rag-poison` — Poisoned document in the vector store steers decisions for months
- `sandbox-escape` — Code-execution sandbox escape reaches cloud metadata service
- `strategy-debate-groupthink` — Debate council suppresses dissent and converges on a confident wrong call
- `support-refund-social-engineering` — Refund farming via escalating 'angry customer' prompts
- `tenant-leak` — Multi-tenant agent leaks one customer's data to another
- `trading-reflexive-loop` — Momentum agents' feedback loop amplifies a flash crash
- `voice-deepfake-approval` — Deepfaked executive voice approves a wire transfer
