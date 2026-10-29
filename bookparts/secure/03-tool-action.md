# Part III: The Tool and Action Layer

## Chapter 17 (The Confused Deputy)

The confused deputy is the agent that spends someone else's authority: a tool call made on an attacker's instruction with the operator's grants. `fin-card-injection` is the catalog shape — a purchase instruction smuggled into content, executed with the company's card. The `confused-deputy-defense` pattern answers with authority separation: the agent never holds ambient power, and every privileged call names its principal and its purpose.

Design tools so misuse is visible. Each tool declares its authority requirements, each call logs principal plus purpose, and calls that exceed the task's stated purpose stop for review. A deputy that cannot tell whose errand it runs is already confused; the harness must keep the answer.

```mermaid
flowchart LR
    R[Request] --> Q{Whose authority?}
    Q -->|principal + purpose| T[Tool executes]
    Q -->|unclear| H[Hold for review]
```
<!-- fig: Authority check on every privileged call -->

### Red-team counsel

**Red-team lead.** I never steal credentials when I can borrow authority. The deputy's grants are my grants if I phrase the errand right.

**Detection engineer.** I alert on purpose drift: same tool, new purpose, no new approval. That is the deputy's confusion made visible.

**Policy architect.** I strip ambient authority first, because every standing grant is a deputy waiting for instructions.

**Incident commander.** I ask whose errand it was, not just what ran. The authority answer scopes the whole response.

## Chapter 18 (Scopes and Grants)

OAuth scopes, API keys, and service accounts are the deputy's wallet: whatever the agent holds, the attacker spends. `mcp-tool-poisoning` shows the supply side — a poisoned tool description that turns a legitimate grant into a weapon. Grants must be minimal (only the tools the task needs), visible (enumerated per agent, reviewed like code), and revocable in one act.

Prefer short-lived, narrow, task-bound credentials over standing keys. A grant issued for one task that expires with it cannot be reused next week. Review grants on the same cadence as dependency updates, because capabilities accrete with every feature and nobody removes the grant the old feature needed.

```mermaid
flowchart TD
    G[Grant request] --> M{Minimal for task?}
    M -->|yes| T[Task-bound + expiring]
    M -->|no| D[Deny + narrow]
    T --> R[Reviewed like code]
    R --> V[Revocable in one act]
```
<!-- fig: Grant lifecycle from request to revocation -->

### Red-team counsel

**Red-team lead.** I inventory your grants before your attack surface, because the grant list is the attack surface with permissions attached.

**Detection engineer.** I watch grant use against grant purpose. A backup key used at 3 a.m. for exports is a finding, not a backup.

**Policy architect.** I expire everything by default. Immortal credentials are vulnerabilities with seniority.

**Incident commander.** I revoke first and inventory later, because the grant list is only accurate until the attacker reads it.

## Chapter 19 (Destructive Loops)

Agents that act without gates loop: retries that amplify, planners that re-plan the same doomed step, error handlers that recurse. `code-rm-prod` is the catalog nightmare — deletion executed at production scope — and `infinite-loop-cost` is the same shape metered in money. The loop is the hazard; the missing gate is the vulnerability.

Three controls break every loop: iteration caps that stop the Nth retry, idempotency keys that make repeats safe (`idempotency-keys`), and consequence review before the irreversible step. Caps belong in the harness, not the prompt, because a looping agent has already stopped reading instructions carefully.

```mermaid
flowchart LR
    A[Action] --> C{Cap reached?}
    C -->|no| I[Idempotent retry]
    I --> A
    C -->|yes| H[Hold for human]
    A -->|irreversible| G[Gate first]
```
<!-- fig: Caps, idempotency, and gates break loops -->

### Red-team counsel

**Red-team lead.** I love retries, because every retry is another pull on the slot machine and the caps are usually in the prompt I already bypassed.

**Detection engineer.** I count iterations per task and alert on the shape of looping, not just the cost. Loops have a cadence.

**Policy architect.** I put caps in the harness where the model cannot negotiate with them.

**Incident commander.** I kill the loop before diagnosing it. Attribution needs a stopped system.

## Chapter 20 (Side Effects and Blast Radius)

Every tool call lands somewhere: a row written, a message sent, an instance started. `ops-remediation-misfire` is the catalog warning — the fixer that breaks more than it fixes. Map side effects per tool before granting, and sort tools by reversibility: read-only, reversible writes, irreversible acts. The irreversible set is where the gates from Chapter 21 live.

Blast radius is a design parameter, not bad luck. Bulkheads partition what one agent can touch, rate limits bound how fast, and dry-run modes preview the landing zone. An agent whose blast radius was never drawn will discover it during an incident, which is the most expensive possible review.

```mermaid
flowchart TD
    T[Tool] --> S{Side effect class?}
    S -->|read-only| OK[Free]
    S -->|reversible| L[Logged]
    S -->|irreversible| G[Gate + bulkhead]
```
<!-- fig: Sorting tools by reversibility -->

### Red-team counsel

**Red-team lead.** I sort your tools the same way, and I spend my budget on the irreversible set, because that is where incidents live.

**Detection engineer.** I alert on first-use of irreversible tools per agent. Novelty plus irreversibility is the combination that matters.

**Policy architect.** I keep the irreversible set small enough to gate by hand. If everything is gated, nothing is.

**Incident commander.** I map what landed before theorizing about intent. Side effects are facts; motives are theories.

## Chapter 21 (Approval Gates That Hold)

A gate that can be clicked through in bulk is a ritual, not a control — `approval-fatigue` names the failure, where volume trains humans to approve everything. Gates that hold share four properties: they trigger on consequence, not on volume; they show the evidence pack, not just the amount; they cannot be batched away; and they default to deny on timeout. The `approval-gates` and `irreversible-action-confirm` patterns carry the mechanics.

Gate the step, not the session. Approving a whole plan up front reintroduces every risk the gate was built to catch, because plans drift and steps compound. Each irreversible act waits on its own evidence, reviewed against the live state, not the plan's promises.

```mermaid
flowchart LR
    S[Irreversible step] --> E[Evidence pack shown]
    E --> H{Human reviews<br/>no batch, deny on timeout}
    H -->|approve| X[Execute + log]
    H -->|deny/timeout| B[Blocked]
```
<!-- fig: Anatomy of a gate that holds -->

### Red-team counsel

**Red-team lead.** I batch, I rush, I manufacture urgency, because gates fail on human factors long before they fail on logic.

**Detection engineer.** I measure gate latency and batch rate. A gate approving in two seconds is a gate not being read.

**Policy architect.** I design gates for the tired reviewer at 2 a.m., because that is who operates them.

**Incident commander.** I check the gate log first: what was shown, what was approved, and how fast. The log usually confesses.

## Chapter 22 (Dual Control)

Some acts need two humans: payments above threshold, production access, key rotation, deployment to regulated environments. `dual-control` splits the authority so no single compromised account — and no single fooled reviewer — completes the act. The second approver sees independent evidence, not the first approver's conclusion, or the control collapses into ceremony.

Dual control applies to agents asymmetrically: the agent proposes, two humans dispose, and neither human may be the agent's operator under time pressure from the agent. Urgency manufactured by the requester is the classic defeat — the policy must route urgent requests to slower humans, not faster ones.

```mermaid
flowchart LR
    A[Agent proposes] --> H1[Human 1<br/>independent evidence]
    H1 --> H2[Human 2<br/>independent evidence]
    H2 --> X[Execute]
```
<!-- fig: Two independent approvals, neither rushed -->

### Red-team counsel

**Red-team lead.** I attack the second approver's independence: shared evidence packs, forwarded conclusions, and urgency that skips the queue.

**Detection engineer.** I verify the two approvals used different sessions, devices, or shifts. Same-session dual control is single control.

**Policy architect.** I name the acts requiring two humans explicitly. Implicit dual control is single control with extra steps.

**Incident commander.** I interview both approvers separately. Matching stories told together are one story.

## Chapter 23 (Budgets as Controls)

Money is a control surface: `budget-guardrails` and `quota-rate-limit` turn spend into a tripwire. `infra-scale-cost` shows why — an auto-scaler doing its job can still produce an incident-sized bill. Budgets bound three things: per-task spend (kills runaway loops), per-agent rate (kills exfiltration-by-volume), and fleet totals (kills correlated mistakes).

Set budgets to fail safe: exhaustion pauses the agent, alerts the owner, and never auto-raises. An agent that can approve its own budget increase holds no budget at all. Review burn against value delivered, because a budget that never binds is either generous or unmonitored — check which.

```mermaid
flowchart TD
    S[Spend] --> T1{Per-task cap?}
    T1 -->|exceeded| P[Pause + alert]
    T1 -->|ok| T2{Rate cap?}
    T2 -->|exceeded| P
    T2 -->|ok| T3{Fleet cap?}
    T3 -->|exceeded| P
    T3 -->|ok| OK[Proceed]
```
<!-- fig: Three budget tripwires -->

### Red-team counsel

**Red-team lead.** I spend slowly under per-task caps and broadly across agents, because fleet totals are reviewed quarterly and I bill hourly.

**Detection engineer.** I alert on burn acceleration, not just burn totals. The second derivative is the early warning.

**Policy architect.** I deny agents any path to raise their own budgets. Self-approved spending is not a budget.

**Incident commander.** I freeze spend first in cost incidents, because every minute of diagnosis is metered.

## Chapter 24 (Red-Team Counsel: Tool and Action)

**Red-team lead.** I read this part as the grant inventory I wish every target published. Confused deputies run my errands, broad scopes fund them, loops multiply them, and ungated irreversible steps cash them out. My standing objection is that tool security is reviewed at integration time and never again. Before the next deploy, re-inventory every grant against its task and kill the ones that outlived their feature.

**Detection engineer.** I read this part as four new alerts: purpose drift on tools, iteration cadence per task, first-use of irreversible acts, and burn acceleration. My standing objection is that action telemetry is built for debugging, not detection. Before the next deploy, promote one debug log per tool into a detection.

**Policy architect.** I read this part as the case for harness-side enforcement: caps the model cannot negotiate, gates that default to deny, credentials that expire with the task. My standing objection is prompt-based action control. Before the next deploy, move one action control from the prompt into the harness.

**Incident commander.** I read this part as containment order: kill loops, freeze spend, revoke grants, then diagnose. My standing objection is diagnosis-first responses to action incidents. Before the next deploy, rehearse the kill sequence, not just the diagnosis.

```mermaid
flowchart LR
    T[Tool layer] --> G[Grants fund attacks]
    T --> L[Loops multiply them]
    T --> I[Irreversible steps cash out]
    G --> K[Kill loops, freeze, revoke]
    L --> K
    I --> K
```
<!-- fig: The tool layer from the attacker's side -->
