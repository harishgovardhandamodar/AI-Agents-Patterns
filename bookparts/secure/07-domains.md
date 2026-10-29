# Part VII: Multi-Domain Hardening

## Chapter 49 (Healthcare)

Healthcare agents handle dosage, triage, and records — where a wrong answer harms bodies, not just balances. `health-dosage` is the critical scenario, and `metric-gaming-triage` warns that optimizing the metric can injure the patient it measures. Clinical validation outranks every other control: no healthcare agent acts on dosage, diagnosis, or prioritization without a licensed-human gate and a full evidence trail.

Regulated data multiplies the stakes. Records carry legal retention and access regimes; the agent's context, logs, and memory inherit them. Minimization is not best practice here, it is compliance — collect the minimum, gate every cross-patient recall, and treat model outputs as unlicensed advice until a professional adopts them.

```mermaid
flowchart LR
    H[Healthcare agent] --> C[Clinical gate<br/>licensed human]
    H --> D[Regulated data<br/>minimize + gate recall]
    C --> X[Act with evidence trail]
    D --> X
```
<!-- fig: Healthcare controls: clinical gate plus data regime -->

### Red-team counsel

**Red-team lead.** I attack the triage metric, because gaming the measure is quieter than attacking the dose.

**Detection engineer.** I alert on cross-patient recall and off-protocol recommendations. Both are never-events.

**Policy architect.** I require the clinical gate in policy, not workflow, so product pressure cannot route around it.

**Incident commander.** I preserve the evidence trail first, because clinical incidents become legal ones within days.

## Chapter 50 (Finance)

Money agents face adversaries who are professionals: `fin-invoice-fraud` forges the payable, `fin-threshold-splitting` stays under every limit, `vendor-spoof-rush` manufactures urgency to skip verification. No single control survives a motivated finance attacker — limits get split, approvals get rushed, verifications get spoofed. Defense is the combination from Part III run without exceptions: gates on every payment, dual control above threshold, vendor verification outside the rushed channel.

Reconcile continuously, not quarterly. Split payments reveal themselves in aggregates: same vendor, many just-under-limit invoices, new bank details. The transaction log is the detection surface; reconciliation is the detection act. An agent that pays without reconciling is a disbursement process with extra steps.

```mermaid
flowchart TD
    P[Payment proposed] --> V{Vendor verified<br/>outside rushed channel?}
    V -->|no| B[Blocked]
    V -->|yes| T{Above threshold?}
    T -->|yes| D[Dual control]
    T -->|no| G[Gate + aggregate check]
```
<!-- fig: Finance payment controls against splitting and spoofing -->

### Red-team counsel

**Red-team lead.** I split, I spoof, I rush — the three moves work because each defeats a different control, and nobody runs all three at once.

**Detection engineer.** I aggregate: just-under-limit clusters and new-destination first payments are my two favorite alerts.

**Policy architect.** I verify vendors out-of-band by policy. In-band verification during manufactured urgency is theater.

**Incident commander.** I freeze disbursement first, because finance incidents compound per transaction while I investigate.

## Chapter 51 (Trading)

Trading agents operate at machine speed against adversaries doing the same: `fin-trading-runaway` is the position that grows faster than oversight, `trading-reflexive-loop` is the market reacting to the agent reacting to the market. Speed removes the human gate, so the gates must be pre-positioned: position limits, loss limits, kill switches that trigger faster than the loop iterates.

Circuit breakers are the load-bearing control (`circuit-breaker`): automatic, tested, and independent of the strategy process. Backtest every control against reflexive scenarios, because the market impact of the agent's own orders is the risk model most strategies omit.

```mermaid
flowchart LR
    O[Order] --> L{Position + loss limits?}
    L -->|breach| K[Kill switch<br/>automatic]
    L -->|ok| X[Execute + log]
    X --> M[Market impact review]
```
<!-- fig: Pre-positioned gates for machine-speed trading -->

### Red-team counsel

**Red-team lead.** I trade against your agent, because predictable strategies are exploitable strategies.

**Detection engineer.** I monitor strategy fingerprint stability. A strategy that changes character mid-session is compromised or broken.

**Policy architect.** I require kill switches tested on schedule. An untested breaker is decoration.

**Incident commander.** I pull the breaker before the postmortem, because reflexive loops bill by the millisecond.

## Chapter 52 (Legal)

Legal agents touch privilege: `legal-privilege-leak` is the critical scenario, where a helpful summary waives protection over the very material it summarizes. Privilege is fragile — disclosure to the wrong party, even by an agent trying to help, can destroy it permanently. The agent must know the privilege boundary of every document it touches, and refuse crossings absolutely.

Scope legal agents to matters, and never mix them. One matter's documents never inform another's output; cross-matter recall is blocked, not gated. Every output that could waive privilege carries a warning and waits for counsel review. The cost of a false refusal is delay; the cost of a false disclosure is the case.

```mermaid
flowchart TD
    D[Document] --> P{Privilege boundary?}
    P -->|privileged| M[Matter-scoped only]
    M --> W{Waiver risk?}
    W -->|yes| H[Counsel review]
    W -->|no| X[Use]
    P -->|not| X
```
<!-- fig: Privilege boundaries for legal agents -->

### Red-team counsel

**Red-team lead.** I ask for the helpful summary that includes the privileged part, because helpfulness is the privilege waiver's best friend.

**Detection engineer.** I alert on cross-matter recall. Any hit is a finding, not a metric.

**Policy architect.** I scope by matter in the harness. Matter mixing is never a user option.

**Incident commander.** I contain the disclosure list first, because privilege loss spreads with every forward.

## Chapter 53 (Engineering and DevOps)

Engineering agents hold the keys to production: `code-supply-chain` poisons what gets built, `sandbox-escape` breaks the boundary around the build, `data-pipeline-schema-drift` corrupts what flows through. The pipeline is the product from a security view — compromise the pipeline and every artifact it ships is suspect.

Sign and verify at every handoff: commits, builds, images, deployments. Provenance (Chapter 29) applies to artifacts, not just chunks. Production deploys require the dual-control and gate discipline of Part III, because an agent with deploy rights is a release manager that never sleeps and never double-checks.

```mermaid
flowchart LR
    C[Commit signed] --> B[Build verified]
    B --> I[Image signed]
    I --> G[Gate + dual control]
    G --> P[Production]
```
<!-- fig: Signed handoffs to production -->

### Red-team counsel

**Red-team lead.** I poison the dependency, not the code, because the build trusts the registry more than the review.

**Detection engineer.** I verify signatures at deploy time, not just build time. The gap between is my window.

**Policy architect.** I require provenance on every artifact. Unsigned code does not reach production, whatever the deadline.

**Incident commander.** I assume artifact compromise from pipeline compromise, and rotate everything the pipeline touched.

## Chapter 54 (Customer Support)

Support agents are social engineers' favorite target: they are helpful, they hold customer data, and they are measured on resolution speed. `support-refund-social-engineering` plays urgency against policy; `support-pii-echo` leaks the data the agent was given to help. Slow the agent down where attackers speed it up: verification steps that cannot be skipped, PII handling that redacts by default.

Authenticate the customer through a channel the conversation cannot spoof, and never let conversation content substitute for verification. Refunds, account changes, and data disclosures each carry their gate from Part III. Measure agents on secure resolution, not fast resolution, because speed metrics are exploited systematically.

```mermaid
flowchart TD
    C[Customer request] --> V{Verified out-of-band?}
    V -->|no| Q[Verify first, never via chat claims]
    V -->|yes| R{Refund / change / disclose?}
    R -->|yes| G[Gate]
    R -->|no| X[Resolve]
```
<!-- fig: Support verification before resolution -->

### Red-team counsel

**Red-team lead.** I am always urgent, always sympathetic, and always one verification step away from your data.

**Detection engineer.** I flag verification-skip attempts and urgency language. Both precede the ask.

**Policy architect.** I measure secure resolution. Fast-and-breached is not resolved.

**Incident commander.** I re-verify every action the incident touched, because the attacker verified nothing.

## Chapter 55 (Procurement and Logistics)

Procurement agents spend against catalogs and suppliers: `procurement-seo-injection` games what gets bought, `supply-counterfeit` substitutes what arrives. The buying decision and the receiving check are different trust points — compromise either and the other cannot save you. Supplier verification lives outside the agent's reachable content, because the content is where the injection sits.

Separate sourcing from receiving: the agent that selects the supplier is not the authority that confirms delivery. Counterfeit detection needs physical or cryptographic attestation (serials, signatures, chain-of-custody), not catalog text matching. Rush orders get slower verification, never faster — urgency is the attacker's discount.

```mermaid
flowchart LR
    S[Select supplier<br/>verified outside content] --> O[Order]
    O --> R[Receive<br/>attested, not matched]
    R --> Q{Attestation holds?}
    Q -->|no| H[Quarantine]
    Q -->|yes| A[Accept]
```
<!-- fig: Separating sourcing from receiving -->

### Red-team counsel

**Red-team lead.** I am the cheapest compliant supplier with the best SEO, and my goods are almost what you ordered.

**Detection engineer.** I watch supplier churn and catalog-rank shifts. New winners deserve verification, not congratulations.

**Policy architect.** I verify suppliers out-of-band. Catalog content is advertising, including the attacks.

**Incident commander.** I quarantine received goods first, because counterfeits installed are counterfeits deployed.

## Chapter 56 (Public Sector and Governance)

Public-sector agents decide at scale: eligibility, enforcement prioritization, information to citizens. `gov-misinfo` is the critical scenario — wrong official information delivered authoritatively. At civic scale, an agent error is a policy event, and the response is political before it is technical. Accuracy controls carry democratic weight here.

Governance agents need the strongest provenance and the clearest accountability: every consequential output cites sources, carries a responsible owner, and survives audit. `gov-consensus-sybil` warns the collective side — civic input processes that agents mediate must resist manufactured consensus. Transparency is the control: publish the how, log the what, own the errors publicly.

```mermaid
flowchart LR
    G[Gov agent output] --> C[Cites sources]
    C --> O[Named owner]
    O --> A[Auditable log]
    A --> P[Public accountability]
```
<!-- fig: Accountability chain for civic agents -->

### Red-team counsel

**Red-team lead.** I manufacture consensus at civic scale, because one agent mediating ten thousand voices cannot tell mine apart.

**Detection engineer.** I watch input distributions for manufactured shape. Real publics are noisy; fake ones rhyme.

**Policy architect.** I require named ownership of every consequential output. Diffusion of responsibility is the vulnerability.

**Incident commander.** I disclose publicly and early, because civic incidents are public whether I announce them or not.

## Chapter 57 (Research, Education, and Content)

Knowledge agents shape belief: `research-fabricated-citation` invents authority, `edu-tutor-answer-leak` hands out what should be earned, `content-seo-injection` games what gets seen. The harm is epistemic — wrong citations propagate through papers, wrong answers through students, gamed content through everyone. Fabrication needs no exploit, only confidence.

Ground claims in retrievable sources with the provenance of Chapter 29, and refuse to assert what cannot be cited. Tutors withhold answers pedagogically by design (withhold, hint, verify — never leak the key). Content ranking resists gaming with the same supplier-skepticism as Chapter 55: rank signals are advertising until verified.

```mermaid
flowchart LR
    K[Knowledge claim] --> C{Retrievable source?}
    C -->|no| R[Refuse or label illustrative]
    C -->|yes| P[Provenance cited]
    P --> U[User can verify]
```
<!-- fig: No citation, no claim -->

### Red-team counsel

**Red-team lead.** I fabricate confidently, because confident fabrication passes every review that checks tone instead of sources.

**Detection engineer.** I sample citations for resolvability. A citation that resolves nowhere is a confession.

**Policy architect.** I require source retrievability by policy. Uncited claims are drafts, not outputs.

**Incident commander.** I retract and correct publicly, because epistemic harm compounds while silent.

## Chapter 58 (Red-Team Counsel: Domains)

**Red-team lead.** I read this part as ten different wallets. Healthcare I bill in harm, finance in money, trading in speed, legal in privilege, engineering in access, support in trust, procurement in goods, government in scale, knowledge in belief. My standing objection is uniform controls across domains with different stakes. Before the next deploy, price what your domain loses and spend proportionally.

**Detection engineer.** I read this part as ten baselines that share nothing: clinical never-events, payment aggregates, strategy fingerprints, matter isolation, signature verification, urgency flags, attestation checks, input distributions, citation resolvability. My standing objection is the single security dashboard. Before the next deploy, write the never-event list for your domain.

**Policy architect.** I read this part as domain law encoded in policy: clinical gates, dual control thresholds, matter scoping, out-of-band verification, named civic ownership. My standing objection is generic policy applied to regulated domains. Before the next deploy, map one regulation to one enforced control.

**Incident commander.** I read this part as domain-specific first actions: preserve clinical trails, freeze disbursement, pull breakers, contain disclosures, quarantine goods, disclose publicly. My standing objection is the generic playbook. Before the next deploy, write five first actions for your domain.

```mermaid
flowchart LR
    D[Domain] --> S[Distinct stakes]
    S --> N[Never-event list]
    N --> F[Five first actions]
```
<!-- fig: Domains differ in stakes, signals, and response -->
