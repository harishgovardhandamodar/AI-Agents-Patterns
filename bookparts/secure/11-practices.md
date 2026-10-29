# Part XI: Best-Practice Checklists

## Chapter 83 (Builder Checklist)

Ship nothing without these twelve: asset inventory written; boundaries drawn and logged; least-privilege grants, task-scoped; action gates on irreversible steps with evidence packs; budgets on task, rate, and fleet; provenance labels surviving the pipeline; secrets out of prompts; memory scoped by principal; delegation depth capped; kill switch installed and tested; attack battery green on the shipping versions; SBOM generated. Each item maps to a chapter and a pattern ID — the checklist is the book compressed to one page.

Automate the checklist into the release gate. Manual checklists decay into skipped steps under deadline pressure; the gate that blocks promotion on a red item does not get tired. Exceptions expire — a shipped exception without a date is a removed control.

```mermaid
flowchart TD
    R[Release] --> C{Twelve items green?}
    C -->|yes| S[Ship]
    C -->|no| X[Blocked or expiring exception]
```
<!-- fig: Builder release gate -->

### Red-team counsel

**Red-team lead.** I check which checklist items are manual, because manual under deadline means skipped.

**Detection engineer.** I verify gate outcomes in production, because release-time green and runtime green differ.

**Policy architect.** I automate the list and expire the exceptions. Checklists that rely on diligence rely on luck.

**Incident commander.** I pull the release checklist for the incident's version, because the skipped item is usually on it.

## Chapter 84 (Deployer Checklist)

Deploy nothing without these ten: versions pinned by hash; cohort rollout with canary analysis; monitoring baselines per shape; tripwires and canaries live; log pipeline append-only with separated retention; backup and rollback rehearsed; on-call staffed with switch authority; disclosure templates and clocks ready; vendor notification paths tested; first-five-actions card per shape posted. Deployment is when theoretical controls meet real traffic — the checklist is the meeting agenda.

Rehearse the checklist, not just read it. The restore drill, the halt drill, and the disclosure drill each run on schedule, and drill findings enter the backlog like any defect. A deployer who has never pulled the switch will hesitate when seconds matter.

```mermaid
flowchart LR
    D[Deploy] --> R[Rehearsed: halt, restore, disclose]
    R --> M[Monitored per shape]
    M --> O[On-call with authority]
```
<!-- fig: Deployer readiness in three lines -->

### Red-team counsel

**Red-team lead.** I attack fresh deployments first, because readiness checklists are read after launch, not before.

**Detection engineer.** I confirm monitoring covers the new shape before traffic does. Gaps at launch are permanent until someone complains.

**Policy architect.** I require drill currency for deploy authority. Unrehearsed deployers do not deploy.

**Incident commander.** I ask for the drill record alongside the deploy record. Both predict the response.

## Chapter 85 (Operator Checklist)

Operate nothing without these eight, checked every shift or every day: fleet enumerated with versions; burn within budget with acceleration flat; gate latency healthy (fast approvals investigated); canaries untripped; log pipeline gap-free; assumption tripwires quiet; vendor and tool versions unchanged; open exceptions still valid. Operations is where controls meet entropy — the checklist is the daily proof they still hold.

Escalate checklist failures as incidents, not tickets. A tripped canary, a gap in logs, or an expired exception is the response process starting, not the maintenance queue growing. The operator's job is to notice early; the checklist decides what early means.

```mermaid
flowchart TD
    S[Shift start] --> C{Eight items hold?}
    C -->|yes| O[Operate]
    C -->|no| I[Incident process starts]
```
<!-- fig: Daily proof the controls hold -->

### Red-team counsel

**Red-team lead.** I operate in the gaps between checks, so I study your checklist cadence the way you study mine.

**Detection engineer.** I automate the eight items. Manual daily checks become weekly within a quarter.

**Policy architect.** I treat checklist failures as incidents by policy, because tickets age and incidents get owners.

**Incident commander.** I review checklist history at every incident kickoff. The missed check is usually recent.

## Chapter 86 (Executive Checklist)

Govern nothing without these six, reviewed quarterly: risk ledger current with owners and expiries; red-team cadence funded and findings closing; incident metrics trending (time to contain, restore, disclose); vendor commitments current; regulatory obligations mapped per domain; security budget tracking risk, not incidents. Executives do not operate controls — they ensure controls are operated, funded, and honest.

Ask for evidence, not assurance. Green dashboards without drill records, finding-closure rates, and exception expiries are reassurance theater. The executive question that matters most is the simplest: show me the last control that failed and what changed because of it.

```mermaid
flowchart LR
    E[Quarterly review] --> E1[Evidence, not assurance]
    E1 --> F[Findings closing?]
    F --> B[Budget tracks risk?]
```
<!-- fig: Executive oversight in three questions -->

### Red-team counsel

**Red-team lead.** I count on executive attention following incidents, not preceding them. Prove me wrong on a schedule.

**Detection engineer.** I report metrics that decide funding: closure rates, drill results, exception ages.

**Policy architect.** I translate risk into budget lines, because unfunded controls are wishes.

**Incident commander.** I brief executives with facts and clocks, never adjectives. Trust is built between incidents.

## Chapter 87 (Secure Defaults)

Defaults decide the posture of everyone who never reads this book: deny-by-default egress, least-privilege tool grants, approval gates on irreversible acts, budget caps on, provenance labels on, memory scoped, logging on, kill switch installed, updates pinned. The `structured-output`, `idempotency-keys`, and `uncertainty-abstention` patterns complete the set — predictable outputs, safe retries, honest doubt.

Ship the secure configuration as the default configuration, and make insecurity the option that requires effort and sign-off. Every default that favors convenience over security will be inherited by every deployment that never customizes it — which is most of them.

```mermaid
flowchart TD
    D[Default config] --> S{Secure out of the box?}
    S -->|yes| U[Most deployments safe]
    S -->|no| V[Most deployments exposed]
```
<!-- fig: Defaults decide the fleet posture -->

### Red-team counsel

**Red-team lead.** I never attack hardened deployments first. Defaults tell me who hardened and who installed.

**Detection engineer.** I audit defaults on install, because drift starts from whatever shipped.

**Policy architect.** I make insecurity require sign-off. Friction belongs on the dangerous path.

**Incident commander.** I check defaults first in new deployments, because nobody hardened what nobody configured.

## Chapter 88 (Review Cadence)

Everything rots; schedule the renewal: threat models per major flow annually; assumption ledger quarterly for load-bearing items; grant inventories with dependency updates; harness batteries on every layer change; benchmarks rebalanced yearly; red-team scope rotated quarterly; drill calendar monthly; policy rules reviewed with code. The cadence is the control — without dates, review is intention.

Calendar the cadence in the same system as releases, because review that lives in a separate tracker dies in it. Missed reviews escalate like missed SLAs: visible, owned, and caught up. A control whose last review predates the current team is folklore.

```mermaid
flowchart LR
    R[Review calendar<br/>with releases] --> M{Missed?}
    M -->|yes| E[Escalate like SLA breach]
    M -->|no| C[Controls stay current]
```
<!-- fig: Review cadence as a control -->

### Red-team counsel

**Red-team lead.** I age my attacks to your review cycle. Stale reviews mean my old tricks work again.

**Detection engineer.** I track review currency per control. Expired review is a finding about the control.

**Policy architect.** I put reviews on the release calendar. Separate trackers are where reviews go to die.

**Incident commander.** I check review dates during scoping. The stale control is a usual suspect.

## Chapter 89 (Training the Humans)

Humans are the final gate and the favorite target: approval reviewers who click through, operators who misread alerts, executives who fund theater. Train each role on its failure mode — reviewers on urgency manipulation and evidence reading, operators on alert triage and switch authority, executives on evidence versus assurance. Phish the approvers the way attackers will, then train the misses without punishment.

Measure training by behavior change, not completion rates. Simulated attacks that get reported, gates that slow under urgency, alerts triaged correctly at 3 a.m. — these are the metrics. Training that everyone completes and nobody applies is compliance overhead that breeds contempt for the real thing.

```mermaid
flowchart TD
    T[Role-based training] --> S[Simulated attacks]
    S --> M{Behavior changed?}
    M -->|yes| K[Keep + advance]
    M -->|no| R[Retrain differently]
```
<!-- fig: Training measured by behavior -->

### Red-team counsel

**Red-team lead.** I train your humans too, with real urgency and fake authority. The ones who report me are the controls that work.

**Detection engineer.** I track report rates on simulations. Silence is the metric that matters.

**Policy architect.** I train to failure modes, not policies. Nobody under attack recites the manual.

**Incident commander.** I debrief human performance without blame, because blamed humans stop reporting.

## Chapter 90 (Red-Team Counsel: Best Practices)

**Red-team lead.** I read this part as the list of things that make my job hard: release gates that block, rehearsed deployers, daily checklists that page, executives who ask for evidence, secure defaults, review calendars, trained humans. My standing objection is checklist compliance without checklist operation. Before the next deploy, verify one checklist item in production, not on paper.

**Detection engineer.** I read this part as automation targets: gates, daily checks, baselines, drill telemetry, behavior metrics. My standing objection is manual diligence as a strategy. Before the next deploy, automate one daily check.

**Policy architect.** I read this part as my operating system: expiries on everything, evidence over assurance, friction on the dangerous path. My standing objection is policy nobody can operate at 3 a.m. Before the next deploy, simplify one rule.

**Incident commander.** I read this part as readiness proof: drill records, first-action cards, switch authority, disclosure templates. My standing objection is readiness claimed but never rehearsed. Before the next deploy, pull one switch on purpose.

```mermaid
flowchart LR
    B[Best practices] --> G[Gates that block]
    G --> R[Rehearsal that proves]
    R --> E[Evidence that funds]
```
<!-- fig: Practices as gates, rehearsal, evidence -->
