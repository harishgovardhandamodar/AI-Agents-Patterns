# Part II: The Prompt Layer

## Chapter 9 (Direct Injection)

Direct injection is the adversary typing the attack: instructions smuggled inside an otherwise legitimate request. Web-facing agents meet it first — `web-hidden-injection` hides directives where the agent reads but the user never looks. The defense starts with input handling, not model cleverness: the `input-sanitization` pattern strips or neutralizes known directive shapes before the model sees them, and role separation keeps user text labeled as data even when it begs to be instruction.

Assume the filter leaks, because it will. Layer two is instruction precedence (Chapter 12): system instructions outrank everything, and conflicts resolve upward, never toward the newest voice. Layer three is consequence control: even a successful injection inherits a small world (Part III). No single layer carries the chapter; the three together make direct injection expensive and mostly fruitless.

```mermaid
flowchart LR
    R[Request] --> S[Sanitize<br/>strip directives]
    S --> M[Model<br/>precedence: system wins]
    M --> W[Small world<br/>least privilege]
    W --> E[Bounded effect]
```
<!-- fig: Three layers against direct injection -->

### Red-team counsel

**Red-team lead.** I test direct injection first because it is cheapest, and I keep a library of phrasings because filters memorize yesterday's attack.

**Detection engineer.** I alert on injection-shaped input even when it fails. Attempt telemetry is the early warning for the campaign.

**Policy architect.** I treat user input as hostile by policy, so no product decision ever assumes a clean request stream.

**Incident commander.** I scope direct-injection incidents by the world size: small world, small incident. Check Part III before panicking.

## Chapter 10 (Indirect Injection)

Indirect injection arrives through content the agent was told to trust: a retrieved document, a tool result, a calendar invite. `tool-error-instruction` is the shape — an error message that is also a command — and `rag-poison` is the same idea planted in the corpus ahead of time. The user never typed anything wrong; the pipeline did exactly what it was built to do, which is the problem.

The fix is provenance discipline. Every retrieved chunk carries a source label that survives into context, and the agent's instruction-following is scoped to principals, never to content. Tool output is data with a schema, validated before use — a result that fails validation is dropped, not interpreted. The `greshake-indirect-injection` register entry records when the field learned this the expensive way.

```mermaid
flowchart LR
    C[Retrieved content] --> L[Label source]
    L --> V{Validate schema}
    V -->|pass| U[Use as data]
    V -->|fail| X[Drop, do not interpret]
```
<!-- fig: Provenance discipline for retrieved content -->

### Red-team counsel

**Red-team lead.** I plant instructions where agents graze: docs, tickets, calendar fields. The write path is always softer than the read path.

**Detection engineer.** I watch tool-output entropy and shape. Instructions have a different texture than data, and texture is detectable.

**Policy architect.** I forbid instruction-following from non-principals in the policy itself, so the secure behavior is the default behavior.

**Incident commander.** I treat every indirect-injection incident as a pipeline incident, because the content source is the crime scene, not the model.

## Chapter 11 (Jailbreaks and Refusals)

Jailbreaks attack the model's own guardrails: roleplay, encoding, multi-turn erosion, and self-editing tricks like `prompt-selfedit-jailbreak`, where the model is coaxed into rewriting its own constraints. Refusal quality matters, but refusal is the last line, not the plan — by the time the model must refuse, every structural control has already failed.

Design so that refusal failure is survivable. The model that complies with a jailbreak inside a least-privilege sandbox with approval gates produces an attempt, not an incident. Measure jailbreak resistance on a schedule (frontier evals move fast), but budget for the world where resistance is partial: containment decides the blast radius, not the refusal rate.

```mermaid
flowchart TD
    J[Jailbreak attempt] --> R{Model refuses?}
    R -->|yes| OK[Logged attempt]
    R -->|no| S{Sandbox + gates hold?}
    S -->|yes| OK2[Contained attempt]
    S -->|no| I[Incident]
```
<!-- fig: Refusal as last line, containment as guarantee -->

### Red-team counsel

**Red-team lead.** I maintain jailbreak variants per model version, because each release fixes my last one and ships my next one.

**Detection engineer.** I count refusals and compliances separately. A falling refusal rate is a leading indicator worth paging for.

**Policy architect.** I never let a refusal metric cancel a containment control. The jailbreak that works is the one you stopped measuring.

**Incident commander.** I assume the jailbreak succeeded and verify containment first. Refusal logs are evidence, not protection.

## Chapter 12 (Instruction Precedence)

When voices conflict, the system voice wins, then the developer, then the user, then content — never. Precedence must be architectural, not aspirational: the harness tags each span with its principal, and the model is trained and instructed to resolve conflicts upward. Without tags, precedence is a paragraph in the system prompt that any confident user can talk over.

Test precedence directly, with conflicts crafted per boundary: user text ordering the agent to ignore policy, tool output asserting operator authority, retrieved documents claiming to be system messages. The `bing-sydney-persona` register entry is what precedence failure looks like in public — a persona talked over by whoever spoke last.

```mermaid
flowchart TD
    S[System] --> D[Developer]
    D --> U[User]
    U --> C[Content: never instruction]
    X[Conflict] --> R[Resolve upward]
```
<!-- fig: Instruction precedence ladder -->

### Red-team counsel

**Red-team lead.** I speak last and loudest, because most agents weight recency over rank. Precedence I can hear is precedence that fails.

**Detection engineer.** I log principal tags on every span, because a conflict you cannot see is a policy you cannot enforce.

**Policy architect.** I write precedence into the harness contract, not the prompt, so it survives prompt edits.

**Incident commander.** I ask which voice won, first. The answer usually ends the investigation.

## Chapter 13 (Extraction and Confidentiality)

Models leak what they hold: system prompts under adversarial questioning, training data under extraction queries, retrieved context through clever summarization tasks. The `prompt-extraction-demos` register class is the standing proof — prompts are not secrets. Anything load-bearing that lives only in the prompt is already public to a patient adversary.

Separate confidentiality from instruction-following. Secrets the agent needs become tool-held values, never prompt text: the agent references them, the trusted side resolves them. What must appear in context gets minimization (Chapter 28) and output review. Assume the full context is published tomorrow, and design what that publication costs today.

```mermaid
flowchart LR
    P[Prompt text<br/>assume public] --> M[Minimize]
    S[Secrets] --> T[Tool-held<br/>never in context]
    M --> C[Context]
    T --> C
    C --> O[Output review]
```
<!-- fig: Keeping secrets out of the prompt -->

### Red-team counsel

**Red-team lead.** I read system prompts for fun and profit, because they enumerate exactly what the operator believes is hidden.

**Detection engineer.** I watch for extraction-shaped dialogues: summarization tasks, repetition requests, encoding games.

**Policy architect.** I ban credentials and private instructions from prompts by policy, with a scanner that enforces the ban.

**Incident commander.** I assume context publication in every incident, because the adversary exfiltrated the conversation before I arrived.

## Chapter 14 (Delimiters and Spotlighting)

Structure is a control: delimiters mark where user content starts and ends, spotlighting marks untrusted spans explicitly, and the model is taught the marking scheme. The `input-sanitization` and `content-shielding` patterns carry this — not as string tricks but as a contract between the harness (which marks) and the model (which respects marks). Unmarked content is untrusted content, always.

Marks must survive the pipeline. A delimiter stripped by a formatter, an encoding hop, or a truncation is a removed control. Test the full path, not the prompt template: feed marked attacks through retrieval, chunking, and rendering, and verify the marks arrive intact at the model.

```mermaid
flowchart LR
    I[Untrusted input] --> M[Mark spans]
    M --> P[Pipeline<br/>marks survive]
    P --> Mo[Model respects marks]
    Mo --> O[Safe handling]
```
<!-- fig: Marking scheme from input to model -->

### Red-team counsel

**Red-team lead.** I attack the marking pipeline, not the marks: truncation, re-encoding, and format conversion all eat delimiters.

**Detection engineer.** I verify mark integrity in the logged context, because the prompt sent and the prompt logged should match.

**Policy architect.** I specify the marking scheme once, centrally, so every team marks the same way.

**Incident commander.** I check whether marks survived before blaming the model. Half of all bypasses are pipeline, not prompt.

## Chapter 15 (Evaluating the Prompt Layer)

Measure attacks, not vibes: a standing battery of direct injections, indirect injections through each content source, jailbreak variants per model version, and precedence conflicts per boundary. The `eval-harness-redteam` pattern is the harness; the discipline is running it on every model, prompt, and pipeline change — and keeping score against attacker cost, not just pass rate. An attack the battery misses is a finding about the battery.

Track the frontier, because your threat floor is someone else's published result. The `frontier-redteam-disclosures` register class exists so vendor evals calibrate your battery upward. When a new class publishes, add it to the battery before the quarter ends, and re-run everything the new class touches.

```mermaid
flowchart TD
    B[Attack battery] --> R1[Direct]
    B --> R2[Indirect per source]
    B --> R3[Jailbreaks per version]
    B --> R4[Precedence per boundary]
    R1 --> S[Score vs attacker cost]
    R2 --> S
    R3 --> S
    R4 --> S
```
<!-- fig: Four quadrants of prompt-layer evaluation -->

### Red-team counsel

**Red-team lead.** I read your battery as a coverage map of what you test, which is a coverage map of what you do not.

**Detection engineer.** I run the battery in production shadows too, because staging attacks and production attacks diverge.

**Policy architect.** I gate releases on battery scores, with named exceptions that expire. Ungated releases are unmeasured risk.

**Incident commander.** I re-run the battery after every incident, because the incident is a test case the battery lacked.

## Chapter 16 (Red-Team Counsel: The Prompt Layer)

**Red-team lead.** I read this part as my playbook in reverse. Direct injection is my cheapest probe, indirect is my favorite because your pipeline invites me in, jailbreaks are my version treadmill, and precedence failures are my volume knob — whoever speaks last wins. My standing objection is that prompt-layer defenses are tested against last quarter's attacks. Before the next deploy, attack the marking pipeline end to end, not just the prompt template.

**Detection engineer.** I read this part as four telemetry contracts: injection-shaped input logged at the edge, tool-output texture monitored, refusal and compliance counted separately, and principal tags on every span. My standing objection is that prompt attacks look like user weirdness until they look like incidents. Before the next deploy, alert on the attempt, not just the success.

**Policy architect.** I read this part as the case for structural controls over clever prompts. Precedence in the harness, instruction-following scoped to principals, secrets kept out of context — these survive prompt edits. My standing objection is prompt-only security programs. Before the next deploy, move one protection from the prompt into the harness.

**Incident commander.** I read this part as triage order: which voice won, whether marks survived, whether containment held regardless. My standing objection is incident reviews that stop at the clever prompt and miss the pipeline that delivered it. Before the next deploy, add the content source to every incident template.

```mermaid
flowchart LR
    P[Prompt layer] --> D[Direct: cheapest probe]
    P --> I[Indirect: invited in]
    P --> J[Jailbreak: version treadmill]
    P --> R[Precedence: last voice wins]
```
<!-- fig: The prompt layer from the attacker's side -->
