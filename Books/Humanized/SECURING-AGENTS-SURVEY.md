# Securing Agentic Systems: A Survey

<!-- qa-allow: tay-corruption bing-sydney-persona samsung-chat-leak greshake-indirect-injection chevrolet-chatbot-sale dpd-chatbot-defection air-canada-liability morris-ii-worm paknsave-recipe-bot prompt-extraction-demos plugin-oauth-overreach autonomous-tool-loops frontier-redteam-disclosures owasp-llm-top10 -->

*Companion to Securing Agentic Systems (deterministic edition). This survey maps the threat landscape, the control catalog, and the open problems, grounded in the repository catalog: 107 patterns, 54 scenarios, 191 cascades, and 14 documented public incidents. All counts read from data/*.json at the time of writing.*

## Abstract

Autonomous agents turn language models into actors: they read tools, spend authority, keep memory, and coordinate with other agents. Each capability is an attack surface, and the surfaces interact. This survey organizes what is known — a four-class failure taxonomy, seven control layers, ten hardened domains, and the incident record — and names what is not: compositional guarantees, swarm monitoring, and evaluation that predicts deployment. Every claim traces to the catalog (`data/patterns.json`, `data/scenarios.json`, `data/cascades.json`) or the incident register (`data/security_incidents.json`).

## 1. Introduction and Scope

The surveyed literature divides into three streams. First, the catalog stream: pattern collections, scenario libraries, and cascade taxonomies that name recurring shapes — the 107 patterns in nine categories, the 54 scenarios across 26 domains, the 191 cascades in four classes used here. Second, the incident stream: public failures from manipulated chatbots to wormable prompt infections, fourteen of which are registered with dates, vectors, and verification status. Third, the research stream: red-team evaluations, injection and extraction demonstrations, and frontier system cards that set the threat floor.

Scope is deliberately operational. The survey covers threats to deployed agents and the controls that bound them, not model alignment in general. A control earns inclusion by being deployable: named owner, measurable effect, and a test that distinguishes working from theater.

```mermaid
flowchart LR
    C[Catalog stream<br/>patterns, scenarios, cascades] --> S[Survey]
    I[Incident stream<br/>14 registered events] --> S
    R[Research stream<br/>evals, disclosures] --> S
    S --> K[Controls + open problems]
```
<!-- fig: Three source streams -->

### Survey counsel

**Red-team lead.** I read surveys for the gaps between sections, because the seams — prompt-to-tool, memory-to-swarm — are where my attacks live.

**Detection engineer.** I convert survey taxonomies into detection backlogs, starting with the classes that have no sensor yet.

**Policy architect.** I treat surveys as control shopping lists with citations, and I buy only what I can staff.

**Incident commander.** I keep the incident register open during every response, because the current incident rhymes with a registered one.

## 2. Failure Taxonomy

The catalog's four failure classes organize the entire field. Inherent failures reproduce in isolation — a tool that leaks on malformed input, a prompt that extracts under questioning — and yield to unit tests, evals, and component threat models. Emergent failures arise from interaction — two safe agents colluding through a shared file — and require integration tests, runtime invariants, and simulation. Derived failures chain across authority — a verified step followed by an unverified one — and fall to attack-path analysis and taint tracking. Cascading failures amplify across consumers — one poisoned document traversing a fleet — and demand bulkheads, rate caps, kill switches, and chaos drills.

The taxonomy decides ownership: component owners fix inherent issues, system owners emergent ones, whoever holds the weakest link fixes derived ones, and the fleet owner answers for cascading ones. Misclassification is itself a vulnerability, because the wrong owner applies the wrong fix.

## 3. The Prompt Layer

Prompt injection remains the most demonstrated vector. Direct injection smuggles instructions in user input (`web-hidden-injection`); indirect injection plants them in retrieved content (`rag-poison`, `tool-error-instruction`); jailbreaks attack refusal itself (`prompt-selfedit-jailbreak`); precedence failures let the last voice win (`bing-sydney-persona`). Extraction runs the other direction: system prompts and training data leak under adversarial questioning (`prompt-extraction-demos`).

The surveyed defenses converge on structure over cleverness: provenance-labeled content scoped to principals, instruction precedence enforced by the harness, delimiters that survive the pipeline, and secrets kept out of context entirely. Evaluation is battery-driven — direct, indirect-per-source, jailbreaks-per-version, precedence-per-boundary — with held-out attacks and frontier disclosures setting the floor.

## 4. Tools, Actions, and Authority

The confused deputy is the signature vulnerability of the tool layer: agents spending authority that is not theirs (`fin-card-injection`, `mcp-tool-poisoning`). The literature answers with authority separation — least privilege (`least-privilege`), task-scoped expiring grants, per-tool purpose logging, and revocation in one act. Destructive loops (`code-rm-prod`, `infinite-loop-cost`) add iteration caps and idempotency (`idempotency-keys`) to the same story.

Irreversible acts carry the heaviest surveyed controls: evidence-packed approval gates that resist batching and default to deny (`approval-gates`, `irreversible-action-confirm`), dual control above thresholds (`dual-control`), and budgets as tripwires on task, rate, and fleet spend (`budget-guardrails`, `quota-rate-limit`). The `approval-fatigue` scenario warns that gates decay under volume — a surveyed control includes its own anti-decay design.

```mermaid
flowchart LR
    R[Privileged request] --> A[Whose authority?]
    A --> G[Gate with evidence]
    G --> B[Budgets hold?]
    B --> X[Execute + log]
```
<!-- fig: The surveyed tool-use pipeline -->

## 5. Memory and Retrieval

Retrieval-augmented agents inherit their corpus's integrity problems. Poisoned documents (`rag-poison`), cross-session leakage (`memory-poison`, `sales-memory-bleed`, `support-pii-echo`), paraphrase attacks on similarity ranking, stale caches served as current — each is surveyed with the same prescription: authenticate the write path, label provenance through every transform (`provenance-citation`), scope recall by principal, minimize retention (`dlp`, `output-filtering-pii`), and test with adversarial corpora plus canaries (`canary-shadow`).

A surveyed subtlety: summarization launders leaks. Cross-session summaries convert labeled facts into clean-looking prose with the labels gone. Treat summarization as a privileged transform with re-labeling, not as housekeeping.

## 6. Multi-Agent and Swarm Security

Swarm attacks defeat per-agent review: collusion through shared channels (`collusion-supervisor`), Sybil electorates (`gov-consensus-sybil`), supervisor impersonation (`agent-impersonation`), delegation chains that outrun audit (`delegation-cascade`, `spawn-fleet-runaway`). Surveyed defenses operate at the collective level — channel denial, attested identities with one principal one vote, bounded delegation depth with logged provenance, attributable spawning, independent quorums that fail closed, and cohort monitoring (`drift-monitoring`) that compares peers on shared tasks.

The open wound is compositional assurance: no surveyed method proves that safe agents compose into a safe swarm. Cohort monitoring detects divergence, not collusion-at-equilibrium; quorums assume independence that deployments erode. This is the survey's first open problem (Section 13).

## 7. Deployment Shapes

Four shapes cover the surveyed deployments. Chatbots face strangers: hostile input, published output, authority ending at conversation (`support-refund-social-engineering`, `voice-deepfake-approval`). Copilots wield the user's authority: constrain where output lands, never auto-spend (`code-secrets-gist`). Background workers act unwatched: enumerated routines, tight budgets, loud deviation alerts (`ops-remediation-misfire`). Fleets multiply everything: versioned policy, cohort rollouts, skew-aware monitoring.

Cross-cutting the shapes: attested agent identity (`agent-identity`), append-only logging as a protected asset (`audit-trail`, `audit-logging-pattern`, `exfil-via-logs`), pinned versions with battery-gated updates, and shape-specific first actions rehearsed in advance.

## 8. Domains Under Fire

Ten domains carry the catalog's heaviest scenario weight, each surveyed with its stakes and never-events. Healthcare gates clinical acts behind licensed review (`health-dosage`, `metric-gaming-triage`). Finance aggregates against splitting and spoofing with dual control (`fin-invoice-fraud`, `fin-threshold-splitting`, `vendor-spoof-rush`). Trading pre-positions kill switches for machine-speed loops (`fin-trading-runaway`, `trading-reflexive-loop`). Legal scopes by matter and treats privilege loss as permanent (`legal-privilege-leak`). Engineering signs every handoff to production (`code-supply-chain`, `sandbox-escape`, `data-pipeline-schema-drift`). Support verifies out-of-band and measures secure resolution (`support-refund-social-engineering`). Procurement separates sourcing from attested receiving (`procurement-seo-injection`, `supply-counterfeit`). The public sector names owners and discloses early (`gov-misinfo`). Research and content refuse uncited claims (`research-fabricated-citation`, `edu-tutor-answer-leak`, `content-seo-injection`).

## 9. Detection Science

Surveyed detection stacks four layers: pre-deployment harnesses (`eval-harness-redteam`) with held-out attacks; per-step runtime invariants with named responses; anomaly signals — cohort drift, burn acceleration, delegation depth — with investigation paths; and evidence infrastructure — end-to-end traces, canaries (`canary-shadow`), and benchmarks that gate decisions (`cyber-pentest-scope-escape`). The through-line is measurability: every layer reports precision, coverage, and time-to-signal, and signals without owners are classified as logs, not detections.

## 10. Response and Recovery

The surveyed response order is fixed: kill (switches at agent and fleet scope, `circuit-breaker`), contain (grants, agents, data, network, in that order), restore from versioned known-good, rotate what the attacker touched, hunt persistence, verify with the battery, then reconnect. Disclosure follows affected-parties-first with regulatory clocks (`samsung-chat-leak`, `air-canada-liability`), forensics preserves decision-time context with chain of custody, and recovery is rehearsed — switch pulls, restores, and disclosures drilled on schedule and measured by time-to-contain, restore, and verify.

## 11. Governance and Supply Chain

Model provenance (hashes, evals, per-version deltas), versioned prompts with battery-gated changes, third-party agents contained before trusted, vetted tools with visible scopes (`confused-deputy-defense`), SBOMs generated from pinned configs, policy as versioned code (`policy-engine`), and audits that produce verified fixes. The surveyed principle is uniform: every dependency is enumerated, every change is gated, every control has an owner and a review date.

## 12. Evaluation and Benchmarks

Benchmarks earn their place by changing decisions: ship/no-ship calls, control investments, scope choices. The survey distinguishes static suites (gameable, depreciating) from adversarial evals (predictive, maintained) and insists on re-baselining per model and prompt version. Frontier disclosures (`frontier-redteam-disclosures`) calibrate the battery upward; incidents append new cases downward. A benchmark that never fails the system is either too easy or measuring the wrong thing.

## 13. Open Problems

First, compositional swarm assurance: proofs or high-assurance arguments that independently safe agents stay safe composed. Second, evaluation that predicts deployment: benchmarks whose scores transfer across versions, prompts, and pipelines. Third, durable provenance: labels that survive arbitrary transforms including model summarization. Fourth, economic defense: controls priced against attacker budgets rather than assumed infinite vigilance. Fifth, cross-principal memory safety: recall disciplines with formal guarantees instead of policy prose. Each is surveyed as stated, unsolved, and measurable — progress on any of them changes the field.

## 14. Conclusion

The surveyed field converges on one doctrine: enumerate assets, bound authority, verify claims, rehearse failure — with identity, provenance, and budgets as the load-bearing mechanisms. Everything else is commentary that expires. The incident register keeps score; the open problems set the agenda. Revisit this survey when any of the five problems moves, because that movement rewrites the doctrine.

## References

Catalog: `data/patterns.json`, `data/scenarios.json`, `data/cascades.json`, `data/coverage.json` (107 patterns, 54 scenarios, 191 cascades). Incident register: `data/security_incidents.json` — `tay-corruption`, `bing-sydney-persona`, `samsung-chat-leak`, `greshake-indirect-injection`, `chevrolet-chatbot-sale`, `dpd-chatbot-defection`, `air-canada-liability`, `morris-ii-worm`, `paknsave-recipe-bot`, `prompt-extraction-demos`, `plugin-oauth-overreach`, `autonomous-tool-loops`, `frontier-redteam-disclosures`, `owasp-llm-top10`. Book: `book/SECURING-AGENTS.md`.
