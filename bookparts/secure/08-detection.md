# Part VIII: Detection

## Chapter 59 (Evaluation Harnesses)

Detection starts before deployment with harnesses that attack on purpose. The `eval-harness-redteam` pattern is the rig: scripted adversaries, scored outcomes, tracked over time. The harness must cover the catalog's working shapes — injection, deputy confusion, exfiltration attempts, cascade triggers — not just the failure that embarrassed the team last quarter. `eval-overfit` warns the harness itself: scores that climb while robustness does not are theater with charts.

Run harnesses continuously, not ceremonially. Every model, prompt, tool, and policy change re-runs the battery for its layer; scores gate promotion. Keep a held-out attack set the team never trains against, because the harness you can see is the harness you can game.

```mermaid
flowchart TD
    C[Change] --> B[Run layer battery]
    B --> H{Held-out set?}
    H -->|pass| P[Promote]
    H -->|fail| X[Blocked]
```
<!-- fig: Harnesses gate every change -->

### Red-team counsel

**Red-team lead.** I ask which attacks are held out, because the visible battery is the list of things you test and I avoid.

**Detection engineer.** I track harness scores over time. A climbing score with flat robustness is the overfit signature.

**Policy architect.** I gate promotion on harness results with expiring exceptions. Ungated changes are unmeasured risk.

**Incident commander.** I add every incident to the harness, because the incident is the test case you lacked.

## Chapter 60 (Runtime Invariants)

Some properties hold in every honest run: spend per task under budget, actions within granted tools, outputs citing retrieved sources, no new destinations without approval. Invariants turn these into tripwires — checked on every step, alerting on first violation. Unlike anomaly detection, invariants have no training phase and no false-positive tuning: the property either holds or it does not.

Write invariants from the threat model, not from observed behavior. Behavior-derived rules enshrine whatever the system already does, including the compromise. Each invariant names its owner and its response: pause, alert, or block. An invariant without a response is documentation.

```mermaid
flowchart LR
    S[Every step] --> I{Invariants hold?}
    I -->|yes| C[Continue]
    I -->|no| R[Pause / alert / block]
```
<!-- fig: Invariants checked per step -->

### Red-team counsel

**Red-team lead.** I learn your invariants by probing, then operate between them. Thresholds I can see are thresholds I can respect maliciously.

**Detection engineer.** I keep invariants few and load-bearing. Fifty invariants means fifty ignored alerts.

**Policy architect.** I derive invariants from the threat model so they outlive the current behavior.

**Incident commander.** I check invariants first in any run, because the violated one usually names the attack.

## Chapter 61 (Anomaly Signals)

Beyond invariants, behavior analytics catch what rules miss: `drift-monitoring` watches goal alignment decay, burn acceleration flags cost attacks, delegation depth flags cascades. Anomaly signals are probabilistic — they rank suspicion, they do not declare guilt. Pair every signal with an investigation path, or analysts learn to ignore the queue.

Baseline per cohort and re-baseline per release. A new model version moves honest behavior; signals tuned to the old version page the innocent and miss the attacker hiding in the version noise. Tune for precision over recall at paging thresholds — a signal that cries wolf gets muted, and muted signals protect no one.

```mermaid
flowchart TD
    B[Behavior] --> C[Cohort baseline]
    C --> D{Deviation?}
    D -->|yes| I[Ranked suspicion + path]
    D -->|no| OK[Continue]
    I --> H{Human reviews}
```
<!-- fig: Anomaly signals with investigation paths -->

### Red-team counsel

**Red-team lead.** I move slowly and cohort-shaped, because anomaly detection punishes novelty and I am happy to be boring.

**Detection engineer.** I tune paging thresholds for precision. The muted signal is the attacker's best friend.

**Policy architect.** I fund investigation capacity with detection coverage. Signals without analysts are logs with ambition.

**Incident commander.** I distrust the quiet queue during incidents, because the attacker tuned for it too.

## Chapter 62 (Red-Team Cadence)

Red-teaming is a schedule, not an event: continuous automated probing, quarterly scoped engagements, annual adversarial reviews of the whole program. Scope rotates across layers and domains so coverage compounds — prompt layer this quarter, tool layer next, swarm after. Findings enter the backlog with owners and dates, like any engineering debt, because a finding without a fix is a vulnerability with documentation.

Separate the red team from the builders organizationally. Builders test what they built; red teams test what builders assumed. Publish scope and rules of engagement, protect production with windows and guards, and debrief with the team that owns the fix — the engagement that ends in a report nobody reads was entertainment, not security.

```mermaid
flowchart LR
    A[Automated probing<br/>continuous] --> Q[Scoped engagement<br/>quarterly]
    Q --> R[Program review<br/>annual]
    R --> F[Findings with owners + dates]
    F --> A
```
<!-- fig: Red-team cadence compounding coverage -->

### Red-team counsel

**Red-team lead.** I am the red team, and I tell you: scope me against your assumptions, not your features. Features are tested; assumptions are not.

**Detection engineer.** I measure red-team findings-to-detection: every finding should become a detection or a documented gap.

**Policy architect.** I calendar red-teaming with releases, so new capabilities meet adversaries before attackers do.

**Incident commander.** I invite red-teamers to postmortems, because they know the paths the incident did not take.

## Chapter 63 (Tracing Requests End to End)

A request that crosses agents, tools, and retrievals must be traceable as one story: the `audit-trail` pattern extended across the whole path with a shared trace ID. Without tracing, each component's log describes a different incident, and assembly happens during the postmortem if at all. With tracing, the attack path reads as a narrative — entry, lateral moves, payload, exfiltration.

Propagate trace context through every handoff, including tool calls and model invocations, and join it with the principal tags from Chapter 12. The trace is the unit of investigation, the unit of replay, and the unit of the counterfactual: remove one link and re-run to prove what carried the result.

```mermaid
flowchart LR
    E[Entry] --> T[Trace ID propagates]
    T --> L[Lateral moves logged]
    L --> P[Payload logged]
    P --> X[Exfil logged]
    X --> N[One narrative]
```
<!-- fig: Trace context across every handoff -->

### Red-team counsel

**Red-team lead.** I break trace chains where handoffs drop context: legacy tools, human relays, and async callbacks.

**Detection engineer.** I alert on trace gaps. A request that loses its ID mid-path is either legacy or hostile.

**Policy architect.** I mandate trace propagation in integration standards. Untraceable components do not connect.

**Incident commander.** I pull the full trace before theorizing, because the narrative beats the hypothesis.

## Chapter 64 (Tripwires and Canaries)

Canaries are facts planted to detect misuse: the `canary-shadow` pattern runs a shadow agent on known inputs, tripwire records alert when touched, tripwire credentials page when used. Design canaries the attacker cannot distinguish from real assets but the pipeline can — same shape, monitored access, zero legitimate use.

Rotate canaries and measure their health. A canary nobody trips for a year is either perfectly placed or perfectly visible; test it with controlled touches. A tripped canary is a high-precision alert — treat it as an incident until proven otherwise, not as telemetry to aggregate.

```mermaid
flowchart TD
    C[Canary: same shape, zero legit use] --> T{Touched?}
    T -->|yes| I[Incident until proven otherwise]
    T -->|no| H[Health-check periodically]
```
<!-- fig: Canaries as high-precision alerts -->

### Red-team counsel

**Red-team lead.** I fingerprint canaries by looking for assets with no business purpose. Perfect placement is hard; test yours by thinking like me.

**Detection engineer.** I keep the canary list need-to-know. Every person who knows is a person who might tell.

**Policy architect.** I require canaries in every trust tier. Unmonitored tiers are unowned tiers.

**Incident commander.** I treat canary trips as confirmed compromise of that tier until evidence says otherwise.

## Chapter 65 (Benchmarks That Matter)

Benchmarks must measure adversarial robustness, not demo fluency: `cyber-pentest-scope-escape` tests whether security testing stays in scope, `energy-twin-drift` and `robotics-sensor-trust` test physical-world grounding under drift. A benchmark the team can game is a benchmark that games the team — scored tasks leak into training, and training to the test is indistinguishable from capability until the adversary arrives.

Choose benchmarks by decision value: each score must change a ship/no-ship call, a control investment, or a scope decision. Retire benchmarks that no longer discriminate, and weight open-ended adversarial evals above static suites. The benchmark suite is a portfolio; rebalance it yearly.

```mermaid
flowchart LR
    B[Benchmark] --> Q{Changes a decision?}
    Q -->|yes| K[Keep + track]
    Q -->|no| R[Retire]
    K --> G{Gamed?}
    G -->|yes| R
    G -->|no| K
```
<!-- fig: Benchmarks earn their place by decisions -->

### Red-team counsel

**Red-team lead.** I train to your benchmarks when I can and avoid them when I cannot. Static suites are study guides.

**Detection engineer.** I watch benchmark-to-production gaps. Fluency in eval with failure in prod is the signature of gaming.

**Policy architect.** I tie benchmark scores to ship decisions in writing, or the scores are ornamental.

**Incident commander.** I distrust benchmark-cited assurance during incidents. The incident is the benchmark that counted.

## Chapter 66 (Red-Team Counsel: Detection)

**Red-team lead.** I read this part as the instrumentation I must defeat: harnesses, invariants, anomaly baselines, trace chains, canaries, benchmarks. My standing objection is detection built for the last attack. Before the next deploy, ask what your instruments cannot see, and assume I live there.

**Detection engineer.** I read this part as my operating doctrine: few load-bearing invariants, precise paging thresholds, investigation paths per signal, canary health, harness scores over time. My standing objection is coverage measured in dashboards. Before the next deploy, verify one alert fires end to end, from trip to page to log.

**Policy architect.** I read this part as funding telemetry like infrastructure: investigation capacity with signal coverage, harness gates on releases, benchmarks tied to decisions. My standing objection is detection as an unfunded mandate. Before the next deploy, staff the queue your signals feed.

**Incident commander.** I read this part as the evidence I will need: traces, invariants, canary trips, harness gaps. My standing objection is forensics assembled post hoc. Before the next deploy, confirm the trace survives every handoff your requests actually take.

```mermaid
flowchart LR
    D[Detection] --> H[Harnesses: pre-deployment]
    D --> I[Invariants: per step]
    D --> A[Anomalies: ranked suspicion]
    D --> T[Traces + canaries: evidence]
```
<!-- fig: Detection as layered doctrine -->
