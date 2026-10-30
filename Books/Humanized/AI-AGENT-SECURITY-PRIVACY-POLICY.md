# Security and Privacy Policy for AI Agents and Agentic Operations

*Governing policy for the design, deployment, and operation of autonomous agents and multi-agent systems. Companions: Securing Agentic Systems (deterministic edition) for the threat and control rationale, and the detailed survey paper for the evidence base. Review date: October 2027 or on any material incident, whichever comes first.*

## 1. Purpose and Authority

This policy exists so that agentic capability never outruns agentic accountability. It assigns ownership for every security-relevant decision, sets minimum controls for every deployment shape, and defines the clocks for disclosure, retention, and review. It applies to all agents that read tools, spend authority, keep memory, or coordinate with other agents — regardless of vendor, model, or runtime.

Authority flows from the executive owner named in Section 3. Exceptions require written approval with an expiry date; undated exceptions are violations.

## 2. Scope

In scope: all autonomous agents and agentic workflows, including chatbots, copilots, background workers, and fleets; all prompts, tools, plugins, models, corpora, and policies they use; all logs, memory stores, and caches they write. Out of scope: non-agentic software, which follows the organization's general security policy — except where it connects to an agent, at which point the connection is in scope.

## 3. Roles and Responsibilities

| Role | Owns | Decides |
|---|---|---|
| Executive owner | Risk acceptance, budget, disclosure | Ship/no-ship on residual risk |
| Security architect | Threat models, control selection, policy rules | Control design and changes |
| Deployer | Versioned rollout, monitoring, drill currency | Promotion per cohort |
| Operator | Daily checklists, tripwire response, switch authority | Contain first, then escalate |
| Reviewer | Approval gates, dual-control acts | Approve or deny with evidence |
| Auditor | Control verification, finding closure | Pass/fail per control |

No person holds two roles on the same decision. The operator who runs the fleet does not approve its actions; the deployer who ships the prompt does not review it.

## 4. Principles

Least privilege by default; deny by default on network, data, and action; fail closed on uncertainty; complete mediation — every privileged act checked, no cached trust; separation of duties on irreversible acts; minimization of data collected, kept, and exposed; accountability with named owners and evidence for every consequential output.

## 5. Data Classification and Handling

Agent data falls into four tiers: public, internal, confidential (customer data, credentials, regulated records), and privileged (legal, health, safety-critical). Confidential and privileged data require purpose-bound access, per-principal recall grants, and output review before disclosure. Cross-tier or cross-principal recall is denied unless an explicit logged grant exists.

System prompts are treated as public: nothing load-bearing — no secrets, no private instructions — may live only in a prompt. Secrets the agent needs are tool-held and resolved at use time, never placed in context.

## 6. Access Control and Authentication

Every agent holds an attested identity issued at spawn, scoped to its role, and rotated with generations. Every call presents it; every receiver verifies it. Human principals authenticate through channels the agent cannot spoof, and verification of identity never relies on conversation content. Grants are minimal, task-scoped, expiring, enumerated per agent, reviewed with dependency updates, and revocable in one act. Standing grants require executive approval with quarterly re-justification.

## 7. Tool and Plugin Governance

No tool or plugin connects without vetting: source review, behavior testing, and permission justification. Each grant shows its scope plainly, expires with the task, and revokes in one act. Tool descriptions are treated as untrusted content. Updates re-trigger vetting; unvetted updates do not deploy. Agent-to-agent channels follow the same rules: no private channels except those policy builds and monitors.

## 8. Model, Prompt, and Corpus Change Control

Models are pinned by hash; prompts, budgets, gate thresholds, and tool lists are versioned. Every change passes the attack battery for its layer before promotion, deploys in cohorts with canary analysis, and rolls back through the same gates. Corpora changes follow the same discipline: authenticated writes, preserved provenance labels, and re-testing of retrieval behavior. Emergency changes follow the incident process, not a shortcut around it.

## 9. Logging and Monitoring

Every security-relevant event is logged with both principals, the decision, and the evidence: authentications, authorizations, gate outcomes, boundary crossings, tool calls with purpose, and canary trips. Logs are append-only with separated retention, restricted to investigators, and protected against exfiltration like any asset. Monitoring covers invariants per step, anomaly signals per cohort, canary health, version skew, and assumption tripwires. Gaps in logging are incidents.

## 10. Incident Response

Severity tiers with named owners: critical (active harm or fleet compromise) pages immediately; high (single-agent compromise, suspected exfiltration) responds within the hour; medium and low follow the standard queue. Containment order is fixed: revoke grants, freeze agents, isolate data, segment network. The kill switch operates out-of-band and is tested on schedule. Forensics preserves decision-time context with chain of custody. Recovery restores versioned known-good, rotates touched secrets, hunts persistence, verifies with the battery, then reconnects. Postmortems publish findings with owners and dates.

## 11. Disclosure

Affected parties are notified first with mitigations attached, regulators on their clocks, and the public accurately once — correct it once, completely. Disclosure templates and regulatory mappings per domain are prepared in advance and reviewed annually. Silence beyond the defined clocks is itself a reportable failure.

## 12. Third Parties and Supply Chain

Vendors and third-party agents are contained by default, assessed like vendors, contracted for notification clocks and data handling, and re-assessed per release. Bills of materials enumerate models, prompts, tools, plugins, corpora, and policies with versions and hashes for every deployment. Supply-chain compromise of any component triggers the incident process for all deployments that include it.

## 13. Retention Schedule

| Data | Retain | Delete |
|---|---|---|
| Security event logs | 1 year | Automatic expiry with audit |
| Forensic snapshots | Case + 1 year | Review before expiry |
| Agent memory, cross-session | 90 days maximum | Automatic expiry |
| Prompts and policy versions | 3 years | Review before expiry |
| Approvals and gate records | 3 years | Review before expiry |
| Canary and tripwire logs | 1 year | Automatic expiry |

Retention is a maximum, not a target. Delete on schedule, not on suspicion.

## 14. Training and Awareness

Role-based training before authority: reviewers practice urgency manipulation and evidence reading, operators practice switch authority and alert triage, executives practice evidence-over-assurance review. Simulated attacks run without punishment for reporters. Behavior change is the metric; completion rates are not.

## 15. Audit and Enforcement

Audits verify grants against tasks, gate evidence quality, provenance survival, kill-switch function, and SBOM accuracy. Findings carry owners and dates with verification re-tests; repeats escalate. Violations of this policy suspend the authority involved — agent, grant, or human — until remediated and re-approved. Knowing circumvention is a personnel matter.

## 16. Exceptions

Exceptions name the control, the reason, the compensating measures, the owner, and the expiry date (maximum 90 days, renewable once with executive approval). Expired exceptions are violations. The exception register is reviewed monthly.

## 17. Document Control

This policy versions with the control set it governs. Changes follow review with security-architect approval and executive sign-off. The review clock is annual; the incident clock is immediate — any material incident triggers a policy review within 30 days.
