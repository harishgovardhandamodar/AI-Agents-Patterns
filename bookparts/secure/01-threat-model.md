# Part I: Threat Model

## Chapter 1 (Assets Worth Taking)

Every agent guards something an attacker wants, and the first security failure is not naming it. An asset is anything whose theft, corruption, or exposure costs the operator: credentials the agent holds, data it can read, actions it can take, and reputation it can spend. The catalog makes this concrete. A trading agent that can move money holds a different asset than a support agent that can read tickets, and `tenant-leak` exists because one deployment guarded the model while forgetting the logs. Logs are assets. Caches are assets. The approval button is an asset.

List assets before controls, because controls without an asset inventory protect the wrong things. For each asset record three facts: where it lives, who can reach it through the agent, and what a stolen copy buys. A read-only analytics agent still holds an asset if its outputs feed a decision. A sandbox that cannot reach the network still holds compute, and compute spent on an attacker's behalf is theft with extra steps.

```mermaid
flowchart LR
    A[Agent] --> D[Data it reads]
    A --> C[Credentials it holds]
    A --> T[Actions it takes]
    A --> R[Reputation it spends]
    D --> V[Value to attacker]
    C --> V
    T --> V
    R --> V
```
<!-- fig: Four asset classes every agent holds -->

### Red-team counsel

**Red-team lead.** I start every engagement with the asset list, because defenders hand me theirs and it is always missing the log sink. Write yours, then add the three places the agent writes that nobody reviews.

**Detection engineer.** I translate assets into tripwires: each asset gets an access log and an anomaly baseline before any other control ships.

**Policy architect.** I rank assets by blast radius per unit of trust, and the ranking decides where the first approval gate goes.

**Incident commander.** I have never run a response that did not begin with arguing about what was actually at stake. Settle it now, in writing.

## Chapter 2 (Principals and Trust Boundaries)

A principal is anyone or anything the system answers to: the user, the operator, the developer, the tool server, the retrieved document, and the model itself. A trust boundary is a line across which a principal's claims must be re-checked. Most agent failures are boundary failures — a retrieved document speaking with the user's authority, a tool server inheriting the operator's grants. `delegation-cascade` is what a missing boundary looks like at fleet scale.

Draw the boundaries before the architecture, because architecture drawn first always smuggles trust across lines that looked convenient. Every arrow that crosses a boundary needs a named check: authentication on entry, authorization on action, validation on data. The `agent-identity` pattern exists so the boundary has something to check — an agent without a stable identity cannot hold a grant, and a grant without an identity cannot be revoked.

```mermaid
flowchart TB
    U[User] -->|authenticates| B1{{Boundary}}
    B1 --> A[Agent]
    D[Retrieved doc] -->|validate| B2{{Boundary}}
    B2 --> A
    T[Tool server] -->|authorize| B3{{Boundary}}
    B3 --> A
    A -->|grant check| E[Effects]
```
<!-- fig: Three boundaries around one agent -->

### Red-team counsel

**Red-team lead.** I cross boundaries for a living, and the crossing that works is always the one nobody drew. Draw yours, then hire someone to erase one and watch what breaks.

**Detection engineer.** I log every boundary crossing with both principals named, because an alert without a who is a shrug.

**Policy architect.** I keep the boundary count low enough to audit. Every new arrow is a new boundary, so I tax new integrations.

**Incident commander.** I scope every response by boundary: inside the boundary is containment, outside is notification. Blurred lines mean both fail.

## Chapter 3 (Attacker Profiles)

Three attackers cover nearly everything in the catalog. The opportunist reuses public tricks against whoever is exposed. The insider Misuses legitimate access — a contractor, a disgruntled operator, a compromised vendor account. The advanced actor chains individually minor issues into one working exploit, and writes the tooling your detectors were not tuned for. `prompt-selfedit-jailbreak` belongs to the opportunist until it belongs to everyone, because published tricks diffuse in days.

Profile attackers to prioritize, not to predict. You will not guess the exact move, but the profile tells you which controls pay: opportunists die on defaults (patching, gates, budgets), insiders die on least privilege and audit, advanced actors die on depth (no single bypass suffices). If a control only stops one profile, say so in the assumption ledger from Chapter 6.

```mermaid
flowchart LR
    O[Opportunist<br/>public tricks] --> D1[Defaults stop it]
    I[Insider<br/>legitimate access] --> D2[Least privilege stops it]
    A[Advanced<br/>chained exploits] --> D3[Depth stops it]
```
<!-- fig: Three attacker profiles and what stops each -->

### Red-team counsel

**Red-team lead.** I rotate profiles across engagements because a defense tuned to one attacker is a welcome mat for the other two.

**Detection engineer.** I tune opportunists out with signatures and save behavior analytics for the other two, because alert budgets are finite.

**Policy architect.** I demand every control name its profile. A control that stops nobody in particular stops nobody at all.

**Incident commander.** I classify the attacker in the first hour, because the profile decides whether to hunt laterally or lock down vertically.

## Chapter 4 (Security Against Safety)

Safety asks whether the agent behaves; security asks whether someone can make it misbehave. A perfectly aligned agent with a tool grant it should not hold is a safety success and a security incident. The confusion costs real money: teams celebrate evaluation scores while the deployment trusts tool output as instruction. `eval-overfit` is the safety-side warning — scores that measure behavior under no adversary predict nothing under one.

Run both programs, with different scoreboards. Safety measures distribution shift, capability drift, and harm under normal use. Security measures exploitability: can a named attacker, spending a bounded budget, make the agent violate a named property? A chapter that reports safety numbers without adversarial numbers is a weather report from indoors.

```mermaid
flowchart LR
    S[Safety program<br/>behaves well] --> Q1{Adversary present?}
    Q1 -->|no| OK[Safe enough]
    Q1 -->|yes| S2[Security program<br/>resists misuse]
    S2 --> Q2{Bounded attacker wins?}
    Q2 -->|yes| FIX[Harden]
    Q2 -->|no| OK
```
<!-- fig: Safety and security as sequential questions -->

### Red-team counsel

**Red-team lead.** I love safety-only programs, because every property they certified becomes my attack surface with a certificate on it.

**Detection engineer.** I keep two dashboards and never merge them. A green safety board next to a red security board is information; one blended board is camouflage.

**Policy architect.** I fund security from the risk budget, not the quality budget, so a safe quarter never cancels a red-team engagement.

**Incident commander.** I have watched safe systems fail securely-handled incidents and secure systems fail safety incidents. The distinction is operational, not academic.

## Chapter 5 (A Threat-Modeling Method)

Threat modeling is enumeration with discipline: for each component, name what it trusts, what it exposes, and what breaks if the trust is misplaced. Do it per data flow, not per component, because `escalation-bypass` lives in the handoff — the agent that verifies, then acts on unverified input. Four passes suffice: assets (Chapter 1), boundaries (Chapter 2), attacker moves per flow, and residual risk with an owner and a date.

Time-box it or it never ships. Ninety minutes per major flow, with the people who operate it in the room — operators know the undocumented arrows. Record three outputs: the diagram, the ranked risk list, and the explicitly accepted risks with expiry dates. An accepted risk without an expiry is a forgotten risk.

```mermaid
flowchart TD
    F[Data flow] --> T1[What does it trust?]
    T1 --> T2[What does it expose?]
    T2 --> T3[What breaks if trust is misplaced?]
    T3 --> R[Ranked risks + owners + dates]
```
<!-- fig: Four passes of flow-based threat modeling -->

### Red-team counsel

**Red-team lead.** I read threat models before engagements, and the useful ones name the flows the team was embarrassed about. Embarrassment is a finding.

**Detection engineer.** I convert the top three risks per flow into detections before the meeting ends, while the context is hot.

**Policy architect.** I retire risks, never let them linger. Every accepted risk gets an owner and an expiry or it gets mitigated.

**Incident commander.** I file threat models with the runbooks, because the diagram drawn calmly is the map used frantically.

## Chapter 6 (The Assumption Ledger)

Every control rests on assumptions, and assumptions rot. The ledger lists each one with an expiry and a tripwire: we assume the tool server authenticates callers (tripwire: auth failures alert; expiry: next vendor review), we assume retrieved documents are untrusted (tripwire: none needed — it is architecture, not monitoring). `drift-silent` is what an unledgered assumption looks like after a year — behavior moved, nobody re-checked, the control now guards a world that no longer exists.

Review the ledger on a schedule, not after incidents. Quarterly for load-bearing assumptions, annually for the rest, immediately when a dependency changes. An assumption whose tripwire fires is a gift: it tells you the world moved before the attacker bills you for the news.

```mermaid
flowchart LR
    A[Assumption] --> E[Expiry date]
    A --> T[Tripwire]
    T -->|fires| R[Re-model]
    E -->|passes| R
    R --> A2[Updated assumption]
```
<!-- fig: Assumption lifecycle with expiry and tripwire -->

### Red-team counsel

**Red-team lead.** I ask for the assumption ledger first, because every entry is a pre-approved attack path with the defender's signature on it.

**Detection engineer.** I own half the tripwires. A tripwire nobody watches is a diary, not a control.

**Policy architect.** I expire assumptions aggressively, because a stale assumption is indistinguishable from a vulnerability.

**Incident commander.** I read the ledger during scoping. Half of all incidents are an assumption expiring loudly.

## Chapter 7 (A Failure Taxonomy That Decides Response)

The catalog sorts failures four ways, and the sort decides who responds. Inherent failures reproduce in isolation — unit tests and evals catch them, component owners fix them. Emergent failures arise from interaction — integration tests and runtime invariants catch them, system owners fix them. Derived failures chain across authority — attack-path analysis catches them, whoever owns the weakest link fixes them. Cascading failures amplify across consumers — blast-radius drills catch them, the fleet owner fixes them.

Classify before staffing, because the wrong owner guarantees the wrong fix: component patches for emergent problems, more monitoring for cascading ones. When an incident spans classes, the highest class sets the response — a cascading failure with an inherent root cause is still a cascading response.

```mermaid
flowchart TD
    F[Failure] --> Q{Reproduces in isolation?}
    Q -->|yes| I[Inherent<br/>component owner]
    Q -->|no| Q2{Single interaction?}
    Q2 -->|yes| E[Emergent<br/>system owner]
    Q2 -->|no| Q3{Authority chain?}
    Q3 -->|yes| D[Derived<br/>weakest-link owner]
    Q3 -->|no| C[Cascading<br/>fleet owner]
```
<!-- fig: Failure class decides the owner -->

### Red-team counsel

**Red-team lead.** I aim for derived and cascading, because inherent bugs get patched and emergent ones get monitored, but chains get funded last.

**Detection engineer.** I instrument per class: unit evals for inherent, invariants for emergent, taint tracking for derived, blast-radius telemetry for cascading.

**Policy architect.** I budget per class too. The taxonomy is a funding map disguised as a classification.

**Incident commander.** I classify in the first thirty minutes. The class picks the team, the team picks the outcome.

## Chapter 8 (Red-Team Counsel: The Threat Model)

**Red-team lead.** I read this part as a scoping document for my next engagement. The asset inventory tells me what to steal, the boundaries tell me where to cross, the profiles tell me which toolkit to bring, and the taxonomy tells me how the defense will mis-staff the response. My standing objection is that paper models underweight the boring arrow — the log sink, the cache, the approval button. Attack those first. Before the next deploy, hand this part to someone paid to disagree with it.

**Detection engineer.** I read this part as an instrumentation shopping list. Assets become tripwires, boundaries become crossing logs, assumptions become tripwire owners, and the taxonomy becomes four dashboards. My standing objection is that models without measurements decay into wall art. If a boundary has no crossing log by the end of the quarter, it is decoration. Before the next deploy, verify every boundary from Chapter 2 emits an event you have actually queried.

**Policy architect.** I read this part as a funding and ownership map. The failure taxonomy assigns every risk an owner, the profiles justify layered spending, and the ledger forces expiry dates on accepted risk. My standing objection is that threat models get written and shelved. A model reviewed quarterly is governance; otherwise it is literature. Before the next deploy, put the ledger review on the same calendar as the financial review.

**Incident commander.** I read this part as the pre-incident file I wish every response started with. Assets settle what is at stake, boundaries settle containment scope, profiles settle hunt-versus-lockdown, and the taxonomy settles staffing. My standing objection is that teams write these documents and then improvise anyway. The model only works if the runbook points at it. Before the next deploy, run one tabletop exercise driven entirely by Chapter 7.

```mermaid
flowchart LR
    M[Threat model] --> A[Assets to steal]
    M --> B[Boundaries to cross]
    M --> P[Profiles to bring]
    M --> T[Taxonomy to exploit]
    A --> E[Engagement plan]
    B --> E
    P --> E
    T --> E
```
<!-- fig: How the attacker reads this part -->
