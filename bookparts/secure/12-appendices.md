# Part XII: Appendices and Closing

## Chapter 91 (Reading the Incident Register)

Appendix A lists fourteen documented events with dates, vectors, and statuses — confirmed, reported, or class. Read confirmed entries as ground truth for controls: each one anchors at least one chapter's recommendation. Read reported entries as probable truth with unverified details: the shape is instructive, the specifics are not citable. Read class entries as standing threats, not history: they describe what keeps happening, not what once happened.

Use the register to calibrate, not to predict. The next incident will not match an entry exactly; it will rhyme with two of them. When it does, the register gives you the response lineage — what worked last time against this shape — which is faster than first-principles thinking at 3 a.m.

```mermaid
flowchart LR
    R[Register entry] --> S{Status?}
    S -->|confirmed| C[Ground truth for controls]
    S -->|reported| P[Probable shape, not citable]
    S -->|class| T[Standing threat]
```
<!-- fig: How to read each register status -->

### Red-team counsel

**Red-team lead.** I read your register as the set of shapes you respect. The unlisted shape is where I work.

**Detection engineer.** I convert register entries into detections, starting with confirmed, then class.

**Policy architect.** I require new controls to cite register lineage or fresh reasoning. Both are fine; neither is optional.

**Incident commander.** I match live incidents to register entries early, because lineage accelerates response.

## Chapter 92 (Reading the Control Map)

Appendix B maps the catalog's safety patterns to the controls they carry — twenty-seven patterns, each with its protections. Read it as the shopping list for the checklists in Part XI: every checklist item traces to a pattern here, and every pattern traces to chapters that explain it. A control without a pattern is custom work; custom work needs custom testing.

Mind the map's boundary: it covers catalogued controls, not your deployment's specifics. Your grant scopes, gate thresholds, and budget numbers live in your policy code (Chapter 80), not in this appendix. The map tells you what exists; your configuration tells you what holds.

```mermaid
flowchart LR
    B[Appendix B map] --> C[Checklist items]
    C --> P[Pattern chapters]
    P --> Y[Your policy numbers]
```
<!-- fig: From map to checklist to configuration -->

### Red-team counsel

**Red-team lead.** I read control maps for the gaps between patterns, because coverage lists always have seams.

**Detection engineer.** I verify mapped controls in production. Mapped is not deployed.

**Policy architect.** I keep the map current with the catalog. Stale maps mislead systematically.

**Incident commander.** I use the map to find adjacent controls when one fails, because failures cascade across gaps.

## Chapter 93 (Reading the Scenario Index)

Appendix C indexes all fifty-four catalog scenarios by domain and severity. Read it as the rehearsal menu: critical scenarios first, your domains second, everything else in rotation. Each scenario drills a shape from this book — injection, deputy confusion, cascade, exfiltration — against your actual deployment, not a generic lab.

Weight rehearsal by the index: severity sets priority, domain sets relevance, and your incident history sets the tiebreak. A scenario rehearsed is a response pre-decided; a scenario merely read is a response improvised. The index turns the catalog from reference material into a training program.

```mermaid
flowchart TD
    I[54 scenarios] --> S{Severity?}
    S -->|critical| F[Rehearse first]
    S -->|other| D{Your domain?}
    D -->|yes| R[Rehearse in rotation]
    D -->|no| O[Read for awareness]
```
<!-- fig: Scenario index as rehearsal menu -->

### Red-team counsel

**Red-team lead.** I read scenario indexes as rehearsal schedules, which tell me which shapes you practice and which you merely read about.

**Detection engineer.** I instrument rehearsals, because drill telemetry is the cheapest detection calibration available.

**Policy architect.** I mandate critical-scenario rehearsal per domain. Unrehearsed criticals are accepted incidents.

**Incident commander.** I pull the scenario matching the incident first, because someone already thought about this shape.

## Chapter 94 (Glossary)

Principal: anyone or anything the system answers to. Trust boundary: a line across which claims are re-checked. Deputy: an agent acting on another's authority. Provenance: the source-and-history label that travels with data. Canary: a planted fact whose use proves misuse. Quorum: agreement designed against adversaries. Cascade: a local failure that amplifies across consumers. Bulkhead: isolation that bounds blast radius. Fail closed: deny when uncertain. Generation: a named, scoped, retired agent run. SBOM: the enumerated bill of agent-system materials.

Use these meanings when operating this book's controls. Teams that share vocabulary respond faster, because the incident call spends no time negotiating what words mean. Pin the glossary to the onboarding path for every role in Part XI.

```mermaid
flowchart LR
    G[Shared glossary] --> F[Faster incident calls]
    F --> O[Onboarding path]
    O --> G
```
<!-- fig: Vocabulary as response infrastructure -->

### Red-team counsel

**Red-team lead.** I exploit vocabulary gaps between teams, because the handoff nobody names is the handoff nobody guards.

**Detection engineer.** I write alerts in glossary terms, so the page means the same thing to everyone it wakes.

**Policy architect.** I define terms in policy, not just here. Enforceable language is defined language.

**Incident commander.** I open incident calls with term checks on new teams. Thirty seconds of vocabulary saves thirty minutes of confusion.

## Chapter 95 (The Security Contract)

This book makes one offer: enumerate what matters, bound what acts, verify what claims, rehearse what fails — and no single failure becomes a catastrophe. The contract has four clauses corresponding to the four response questions: assets named before controls funded; authority bounded before capabilities granted; claims verified before actions taken; failures rehearsed before incidents arrive. Sign it by operating it, not by approving it.

The contract is never fulfilled, only maintained. Attackers learn, versions change, teams turn over, and every control in this book decays toward theater without the cadences of Part XI. Maintenance is the entire job after day one — the threat model updated, the ledger reviewed, the battery run, the drill executed, the exception expired.

```mermaid
flowchart TD
    C[Contract] --> A[Assets named]
    C --> B[Authority bounded]
    C --> V[Claims verified]
    C --> R[Failures rehearsed]
    A --> M[Maintained, never finished]
    B --> M
    V --> M
    R --> M
```
<!-- fig: The four-clause security contract -->

### Red-team counsel

**Red-team lead.** I accept this contract on the attacker's terms: I will test every clause continuously, and I will collect on every lapse.

**Detection engineer.** I instrument the contract: named, bounded, verified, rehearsed — each with a metric that pages.

**Policy architect.** I renew the contract on schedule. Expired maintenance is breach of contract with yourself.

**Incident commander.** I enforce the contract under fire, because incidents are when clauses get skipped and when they matter most.

## Chapter 96 (Red-Team Counsel: The Whole Book)

**Red-team lead.** I read all ninety-six chapters as one engagement plan. The threat model tells me what to steal, the prompt layer how to phrase it, the tool layer what authority to borrow, memory where to persist, swarms how to multiply, deployments where to land, domains what to price, detection what to evade, response how fast I must move, governance what paperwork to ignore, checklists what you verify, and the appendices where your rehearsals stop. My final objection is the belief that reading this book is the work. Before the next deploy, hire someone to do to you what I described.

**Detection engineer.** I read all ninety-six chapters as telemetry requirements: principal tags on everything, traces across handoffs, baselines per cohort and shape, canaries in every tier, drill metrics trending, review currency tracked. My final objection is the unread dashboard. Before the next deploy, confirm one human queries each boundary log weekly.

**Policy architect.** I read all ninety-six chapters as one policy codebase: harness-enforced precedence, task-scoped grants, versioned prompts, attributable spawning, pre-authorized containment, readable owned rules. My final objection is the policy nobody can operate at 3 a.m. Before the next deploy, simplify the rule the on-call engineer fears most.

**Incident commander.** I read all ninety-six chapters as the response I want: kill switches that work, first-action cards per shape and domain, sealed evidence, accurate disclosure, verified recovery, published postmortems. My final objection is the plan nobody rehearsed. Before the next deploy, run the whole chain once — switch, restore, disclose — and fix what it finds.

```mermaid
flowchart LR
    B[96 chapters] --> M[One engagement plan]
    M --> T[Telemetry requirements]
    T --> P[Policy codebase]
    P --> R[Response wanted]
```
<!-- fig: The whole book from the attacker's side -->
