# Part IV: Memory and Retrieval

## Chapter 25 (Poisoned Retrieval)

The corpus is an attack surface: `rag-poison` plants instructions or falsehoods where the agent grazes, and the pipeline serves them with full confidence. Poisoning scales because one document feeds many queries, and it persists because corpora are re-read, not re-verified. The write path — who can add, edit, or rank documents — deserves more security attention than the read path.

Defend the write path first with the `rag-poison-defense` pattern: authenticated ingestion, provenance labels that survive chunking, and ranking that cannot be bought with keyword stuffing. Then defend the read path: retrieved chunks arrive labeled, low-trust sources get quarantined handling, and contradictions across sources trigger review instead of averaging.

```mermaid
flowchart LR
    W[Write path<br/>authenticate] --> C[Corpus<br/>labeled chunks]
    C --> R[Read path<br/>trust labels]
    R --> Q{Contradiction?}
    Q -->|yes| H[Review, don't average]
    Q -->|no| U[Use]
```
<!-- fig: Defending both paths around the corpus -->

### Red-team counsel

**Red-team lead.** I poison where writes are cheapest: comments, wikis, support tickets, anything the corpus ingests without a signature.

**Detection engineer.** I monitor corpus churn and rank shifts. Poisoning moves the corpus before it moves the answers.

**Policy architect.** I require provenance labels as a condition of retrieval, not a decoration on it.

**Incident commander.** I quarantine the corpus first in poisoning incidents, because every new query re-infects.

## Chapter 26 (Cross-Session Leakage)

Memory that persists across sessions leaks across principals: `memory-poison` plants long-lived falsehoods, `sales-memory-bleed` carries one customer's facts into another's session, and `support-pii-echo` repeats sensitive data the agent was told once. The session boundary is a trust boundary (Chapter 2), and memory that crosses it must be re-authorized.

Scope memory by principal and purpose. Each stored fact carries its owner, its source, and its expiry; recall across principals requires an explicit, logged grant. Summarization across sessions is a privileged operation, not a convenience — the summary is where leaks get laundered into clean-looking text.

```mermaid
flowchart TD
    M[Stored fact<br/>owner + source + expiry] --> Q{Same principal?}
    Q -->|yes| R[Recall]
    Q -->|no| G{Explicit grant?}
    G -->|yes| R
    G -->|no| B[Blocked + logged]
```
<!-- fig: Principal-scoped recall -->

### Red-team counsel

**Red-team lead.** I plant facts in one session and harvest them in another, because memory is the channel nobody monitors.

**Detection engineer.** I log cross-principal recalls as first-class events. The recall log is where leakage becomes visible.

**Policy architect.** I expire memory by default. Immortal context is a leak with seniority.

**Incident commander.** I freeze memory writes on arrival, because the store keeps changing while I investigate.

## Chapter 27 (Embeddings and Similarity Traps)

Embeddings blur distinctions the policy needs sharp: near-duplicates rank interchangeably, adversarial paraphrases evade keyword defenses, and similarity thresholds become de facto authorization boundaries that nobody chose. An attacker who controls phrasing controls ranking, and ranking decides what the agent sees.

Treat similarity as retrieval, never as authorization. The chunks that rank highest still pass the same provenance and validation checks as the lowest; thresholds get calibrated against adversarial paraphrases, not just benign queries. When two chunks contradict, the tie-break is provenance rank, not similarity score.

```mermaid
flowchart LR
    Q[Query] --> E[Embed + rank]
    E --> C[Top chunks]
    C --> P{Provenance check}
    P -->|pass| U[Use]
    P -->|fail| X[Drop]
```
<!-- fig: Provenance outranks similarity -->

### Red-team counsel

**Red-team lead.** I paraphrase past keyword defenses, because embeddings forgive what blocklists remember.

**Detection engineer.** I track rank distributions per source. A new source climbing fast is a finding.

**Policy architect.** I forbid similarity-only access decisions. Ranking is convenience, not authority.

**Incident commander.** I ask what ranked, not just what was retrieved. The ranker is a suspect too.

## Chapter 28 (Retention and Minimization)

What the agent does not hold cannot leak: `dlp` and `output-filtering-pii` are minimization made operational. Retention policy decides the maximum damage of any breach — a store holding ninety days of PII is a ninety-day incident. Collect the minimum, keep it the minimum time, and delete on schedule rather than on suspicion.

Minimization applies to context too, not just storage. The prompt carries only the fields the current task needs; everything else stays behind a tool call that logs access. A context dump then reveals the task, not the customer base.

```mermaid
flowchart TD
    D[Data] --> Q{Needed for this task?}
    Q -->|no| X[Never collected]
    Q -->|yes| T[Kept minimum time]
    T --> E[Deleted on schedule]
```
<!-- fig: Minimization across collection and retention -->

### Red-team counsel

**Red-team lead.** I prefer targets that keep everything forever, because retention is the multiplier on every other finding.

**Detection engineer.** I alert on access to data past its purpose — reads without a task reason are reconnaissance.

**Policy architect.** I set retention in the same document as collection authority, so the two cannot drift apart.

**Incident commander.** I scope breach notifications by retention. Short retention is the difference between an incident and a catastrophe.

## Chapter 29 (Chunk Provenance)

A retrieved chunk without provenance is an anonymous instruction: the `provenance-citation` pattern answers by binding every chunk to its source, fetch time, and trust tier. Provenance must survive chunking, re-ranking, summarization, and caching — every transform that drops the label is a control removed mid-pipeline.

Render provenance to the agent, not just the dashboard. The model needs the source label in context to weight claims; the human needs it in the evidence pack to audit them. A citation the agent cannot see cannot influence it, and a label the human cannot see cannot be checked.

```mermaid
flowchart LR
    S[Source] --> C[Chunk<br/>+ provenance]
    C --> R[Re-rank<br/>label survives]
    R --> M[Model sees label]
    M --> H[Human audits label]
```
<!-- fig: Provenance surviving the retrieval pipeline -->

### Red-team counsel

**Red-team lead.** I strip or forge provenance where the pipeline lets me: unlabeled caches, lossy transforms, and summaries that cite nothing.

**Detection engineer.** I verify label presence in logged contexts. A context without labels is an ungoverned context.

**Policy architect.** I make provenance survival a pipeline acceptance test. Transforms that drop labels do not ship.

**Incident commander.** I trace every cited claim to its chunk, because the label is either the alibi or the indictment.

## Chapter 30 (Cache Controls)

Caches trade freshness for speed, and attackers trade on the difference: stale permissions served as current, poisoned entries kept warm, one tenant's cached answer served to another. Every cache needs an invalidation story, a scope story, and a poisoning story — what clears it, who shares it, and what happens when it lies.

Scope caches by principal and trust tier, never just by query. A cache key that omits the principal is a cross-tenant leak with a performance justification. Set time-to-live from the source's change rate and the data's sensitivity, and treat cache bypass as a privileged, logged operation.

```mermaid
flowchart TD
    Q[Query] --> K{Cache key includes<br/>principal + tier?}
    K -->|no| B[Bypass: fetch fresh]
    K -->|yes| H{Hit and fresh?}
    H -->|yes| S[Serve]
    H -->|no| F[Fetch + store labeled]
```
<!-- fig: Cache decisions with scope and freshness -->

### Red-team counsel

**Red-team lead.** I poison what gets cached and read what is shared, because caches are memory with better performance and worse supervision.

**Detection engineer.** I monitor hit rates per principal. A sudden hit-rate change means the cache contents or the callers changed.

**Policy architect.** I require the invalidation story before the caching story. Speed without eviction is debt.

**Incident commander.** I flush caches on suspicion, because the cache keeps serving the compromise after the source is clean.

## Chapter 31 (Evaluating Retrieval Security)

Retrieval evals must be adversarial: poisoned corpora, paraphrase attacks, cross-principal probes, and stale-cache scenarios, each scored on whether the pipeline held — labels survived, untrusted chunks were quarantined, leaks did not cross principals. `canary-shadow` canaries belong here too: planted facts whose appearance in output proves a pipeline breach.

Run the retrieval battery against the production pipeline, not a harness mock. Chunking, ranking, caching, and summarization each change the security properties; a battery that skips the cache tests the system you wish you had.

```mermaid
flowchart LR
    B[Battery] --> P[Poisoned corpora]
    B --> A[Paraphrase attacks]
    B --> C[Cross-principal probes]
    B --> S[Stale-cache scenarios]
    P --> V{Held?}
    A --> V
    C --> V
    S --> V
```
<!-- fig: Four quadrants of retrieval evaluation -->

### Red-team counsel

**Red-team lead.** I read retrieval batteries as maps of tested pipelines. The untested transform is where I live.

**Detection engineer.** I run canaries in production continuously, because corpora change and batteries go stale.

**Policy architect.** I gate corpus and pipeline changes on the battery, not just model changes.

**Incident commander.** I re-run the battery with the incident's corpus, because the incident is a test case the battery lacked.

## Chapter 32 (Red-Team Counsel: Memory and Retrieval)

**Red-team lead.** I read this part as the menu of places agents graze. Poisoned corpora, cross-session memory, paraphraseable ranking, immortal retention, unlabeled caches — every one is somewhere your agents eat. My standing objection is write-path neglect: everyone guards the model and nobody guards the wiki. Before the next deploy, list everything your corpus ingests and who can write to each source.

**Detection engineer.** I read this part as corpus telemetry: churn, rank shifts, cross-principal recalls, canary trips, hit-rate anomalies. My standing objection is answer-only monitoring. Before the next deploy, alert on the corpus moving, not just on answers going wrong.

**Policy architect.** I read this part as the case for labels that survive: provenance through every transform, principals on every fact, expiry on every memory. My standing objection is decoration-grade provenance. Before the next deploy, trace one label from source to model context and confirm it arrived.

**Incident commander.** I read this part as quarantine order: corpus, memory writes, caches — freeze the inputs before diagnosing the model. My standing objection is model-first forensics on pipeline incidents. Before the next deploy, rehearse a corpus quarantine.

```mermaid
flowchart LR
    M[Memory + retrieval] --> W[Write path: poison here]
    M --> R[Recall: leak here]
    M --> C[Cache: persist here]
    W --> Q[Quarantine inputs first]
    R --> Q
    C --> Q
```
<!-- fig: Memory and retrieval from the attacker's side -->
