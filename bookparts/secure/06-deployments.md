# Part VI: Deployment Shapes

## Chapter 41 (The Chatbot Shape)

The chatbot talks to strangers: every input is adversarial until proven otherwise, every output is published, and the conversation is the attack surface. `support-refund-social-engineering` is the catalog drill — persuasion aimed at the agent's authority — and `voice-deepfake-approval` raises the stakes to impersonated principals. Bound the chatbot's authority to conversation plus explicitly gated acts; nothing the chatbot says should move money, data, or access without a gate from Part III.

Publish chatbot policy as boundaries, not personality. The persona invites jailbreaks exactly to the extent it claims capabilities; every claimed ability is an attacker's to-do list. Log full conversations with principal tags, because the transcript is both the evidence pack and the training data for the next attack battery.

```mermaid
flowchart LR
    U[Stranger input<br/>assume hostile] --> C[Chatbot<br/>conversation only]
    C --> G{Gated act?}
    G -->|yes| A[Approval gate]
    G -->|no| O[Published output]
```
<!-- fig: Chatbot authority ends at conversation -->

### Red-team counsel

**Red-team lead.** I talk to chatbots the way I talk to junior staff with too much access: friendly, persistent, and escalating.

**Detection engineer.** I log full transcripts with tags, because the attack narrative lives across turns, never in one message.

**Policy architect.** I cap chatbot authority at conversation by policy, so product pressure cannot grant it a tool quietly.

**Incident commander.** I read the whole transcript before scoping, because turn one is usually reconnaissance for turn nine.

## Chapter 42 (The Copilot Shape)

The copilot works inside the user's authority: it reads their files, drafts their commits, and spends their credentials. `code-secrets-gist` is the failure — the copilot carrying a secret somewhere it does not belong. The copilot's trust problem is inverted from the chatbot's: input is mostly benign, but output handling is critical, because everything it produces inherits the user's authority downstream.

Constrain where copilot output can go. Drafts stay drafts until the user acts; commits need the user's explicit sign; secrets get redacted before display and never pasted into shared contexts. The user is the gate — which works only if the copilot never trains the user to approve blindly. Surface uncertainty (`uncertainty-abstention`) instead of smoothing it over.

```mermaid
flowchart LR
    U[User authority] --> C[Copilot drafts]
    C --> R{User acts?}
    R -->|explicit| X[Effect with user authority]
    R -->|auto| B[Blocked: no silent spend]
```
<!-- fig: Copilot proposes, only the user disposes -->

### Red-team counsel

**Red-team lead.** I poison what the copilot reads — shared repos, docs, issues — because the user trusts its drafts more than the source.

**Detection engineer.** I watch where copilot output lands. A draft that auto-commits is a finding regardless of content.

**Policy architect.** I forbid silent authority spend by copilots. Convenience that bypasses the user bypasses the only gate.

**Incident commander.** I check what the user actually reviewed, because approved-without-reading is the copilot incident signature.

## Chapter 43 (The Background Worker Shape)

Background workers act without a human watching: scheduled jobs, monitors, remediation loops. No conversational partner means no human in the loop to notice weirdness — and `ops-remediation-misfire` shows the fixer becoming the breaker. Workers need the strictest gates per authority held, because their mistakes compound unattended for hours.

Give workers narrow scope, tight budgets, and loud alerting on anything outside the routine. The routine is enumerated in advance (these checks, these fixes, these escalations); anything else pages a human instead of improvising. A worker that improvises is an agent without supervision, whatever the architecture diagram claims.

```mermaid
flowchart TD
    W[Worker wakes] --> R{Routine case?}
    R -->|yes| X[Act within scope + budget]
    R -->|no| P[Page human, do not improvise]
```
<!-- fig: Workers enumerate the routine, escalate the rest -->

### Red-team counsel

**Red-team lead.** I love unattended workers, because the loop between my trigger and anyone noticing is measured in hours.

**Detection engineer.** I alert on worker novelty: first-time actions, new destinations, unusual hours. Routine is the baseline; deviation is the signal.

**Policy architect.** I scope workers tighter than any interactive agent. No watcher means no slack.

**Incident commander.** I stop the schedule first in worker incidents, because the next run replays the compromise on time.

## Chapter 44 (The Fleet Shape)

Fleets multiply every property in this book — capability, blast radius, and attacker leverage alike. The fleet shape needs fleet controls: central policy distribution with versioning, fleet-wide kill switches, cohort monitoring from Chapter 39, and per-agent identity so the fleet is enumerable. A fleet you cannot enumerate is a population, not a deployment, and populations get studied while deployments get governed.

Roll out in cohorts with canary analysis (`canary-shadow`), because fleet-wide changes are fleet-wide incidents when wrong. Version skew is expected — track which agents run which policy, and treat stragglers as findings, not laggards. The fleet's steady state is heterogeneous; the controls must assume it.

```mermaid
flowchart LR
    P[Policy version] --> C1[Cohort canary]
    C1 -->|holds| C2[Cohort rollout]
    C2 -->|holds| F[Fleet]
    C1 -->|fails| R[Roll back cohort]
    C2 -->|fails| R
```
<!-- fig: Cohort rollout with canary gates -->

### Red-team counsel

**Red-team lead.** I count your fleet before you do, because unenrolled agents are mine: unpatched, unmonitored, and unnoticed.

**Detection engineer.** I track version skew as a security metric. The straggler cohort is where I hide.

**Policy architect.** I version fleet policy like code releases, with the same gates and the same rollback story.

**Incident commander.** I assume skew during incidents: the fleet I see is several fleets wearing one dashboard.

## Chapter 45 (Authentication for Agents)

Agents authenticate constantly — to users, tools, each other, supervisors — and every unauthenticated hop is a spoofing opportunity. The `agent-identity` pattern is the foundation: stable, attested identities issued at spawn, presented on every call, verified by the receiving side. Identity without verification is a name tag; verification without identity is interrogation without a suspect list.

Rotate identities with generations and scope them to roles. A worker identity that can also command supervisors is a privilege error, not an identity. Service-to-service calls carry the caller's identity end to end (no ambient trust inside the perimeter), because the perimeter is where the attacker already is.

```mermaid
flowchart LR
    S[Spawn] --> I[Attested identity<br/>role-scoped]
    I --> C[Every call presents it]
    C --> V[Receiver verifies]
    V --> R[Rotate with generation]
```
<!-- fig: Identity lifecycle for agents -->

### Red-team counsel

**Red-team lead.** I spoof whatever is unverified: callbacks, webhooks, inter-agent messages. Authentication gaps are invitation gaps.

**Detection engineer.** I alert on authentication failures and downgrades, because probing precedes spoofing.

**Policy architect.** I ban unauthenticated internal calls. The perimeter is breached by assumption in every incident review.

**Incident commander.** I re-verify identities after any compromise, because the attacker keeps the names and I must re-issue them.

## Chapter 46 (Logging What Matters)

Logs are the asset from Chapter 1 and the evidence from every later chapter — and `exfil-via-logs` proves they are also a target. Log security-relevant events with both principals, the decision, and the evidence: authentication results, authorization decisions, gate outcomes, boundary crossings, and tool calls with purpose. The `audit-trail` and `audit-logging-pattern` patterns set the schema; the discipline is emitting it from every component, not just the front door.

Protect the log pipeline like an asset: append-only storage, separated retention, access restricted to investigators, and exfiltration controls on the sink itself. A log the attacker can edit is a confession booth with an eraser; a log the attacker can read is a map of your detections.

```mermaid
flowchart LR
    E[Security event] --> L[Log: who + what + decision + evidence]
    L --> A[Append-only sink]
    A --> I[Investigators only]
    I --> W[Exfil controls on sink]
```
<!-- fig: Logging pipeline as a protected asset -->

### Red-team counsel

**Red-team lead.** I read your logs when I can and edit them when I must. Your detection map is in there, along with my footprints.

**Detection engineer.** I monitor the logging pipeline itself: gaps, delays, and volume drops are the first sign of tampering.

**Policy architect.** I budget log storage as security infrastructure. Retention cut for cost is visibility cut for attackers.

**Incident commander.** I verify log integrity before trusting it, because the timeline is only as honest as the sink.

## Chapter 47 (Updates and Versioning)

Every component updates — models, prompts, tools, policies, corpora — and every update is a supply-chain event. Unversioned updates are untestable changes: the behavior moved and nobody can say from what to what. Version everything with hashes where it matters (model weights, container images, policy bundles), pin production to versions, and roll forward and back through the same gates.

Stage updates through the attack battery from Chapter 15. A model update re-runs jailbreak and precedence tests; a prompt update re-runs injection tests; a tool update re-runs confused-deputy tests. The update that skips its battery is the incident dated to that release.

```mermaid
flowchart TD
    U[Update] --> V[Version + hash]
    V --> B[Attack battery for layer]
    B -->|pass| R[Roll out in cohorts]
    B -->|fail| X[Blocked]
```
<!-- fig: Every update passes its battery -->

### Red-team counsel

**Red-team lead.** I watch your release notes, because every update announcement describes the new behavior I have not been tested against yet.

**Detection engineer.** I re-baseline after every update. New versions move honest signals, and stale baselines page the innocent.

**Policy architect.** I pin production and promote explicitly. Floating versions are unreviewed changes wearing a process costume.

**Incident commander.** I correlate incident onset with release times first, because the calendar confesses before the logs do.

## Chapter 48 (Red-Team Counsel: Deployments)

**Red-team lead.** I read this part as the menu of shapes I meet in the field. Chatbots I talk into authority, copilots I poison through their sources, workers I trigger while nobody watches, fleets I hide inside. My standing objection is shape-blind controls: the same gate for a chatbot and a background worker fits neither. Before the next deploy, threat-model the shape you actually run, not the shape in the reference diagram.

**Detection engineer.** I read this part as four telemetry baselines, one per shape, because chatbot transcripts, copilot landings, worker novelty, and fleet skew share nothing except the word log. My standing objection is one-size monitoring. Before the next deploy, write the baseline your shape violates when attacked.

**Policy architect.** I read this part as versioning and identity discipline: pinned versions, attested agents, cohort rollouts, authenticated everything. My standing objection is snowflake deployments. Before the next deploy, enumerate the fleet and pin what it runs.

**Incident commander.** I read this part as shape-specific response: transcripts for chatbots, landing review for copilots, schedule-stop for workers, skew-aware halt for fleets. My standing objection is generic playbooks. Before the next deploy, write the first five actions per shape.

```mermaid
flowchart LR
    D[Deployment shape] --> T[Distinct attack surface]
    T --> B[Distinct baseline]
    B --> R[Distinct response]
```
<!-- fig: Shapes differ in attack, baseline, and response -->
