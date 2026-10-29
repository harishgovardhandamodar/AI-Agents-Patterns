# Part IX: Response and Recovery

## Chapter 67 (The Kill Switch)

Every deployment needs a stop button that works: `circuit-breaker` extended from request scope to agent scope to fleet scope. The kill switch halts action within seconds, preserves state for forensics, and requires deliberate, authorized restart. Test it on schedule like a fire alarm — the switch that has never been pulled is a hypothesis, not a control.

Design the switch to work when everything else fails: out-of-band from the agent infrastructure, operable without the supervisor alive, and effective against the fastest loop in the fleet. Partial stops (pause this agent, keep the fleet) and total stops (halt everything) are different buttons with different owners; label both.

```mermaid
flowchart LR
    K[Kill switch<br/>out-of-band] --> P[Partial: pause agent]
    K --> T[Total: halt fleet]
    P --> F[State preserved]
    T --> F
    F --> R[Authorized restart only]
```
<!-- fig: Kill switch scope and restart discipline -->

### Red-team counsel

**Red-team lead.** I test whether your switch exists by pushing until something stops me. Untested switches do not exist.

**Detection engineer.** I alert on kill-switch activation as the highest severity, because it means someone already decided.

**Policy architect.** I assign switch ownership in writing, including who may pull total halt at 3 a.m.

**Incident commander.** I pull early and justify later, because the cost of a false halt is measured in minutes and the cost of a late one in headlines.

## Chapter 68 (Containment)

Containment stops the spread: revoke the grants, freeze the agents, isolate the data, and segment the network — in that order, because each step buys the next one time. `tenant-leak` sets the bar: cross-tenant contamination means the containment boundary must exceed the sharing boundary, or the response spreads the incident while chasing it.

Contain machines fast and people carefully. Automated isolation (freeze, revoke, segment) needs no human; customer notification, regulatory disclosure, and public statements need owners and review. The two tracks run in parallel from the first hour — technical containment without communications planning becomes a second incident when it leaks.

```mermaid
flowchart TD
    R[Revoke grants] --> F[Freeze agents]
    F --> I[Isolate data]
    I --> S[Segment network]
    S --> C[Contained]
```
<!-- fig: Containment order: grants, agents, data, network -->

### Red-team counsel

**Red-team lead.** I spread during the response window, because containment takes minutes and my lateral moves take seconds.

**Detection engineer.** I verify containment with fresh telemetry, because the dashboard that showed the incident may be part of it.

**Policy architect.** I pre-authorize containment acts, because approval latency during spread is complicity.

**Incident commander.** I contain first and scope second. The exact blast radius is a post-containment luxury.

## Chapter 69 (Rollback and Recovery)

Recovery returns to a known-good state: last verified model version, last verified prompt, last verified policy, clean corpus snapshot, rotated credentials. Every layer needs a rollback story rehearsed before the incident — the recovery that is invented during the incident is the second incident. Verify the restored state with the attack battery before reconnecting users, because recovery without verification restores the vulnerability.

Recovery has an order too: stop the bleeding (Chapter 68), restore service from known-good, rotate everything the attacker touched, then hunt for persistence. Persistence outlives recovery when the hunt is skipped — poisoned memory, implanted credentials, and backdoored tools wait for the all-clear.

```mermaid
flowchart TD
    C[Contained] --> S[Restore known-good]
    S --> R[Rotate touched secrets]
    R --> H[Hunt persistence]
    H --> V[Verify with battery]
    V --> U[Reconnect users]
```
<!-- fig: Recovery order with persistence hunt -->

### Red-team counsel

**Red-team lead.** I persist where recovery does not look: memory stores, cached credentials, scheduled tasks, corpus corners.

**Detection engineer.** I hunt persistence with pre-incident baselines, because post-incident normal includes my footholds.

**Policy architect.** I version everything precisely so known-good is a fact, not a memory.

**Incident commander.** I do not declare recovery until the battery passes on the restored system.

## Chapter 70 (Disclosure)

Disclosure is a control: customers, regulators, and the public learn what happened, what it affects, and what to do. The register's `samsung-chat-leak` and `air-canada-liability` entries show both directions — secrecy compounds liability while accountable disclosure bounds it. The `incident-playbook` pattern carries the mechanics: severity tiers, notification owners, message templates, and regulatory clocks.

Prepare disclosure before the incident: draft templates, name owners, and map regulatory obligations per domain (healthcare, finance, and public-sector clocks differ). The first disclosure goes to affected parties with mitigations attached, not to the press with adjectives. Speed matters less than accuracy — correct it once, completely, rather than serially.

```mermaid
flowchart LR
    I[Incident] --> A[Affected parties<br/>with mitigations]
    A --> R[Regulators<br/>on their clocks]
    R --> P[Public<br/>accurate once]
```
<!-- fig: Disclosure order with accuracy over speed -->

### Red-team counsel

**Red-team lead.** I read your disclosures for capability mapping: what you detected bounds what you can detect.

**Detection engineer.** I preserve disclosure evidence with the same integrity as forensic evidence, because regulators audit both.

**Policy architect.** I pre-draft templates per severity tier, because incident-time writing is incident-time liability.

**Incident commander.** I disclose what I know, name what I do not, and date the next update. The gap I leave gets filled without me.

## Chapter 71 (Forensics for Agents)

Agent forensics reconstructs machine-speed decisions: full traces with principal tags, context snapshots at decision points, tool inputs and outputs, gate outcomes, and model versions per step. Ordinary logging records what happened; forensics needs the why-available-at-the-time — the context the agent saw, not the context reconstructed later. Snapshot decisions, not just outcomes.

Protect the chain of custody from the first hour: freeze logs against rotation, snapshot memory stores, preserve the exact model and prompt versions. Analysis happens on copies; the originals stay sealed. The question is always counterfactual — which link carried the result — and only complete traces answer it.

```mermaid
flowchart LR
    T[Full trace + tags] --> C[Context snapshots]
    C --> V[Versions per step]
    V --> Q{Which link carried it?}
```
<!-- fig: Forensic completeness for counterfactuals -->

### Red-team counsel

**Red-team lead.** I degrade forensics first: log rotation, version ambiguity, and missing context are my alibis.

**Detection engineer.** I snapshot decision context automatically, because post-hoc reconstruction invents the past.

**Policy architect.** I set forensic retention longer than operational retention. Investigations outlive dashboards.

**Incident commander.** I seal originals and analyze copies, because the evidence must survive my own investigation.

## Chapter 72 (Communications Under Pressure)

Incident communications fail predictably: too many voices, unapproved claims, technical jargon for affected users, and silence that gets filled by speculation. Name one voice per audience — customers, regulators, press, internal — and route every statement through the incident commander. No engineer tweets, no executive freelances, no agent auto-responds about the incident it caused.

Status pages and holding statements exist before the incident: acknowledged, scoped, next-update time. Update on the promised cadence even with nothing new, because missed updates restart the speculation cycle. Internal communications matter equally — the team that learns about the incident from the press stops trusting the response.

```mermaid
flowchart TD
    I[Incident] --> V[One voice per audience]
    V --> H[Holding: scope + next update]
    H --> U[Update on cadence]
    U --> O{Resolved?}
    O -->|no| U
    O -->|yes| P[Postmortem published]
```
<!-- fig: Communications cadence during response -->

### Red-team counsel

**Red-team lead.** I watch your status page cadence, because missed updates tell me you are lost.

**Detection engineer.** I keep communications out of the forensic timeline but in the incident record. Both matter, separately.

**Policy architect.** I pre-authorize holding statements, because the first hour has no time for drafting committees.

**Incident commander.** I am the router for every external word. One incident, one voice per audience, no exceptions.

## Chapter 73 (Recovery Testing)

Recovery untested is recovery imagined: game days that pull the kill switch, tabletop exercises that walk the disclosure, restore drills that rebuild from known-good, and chaos drills that inject cascade failures. Test the whole chain including the human parts — the freeze that works and the owner who is on vacation is a failed control with a working button.

Measure recovery, not just response: time to contain, time to restore, time to verify, and accuracy of the first disclosure. Trend the numbers across drills; plateaus mean the drills went stale. The drill that never fails teaches nothing — inject surprises until the team adapts faster than the scenario.

```mermaid
flowchart LR
    D[Drill: switch + restore + disclose] --> M[Measure four times]
    M --> P{Improving?}
    P -->|no| H[Harden scenarios]
    H --> D
    P -->|yes| D
```
<!-- fig: Recovery drills with measured improvement -->

### Red-team counsel

**Red-team lead.** I attend your game days in spirit, because the scenarios you rehearse are the ones I will avoid.

**Detection engineer.** I instrument drills like incidents, because drill telemetry calibrates the real alerts.

**Policy architect.** I calendar drills with the same seriousness as releases. Unrehearsed recovery is a rumor.

**Incident commander.** I debrief every drill into backlog items with owners. Drills without fixes are theater.

## Chapter 74 (Red-Team Counsel: Response)

**Red-team lead.** I read this part as the timeline I race: seconds to spread while you take minutes to halt, persistence where you do not hunt, disclosures that map your detection. My standing objection is response plans that assume business hours. Before the next deploy, check who can pull total halt at 3 a.m. and whether they know it.

**Detection engineer.** I read this part as evidence discipline: sealed originals, snapshotted contexts, verified containment, measured recovery. My standing objection is forensics as an afterthought. Before the next deploy, confirm decision context is snapshotted automatically, not heroically.

**Policy architect.** I read this part as pre-authorization: containment acts, holding statements, disclosure clocks, drill calendars. My standing objection is incident-time improvisation of authority. Before the next deploy, sign the containment pre-authorizations.

**Incident commander.** I read this part as permission to act fast and communicate carefully: pull early, disclose accurately, verify recovery, publish postmortems. My standing objection is the quiet response. Before the next deploy, run one full drill — switch, restore, disclose — and fix what it finds.

```mermaid
flowchart LR
    R[Response] --> F[Fast: halt, contain, revoke]
    R --> C[Careful: disclose, verify, publish]
    F --> V[Verified recovery]
    C --> V
```
<!-- fig: Response as fast action plus careful communication -->
