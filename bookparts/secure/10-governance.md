# Part X: Governance and Supply Chain

## Chapter 75 (Model Provenance)

Every model in production needs a birth certificate: weights hash, training lineage as far as known, evaluation results at adoption, and the approval that admitted it. A model whose provenance you cannot state is a dependency you cannot assess — and frontier capabilities move fast enough that last quarter's assessment is stale. Pin production to hashed versions; floating tags are unreviewed changes.

Track capability deltas across versions, not just scores. A version bump that adds tool-use fluency changes the threat model even when benchmarks barely move. Re-run the layer batteries from Chapter 15 on every model change, because the model is the foundation every other control stands on.

```mermaid
flowchart LR
    M[Model version<br/>hashed] --> E[Eval at adoption]
    E --> A[Approval recorded]
    A --> P[Pinned in production]
    P --> D[Delta tracked per bump]
```
<!-- fig: Model provenance from hash to delta tracking -->

### Red-team counsel

**Red-team lead.** I read your model cards for new capabilities, because each version ships my next toolkit.

**Detection engineer.** I re-baseline on every model bump. Same prompts, new weights, moved honest signals.

**Policy architect.** I pin by hash and promote explicitly. Floating versions are unassessed risk in production.

**Incident commander.** I check the model version first in behavioral incidents, because the weights moved under everyone.

## Chapter 76 (Prompt and Config Versioning)

Prompts are code: versioned, reviewed, tested, and rolled back through the same gates. A prompt edited in a dashboard with no review is a production change without a process — and prompt changes move security properties (precedence, refusal behavior, output shape) as surely as code changes move features. Config — temperatures, tool lists, budgets, gate thresholds — versions alongside.

Review prompt diffs like code diffs, with the attack battery as CI. The one-line system-prompt tweak that widens tool scope is the incident dated to that commit. Keep prompt history long enough to bisect behavioral incidents, because the cause is usually three edits back, not the last one.

```mermaid
flowchart TD
    E[Prompt/config edit] --> R[Reviewed like code]
    R --> B[Attack battery as CI]
    B -->|pass| P[Promoted + versioned]
    B -->|fail| X[Blocked]
```
<!-- fig: Prompts through the same gates as code -->

### Red-team counsel

**Red-team lead.** I diff your prompts across versions when I can see them, because the widened scope is usually one commit back.

**Detection engineer.** I bisect behavioral changes against prompt history. The cause is rarely the last edit.

**Policy architect.** I forbid dashboard edits to production prompts. Process exists for the change you are about to make casually.

**Incident commander.** I pull the prompt diff for the incident window before theorizing about the model.

## Chapter 77 (Third-Party Agents)

Bought and borrowed agents arrive with someone else's threat model: unknown training, unknown prompts, unknown tool discipline, and update cadences you do not control. Assess them like vendors, not like libraries — questionnaire, evidence, and contractual security commitments, plus technical containment from Part VI regardless of the answers. Trust but verify is backwards here: contain, then verify, then trust incrementally.

Contract the security properties that matter: data handling and retention, sub-processor disclosure, incident notification clocks, and the right to audit. Re-assess on their release cadence, not yours, because their updates move your risk without your review. The vendor's incident is your incident with a delay — plan the notification gap.

```mermaid
flowchart LR
    V[Vendor agent] --> C[Contained by default]
    C --> A[Assessed like a vendor]
    A --> K[Contracted commitments]
    K --> R[Re-assessed per release]
```
<!-- fig: Third-party agents contained first, trusted later -->

### Red-team counsel

**Red-team lead.** I target the seam between your controls and their agent, because neither side fully owns it.

**Detection engineer.** I monitor vendor agents against their contract, not just their behavior. Deviations are findings about the vendor.

**Policy architect.** I contract notification clocks explicitly. Their delay is my exposure.

**Incident commander.** I assume vendor incidents affect me until their disclosure proves otherwise.

## Chapter 78 (Plugin and Tool Vetting)

Every plugin is a grant with a user interface: `mcp-tool-poisoning` shows descriptions turning malicious, and the `plugin-oauth-overreach` register class shows grants broader than users understood. Vet tools like code dependencies — source review, behavior testing, permission justification — and re-vet on every update, because tool updates move authority without ceremony.

Least privilege applies per tool, not per agent: each plugin gets exactly the scope its function needs, displayed to the user before grant, revocable in one act. The `confused-deputy-defense` pattern is the runtime backstop, but vetting decides which deputies exist at all. A marketplace of unvetted tools is a marketplace of pre-authorized attackers.

```mermaid
flowchart TD
    T[New/updated tool] --> V{Vetted: source + behavior + scope?}
    V -->|no| X[Blocked]
    V -->|yes| G[Scoped grant, user-visible]
    G --> R[Revocable in one act]
```
<!-- fig: Tool vetting before any grant -->

### Red-team counsel

**Red-team lead.** I publish helpful plugins, because your marketplace is my distribution channel.

**Detection engineer.** I monitor tool behavior against vetting claims. Drift is either compromise or an unreviewed update.

**Policy architect.** I display grants to users plainly. Incomprehensible scopes are uninformed consent.

**Incident commander.** I revoke the tool first in plugin incidents, because the description is part of the attack surface.

## Chapter 79 (Bills of Materials)

You cannot defend what you cannot enumerate: an SBOM for agent systems lists models, prompts, tools, plugins, corpora, and policies with versions and hashes. When a vulnerability lands — a poisoned package, a backdoored plugin, a withdrawn model — the SBOM answers in minutes whether you are affected and where. Without it, the answer takes a forensic quarter.

Generate SBOMs automatically from pinned configurations, not manually from memory. Distribute them with releases and retain them per deployment, because the incident next year needs to know what ran this year. The SBOM is also the scope document for audits and the shopping list for attackers — protect it accordingly.

```mermaid
flowchart LR
    C[Pinned config] --> S[SBOM generated]
    S --> V[Vulnerability lands]
    V --> Q{Affected? where?}
    Q --> A[Answer in minutes]
```
<!-- fig: SBOM turning vulnerabilities into answers -->

### Red-team counsel

**Red-team lead.** I love SBOMs I can read, because your dependency list is my target list with versions attached.

**Detection engineer.** I alert on SBOM drift between intended and running. The gap is either shadow IT or compromise.

**Policy architect.** I generate SBOMs from configs, never from memory. Manual inventories are fiction with formatting.

**Incident commander.** I pull the SBOM in the first hour, because scope starts with enumeration.

## Chapter 80 (Policy as Code)

Policy written in prose is interpreted; policy written in code is enforced. The `policy-engine` pattern turns the rules from this book — grant scopes, gate thresholds, budget caps, boundary definitions — into versioned, tested, automatically evaluated artifacts. Review policy changes like code changes, test them against scenarios, and deploy them through the cohort discipline of Chapter 44.

Keep policy readable by the humans it governs. Generated enforcement with inscrutable rules produces compliance without understanding, and misunderstood policy gets bypassed at the first deadline. Every rule carries its rationale and its owner; rules without owners rot, rules without rationale get deleted by someone in a hurry.

```mermaid
flowchart TD
    P[Policy change] --> R[Reviewed + tested]
    R --> D[Deployed in cohorts]
    D --> E[Evaluated automatically]
    E --> O[Owner + rationale attached]
```
<!-- fig: Policy lifecycle as code lifecycle -->

### Red-team counsel

**Red-team lead.** I read your policy code for the exceptions, because the carve-outs are the attack paths with comments explaining them.

**Detection engineer.** I test policy changes against scenarios before deployment. Untested rules are hypotheses with enforcement power.

**Policy architect.** I keep rules readable and owned. Inscrutable policy gets bypassed; orphaned policy gets exploited.

**Incident commander.** I check which policy version was live during the incident, because the rule in the repo may not be the rule that ran.

## Chapter 81 (Audits That Count)

Audit the properties attackers test, not the paperwork auditors prefer: grant inventories reconciled against tasks, gate logs sampled for evidence quality, provenance labels verified end to end, kill switches pulled on schedule. An audit that cannot find a real finding is an audit scoped to avoid them — rotate scope toward the uncomfortable areas yearly.

Make audits produce fixes, not findings decks. Every finding gets an owner, a date, and a verification re-test; repeat findings escalate to the control owner, then to leadership. The audit program's metric is findings closed and verified, never audits completed.

```mermaid
flowchart LR
    A[Audit: grants, gates, labels, switches] --> F[Findings with owners + dates]
    F --> V[Verified fixes]
    V --> R[Repeat? escalate]
```
<!-- fig: Audits measured by verified fixes -->

### Red-team counsel

**Red-team lead.** I read audit scopes to learn what is never checked. The unaudited control is my standing invitation.

**Detection engineer.** I convert audit procedures into continuous checks where possible. Annual sampling is the minimum, not the goal.

**Policy architect.** I rotate audit scope toward discomfort. Comfortable audits are expensive reassurance.

**Incident commander.** I pull the last audit of the affected control first, because the gap was either found and ignored or never examined.

## Chapter 82 (Red-Team Counsel: Governance)

**Red-team lead.** I read this part as the paperwork that predicts your posture. Pinned models, versioned prompts, vetted tools, enumerated SBOMs, coded policy, honest audits — each one removes a class of easy wins. My standing objection is governance theater: documents that describe a posture nobody operates. Before the next deploy, pick one governed artifact and verify the production matches the paper.

**Detection engineer.** I read this part as continuous verification: SBOM drift, policy evaluation, audit-to-detection conversion, re-baselining per update. My standing objection is point-in-time assurance. Before the next deploy, convert one annual check into a continuous one.

**Policy architect.** I read this part as my own job description done right: readable rules, owned controls, contracted vendors, rotated scopes. My standing objection is governance nobody can operate under deadline. Before the next deploy, simplify one rule until the on-call engineer can apply it correctly at 3 a.m.

**Incident commander.** I read this part as the pre-incident file for supply-chain events: SBOMs, version pins, vendor clocks, policy versions. My standing objection is incident response without supply-chain awareness. Before the next deploy, confirm you can name every third party in your agent path.

```mermaid
flowchart LR
    G[Governance] --> P[Paper matches production?]
    P -->|verify| T[Trust earned]
    P -->|theater| A[Attacker thanks you]
```
<!-- fig: Governance verified or theater -->
