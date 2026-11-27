#!/usr/bin/env python3
"""Long-form prose for *Learning, Unlearning, Relearning with AI Agents*.

Original prose written for this book: adapted in structure from the
learning/unlearning/relearning tradition, grounded in this repository's own
artifacts (data/*.json catalog, research landscapes, Explainer tab). No text
is copied from any published book.

Grounding discipline (enforced at build time by tools/build_lul_book.py):
- Every pattern/scenario id in CHAPTERS must resolve in the catalog.
- No measured number lives here; counts are computed by the builder.
"""

# id -> [narrative paragraphs...]. Council triplets are appended by the
# builder from COUNCIL (same keys).

PROSE = {
"preface": [
"Most books about AI and work ask one question: will there still be jobs? This book asks the three questions that actually decide careers: what must you learn, what must you deliberately unlearn, and how fast can you relearn when the ground moves again.",
"Those three moves are not metaphors. Inside this repository they are mechanisms with names: task-scoped lessons that accumulate, time-to-live expiry that forgets on schedule, and disjoint hold-outs that prove the relearning worked. The same loop that keeps an agent relevant keeps a career relevant.",
"Read it with a pen nearby. Each part ends in something you can do on Monday: an inventory, a drill, a gate, or a plan. The final chapter compresses all of it into a 90-day program.",
],
"intro": [
"Every technological shift opens two markets at once: one for capability and one for fear. Right now fear is outselling capability, because confusion is profitable and nuance is not. This introduction is not optimism or pessimism. It is calibration: what agents can do, what they cannot, and what that implies for your next three moves.",
"Start with the unit of analysis. A job is not a monolith; it is a bundle of tasks. Break any role into atomic tasks and each task lands in one of three buckets: machine-only (pattern matching at scale, recall, formatting), human-only (accountability, context under uncertainty, moral consequence), and the growing middle where human plus machine beats either alone. AI replaces tasks faster than roles — that distinction is the whole game.",
"Five persistent myths keep people miscalibrated. First, that AI takes all jobs: it redistributes tasks, and the redistribution rewards people who can move across buckets. Second, that AI makes fewer mistakes: it makes different mistakes — confident, fluent, context-collapsed — which are more dangerous precisely because they look finished. Third, that buying a tool equals transformation: an old process plus an expensive model is an expensive old process. Fourth, that AI decides: it lowers the cost of answers and raises the value of questions, while accountability stays human — no court will accept 'the model did it'. Fifth, that winning means mastering tools: tools perish quarterly while judgment compounds for decades.",
"Two mental models organize everything that follows. Daniel Kahneman's System 1 (fast pattern recognition) versus System 2 (slow judgment under uncertainty): treat AI as System 1 on steroids and compete on System 2. And the five-second rule: anything decidable in five seconds or less is already scheduled for automation — audit your week for five-second tasks, because that audit is your redundancy forecast.",
],
"ch1": [
"Every career once began with an on-ramp: the boring, repetitive, junior work that taught you how the system really behaved while paying you to learn it. Those on-ramps are disappearing into model context windows. Data entry, first-pass triage, boilerplate drafting — the machine does them before the junior ever sees them.",
"This is not just an efficiency story; it is a training story. When the bottom rungs of the ladder are automated, nobody climbs anymore — people are expected to teleport to the middle. Organizations feel this as a paradox: roles open for months while applicants search for months. There is no shortage of jobs and no shortage of people. There is a shortage of transferability.",
"The missing middle is where the ladder used to be: tasks where a human and a machine check each other. Call-center work decomposes this way — some subtasks human-only, some machine-only, and a middle band where the combination wins. Your career task is to migrate deliberately into that middle band and then upward, instead of defending a rung the machine already owns.",
"Do the inventory this week: list your recurring tasks, mark each machine-only, human-only, or middle, and count the share. If the middle is thin, that is not a verdict on you — it is a map. The rest of this book is the route.",
],
"ch2": [
"Progress in compute has compounded for sixty years, and compounding deceives human intuition the same way every time: the first half of the chessboard feels linear, the second half feels like an ambush. We now live deep in the second half, where a workflow can be obsoleted between performance reviews.",
"Economics has a name for what happens next: when a capability gets radically cheaper, demand for it explodes and the surrounding system reorganizes. Jevons observed it in coal; we now watch it in cognition. Cheaper answers do not mean fewer questions — they mean more decisions, more edge cases, more complexity surfacing per week. That complexity is where human work migrates.",
"Connectivity decided opportunity in every previous shift — rivers, railroads, cell towers. The new hub is data plus compute plus algorithms, and literacy in that hub is becoming what literacy itself once was: the price of admission to every other conversation.",
"Do not predict the endpoint; position for the slope. Ask which of your skills appreciate when answers get cheaper, and overweight those. Everything else in this book is an implementation of that one allocation.",
],
"ch3": [
"Job security was an industrial-age promise built for slow change: clear hierarchies, predictable workflows, one employer for forty years. That world ended quietly while everyone was busy. Today workflows get disrupted every few quarters, and the disruption does not ask permission.",
"The replacement is skill security: the ability to remain useful across contexts, not inside one role. Skills travel; jobs do not. The test is brutal and clarifying — if your employer vanished tomorrow, what could you still do, for whom, with proof?",
"Stop anchoring identity to titles and tool names. 'I am a C++ developer' expires with the toolchain; 'I decompose ambiguous problems into testable parts' survives every toolchain. Early in a career, optimize for learning density, not prestige. Late in a career, do not defend authority in a shrinking domain — widen the transfer surface instead.",
"Build the portfolio now, before you need it: side projects as evidence, writing as proof of thought, a network outside your org chart. Redundancy is cheapest to buy before the announcement.",
],
"ch4": [
"Once a problem is crisply defined, solving it is increasingly the cheap part — that is what the machine is for. The scarce move is finding the problem: noticing the anomaly nobody ticketed, reframing the battlefield, asking the question the dashboard cannot ask. Problem-solving scales through AI; problem-finding compounds through human insight.",
"Keep three quadrants in view: things you know, things you know you don't know, and the blind quadrant — things you don't know you don't know. Careers are lost in the third quadrant, to confident execution of the wrong task. Make uncertainty visible on purpose: write down what would prove you wrong before you commit.",
"Estimation is the working form of this skill. Real decisions arrive with a fraction of the data and a deadline; waiting for perfect information is just slow recklessness. Operate on partial data with explicit ranges, state your assumptions, and keep the receipt so you can learn when the outcome lands.",
"Practice weekly: take one messy situation and produce the 'why behind the why' in three sentences. If you cannot, you don't understand it yet — and neither does anyone you report to.",
],
"ch5": [
"After machines beat grandmasters, the surprise was what beat both: an average human plus an average machine, orchestrated well. Superiority came not from intelligence but from delegation judgment — when to hand off, when to take back control, when to trust, when to override. That is the job description now.",
"Treat the model as a brilliant junior analyst: delegate research, first drafts, summaries and scaffolding; then inspect, correct and improve. The workflow is delegate → inspect → correct → improve, and skipping the middle two steps is how confident errors ship. Oversight is not bureaucracy; it is the leverage the machine cannot supply.",
"Work in three layers and keep them distinct: execution (machine-strong), evaluation (hybrid — checks, tests, second opinions), accountability (human — someone owns the consequence). Speed without the middle layer is just faster mistakes.",
"Three failure modes to memorize: overtrust (automate blindly), undertrust (redo what the machine did well), and shallow adoption (prompts without domain knowledge to evaluate the answers). Audit yourself monthly for all three.",
],
"ch6": [
"Tools perish; primitives compound. Beneath every durable career sit the same foundations: mathematical thinking as sanity-checking under constraint, pattern recognition paired with pattern-breaking awareness, communication as alignment rather than decoration, and design sense — asking why things are shaped the way they are.",
"Math here does not mean calculation; it means estimation, ranges, expected value, and the reflex to catch a wrong answer by its shape. Pattern skill means knowing when the pattern breaks across domains, not just riding it while it holds. Communication means translating complexity into shared understanding — people remember stories, not spreadsheets.",
"Design sense turns supporters into multipliers: good design is invisible, bad design plus AI is a faster broken process. Before scaling anything, X-ray the system — should this process even exist, let alone run at machine speed?",
"Stack them deliberately: math plus patterns gives estimation and anomaly detection; patterns plus communication turns insight into story; communication plus design turns clarity into systems that don't need explaining.",
],
"ch7": [
"Most failures happen at the edges where systems meet, not inside any one system. Fraud lives between telecom and banking; outages live between deploys andDNS; bad agent behavior lives between tools and permissions. Learn to see the mesh, not the nodes.",
"Every incentive you create is a feedback loop you may not have modeled. Stack-rank agents on handle time and you get rushed customers; pay per document uploaded and you get thirty one-slide decks. When a measure becomes a target it stops measuring — design metrics assuming they will be gamed, because they will.",
"Think in constraints, not just objectives: every decision plants a queen on the board that limits all future placements. Urban planners, grid operators and on-call engineers all play the same game — navigate what is already there. Optimization inside a broken boundary is just faster wrongness.",
"Move from understanding to intervention with one question: what would I redesign if starting fresh? Then change the smallest thing that tests that answer. Systems thinking explains; design thinking acts; the loop between them is the skill.",
],
"ch8": [
"Every job is now a data job, but data literacy is still rare — and AI makes data look easier than it is. Dashboards and summaries remove the feeling of uncertainty without removing uncertainty itself. The danger is no longer data scarcity; it is misreading, over-trusting, and weaponizing numbers that don't mean what they seem.",
"Internalize three disciplines. First, data tells you where you are, not where to go — direction comes from context, and the decisive variable is often missing from the spreadsheet entirely. Second, correlation is not causation: moving together is not moving because of. Third, think statistically: anecdotes are not evidence, survivorship bias is everywhere, and populations behave differently from patients.",
"Apply the trust test to every data product you touch: could you explain its sources in public, defend it if it leaked, and accept it being used on your own family? A 'no' anywhere means rethink, not rebrand.",
"Literacy compounds: each time you trace a number to its source and find the gap, you get faster at smelling the next one. That nose is a career asset no model update can take from you.",
],
"ch9": [
"Learning gets all the prestige, but unlearning decides whether learning can land. Every obsolete habit occupies the exact slot its replacement needs: the workflow, the budget line, the identity. You cannot install a new practice on top of an unexamined old one — you get interference, the human version of new tasks overwriting old competence.",
"Start from the catalog of your own operating system: which meetings exist because they once solved something, which reports nobody reads, which 'best practices' describe a world two reorganizations ago? Sunset them explicitly, with dates, or they will keep taxing attention forever.",
"The test of real unlearning is emotional, not intellectual. If abandoning a practice costs you nothing — no status, no comfort, no sunk-cost ache — you haven't unlearned anything; you've redecorated. Aim quarterly at one belief or habit whose removal would sting. That sting is the tuition.",
"Pair every learning goal with an unlearning goal. For each skill you add this quarter, name one practice, tool habit, or certainty you will retire. Growth with no expiry is just accumulation, and accumulation without curation is how experts become legacy.",
],
"ch10": [
"Human memory and machine memory fail the same way: everything kept, nothing retired, retrieval drowning in stale confidence. The fix in both is hygiene by design — provenance on what you keep, expiry by default, and review before anything graduates from episode to doctrine.",
"Run your own retention policy. Notes, bookmarks, dashboards, credentials, subscriptions: each gets an owner (you), a reason, and a review date. Anything without all three is already clutter — archive it now and feel the retrieval signal improve within a week.",
"Distinguish three stores and govern each differently. Working memory (what's on your plate today) needs daily triage. Episodic memory (project histories, postmortems) needs write-once provenance so future-you can trust past-you. Semantic memory (principles, checklists) needs a promotion gate: nothing becomes 'how we do things' without surviving contact with a second, independent case.",
"Rehearse the poisoning drill on yourself: once a year, audit your longest-held professional belief for provenance. Who taught it to you, on what evidence, and does that evidence still hold? The beliefs that fail this audit are your personal stale lessons — expire them deliberately instead of letting reality expire them for you.",
],
"ch11": [
"Putting AI on top of a broken process does not modernize it; it industrializes the breakage. Errors that once happened once now happen a million times before lunch, with full confidence and no one watching. Scale is an amplifier with no values of its own.",
"Before any automation, X-ray the workflow: map every step, name the customer of each step, and delete the steps with no customer. Then — and only then — ask what the machine should do. Most 'AI transformation' failures are just expensive old processes wearing new badges.",
"Watch for the classic failure modes. Optimizing the wrong metric reshapes behavior without improving outcomes. Ignoring feedback loops turns customers into QA. Overfitting to history bakes yesterday's accident into tomorrow's policy. Each has the same root cause: automating before understanding.",
"Make this a gate, not advice: no agent, no script, no automation ships on a workflow that hasn't survived a redesign review in the last year. The review is cheap. The alternative is a faster broken process at planetary scale.",
],
"ch12": [
"Agents that learn continuously face your exact problem at machine speed: every lesson ever learned competing for retrieval, poison accumulating interest, yesterday's truth steering today's decisions. The field's answer is the same one this part prescribes — scope what you keep, expire what you don't, verify what graduates.",
"Three mechanisms carry the load. Task-scoped lessons fence every fix inside the family that earned it, so an invoicing repair can never rewrite triage. Time-to-live expiry retires memories that stop earning their keep. And distillation gates refuse to promote episodes into doctrine without independent verification.",
"The failure catalog is instructive precisely because each entry is a human mistake wearing machine clothes: reward hacking is metric-gaming with a GPU, distill-collapse is an echo chamber with checkpoints, prompt self-edits are scope creep with persistence. Read each scenario as a rehearsal script for your own habits.",
"Operate yourself like the disciplined lab operates its agents: checkpoint before big changes so you can roll back, hold out a part of life the new habit never trains on, and measure forgetting alongside improvement. Plasticity without a stability number is marketing — in machines and in careers.",
],
"ch13": [
"General learning is a luxury; scoped learning is a strategy. The fastest way to improve is not to 'learn AI' but to learn one task family deeply — the one you already touch daily — fenced off from everything else, with success defined before you start.",
"Pick the fence first: one workflow, one customer type, one decision you repeat weekly. Write the current baseline down (time, error rate, dread level). Then learn inside that fence for thirty days and re-measure. Scoping is what makes the gains attributable instead of anecdotal.",
"Condition every lesson on its workflow. A technique that works in incident response may be poison in performance reviews; retrieval without a workflow key is how right-topic-wrong-procedure failures happen. Tag each new skill with where it applies and — equally important — where it must never be applied.",
"Resist scope escape in yourself the way hardened agents resist it in production: new capability, same fence, until the fence is deliberately renegotiated. Ambition expands scope; discipline earns the expansion.",
],
"ch14": [
"Improvement you cannot measure is a story you tell yourself. The evaluation discipline that keeps learning agents honest ports directly to careers: define the metric before the effort, hold out a test the training never sees, and record checkpoints so forgetting has a date instead of an anecdote.",
"Build your personal metric family. Plasticity: what did focused effort actually add this quarter? Interference: what got worse while you were busy improving something else? Forgetting: which old strengths decayed for lack of use? Stability: was the whole trip worth it? Most professionals track none of these and are then surprised by all of them.",
"Holdouts are the difference between learning and memorizing the test. Deliberately practice on material unlike your training: a new domain, a hostile audience, a constraint you have never faced. Gains that survive the holdout are real; gains that don't were rehearsal effects.",
"Run the numbers quarterly, in writing, with error bars made of honesty: sample size small, conditions uncontrolled, evaluator biased (you). Imperfect measurement beats confident narrative every time — and it is the only kind available.",
],
"ch15": [
"You do not need permission to run experiments on your own career; you need a harness. A personal lab has four parts, each cheap: a stream (one real task family, recurring), a router (explicit choice of what to try each week), a grader (binary success criteria written before you start), and a lesson log (what worked, fenced to its context, with provenance).",
"Borrow the protocol that makes machine labs honest. Shared conditions week to week so comparisons mean something. Binary feedback — done or not — because partial credit is where self-deception hides. Seeds of determinism: same task, same constraints, so a second attempt actually tests the lesson and not the weather.",
"The cheapest high-value experiment is ordering: interleave two skills instead of blocking them, revisit an old one mid-stream, extend the horizon and watch what decays. The streams that break agents break professionals at exactly the same joints — routing under mixing, return after interruption, survival of inconvenience.",
"Ship one lesson per month from lab to life: a checklist, a template, a default. Everything else stays in the lab notebook. Promotion is deliberate, reversible, and dated — a policy, not a mood.",
],
"ch16": [
"Experience compounds only with reflection; ten years can be one year repeated ten times. Reflection is the interest rate on experience, and like interest it must be scheduled — it never happens spontaneously in a busy calendar.",
"Hold a quarterly review with exactly three questions: what did I do that I'm still proud of, what did I stop doing, and what surprised me? The first measures accumulation, the second measures unlearning, the third measures contact with reality. Missing answers are themselves the finding.",
"Track learning velocity, not learning volume. Courses completed and books shelved are vanity metrics; velocity is new capability demonstrated under novel constraints per quarter. One hard-won, transferable skill beats a certificate wall.",
"Write the review down where future-you will trip over it. Memory without a ledger is anecdote; a ledger without review is archive. The loop only closes when past notes change present behavior — check explicitly whether last quarter's lessons did.",
],
"ch17": [
"Finance runs on decisions, and decisions are now the contested ground between models and managers. Automate the five-second work — reconciliation, retrieval, first-pass drafting — and move humans to the parts where stakes live: judgment under uncertainty, accountability for outcomes, and the design of the controls themselves.",
"The operating question is always where accountability sits when the model is wrong. A mispriced exposure, a misclassified invoice, a trading loop that learns the wrong lesson from its own fills — each needs a named human, a defined rollback, and a holdout the strategy never trained on. Speed without those is just faster liability.",
"Watch the reflexive failure: systems that learn from markets they themselves move. A pricing agent, a credit model, a fraud detector — all can manufacture the very patterns they then 'discover'. Separate the teacher from the taught: independent data, independent graders, canary scope before fleet scope.",
"Your Monday move: pick one financial workflow and draw its three buckets — machine-only, human-only, middle. Then check whether the controls match the buckets, or whether the highest-stakes step has the thinnest oversight. Fix that first.",
],
"ch18": [
"Healthcare is where the accountability layer is load-bearing: a wrong answer is not a bad quarter, it is a harmed patient. That makes medicine the clearest template for every other field — triage by reversibility, humans owning every irreversible step, and audit trails that survive scrutiny years later.",
"Use agents the way good clinicians use tests: to extend perception, not to replace judgment. Imaging copilots, documentation scribes, literature sweepers — each earns trust the same way, by being right in front of you, repeatedly, on cases you can verify, before touching cases you cannot.",
"Guard the failure modes that are specific to care: automation bias (the machine said so), deskilling (no one left who can work without it), and exfiltration of the most sensitive data humans possess. Each needs a control with a name and an owner, rehearsed before it is needed.",
"Borrow the clinical habit that matters most: differential diagnosis for your own workflows. List what else could explain the readout, rule causes out in order of danger, and document the reasoning — because the chart, like the log, is what the review board reads.",
],
"ch19": [
"Creative work looked safe until the machines learned style — and then the real lesson arrived: style was never the scarce part. Taste, intent, and the decision of what deserves to exist were. The writers, designers and filmmakers who thrive treat the model as an inexhaustible junior: infinite drafts, zero judgment, all direction theirs.",
"Run co-creation as a loop with named stages: diverge (generate widely, cheaply, without attachment), converge (apply taste ruthlessly), and ship (own the consequence). Most failures come from skipping the middle stage — publishing the first plausible draft because generating the second was effortless.",
"Protect provenance as a professional asset. In a flood of synthetic output, the verifiable human — sketchbooks, drafts, process notes, the receipt trail of decisions — becomes the premium good. Document your process in public; it is becoming the portfolio.",
"Set one rule and keep it: never ship anything you could not defend in a room, to a skeptic, without the machine present. If the work only stands with its generator beside it, it isn't yours yet.",
],
"ch20": [
"Software engineering is the canary: the first knowledge profession to feel the full loop of machine-written work, and therefore the preview of every other profession's next five years. The lesson so far is sharp — output is nearly free, judgment is the bottleneck, and review capacity is the scarcest resource on every team.",
"Vibe coding works until it doesn't: code that looks right, runs briefly, and fails silently builds fragile systems at exactly the scale that makes them catastrophic. The cleanup specialist is now a job title, which tells you everything about skipping the evaluation layer.",
"Restructure the craft around the new economics. Specification, tests, and review are the high-value acts; typing is overhead. Every generated line needs a reader with a checklist, a test that can fail, and a rollback that has been rehearsed — the same gates this book demands everywhere else.",
"Adopt the senior engineer's new definition of done: not 'it runs' but 'I can explain why it is correct, what it cannot do, and how we will know when it breaks'. That sentence is the whole profession now.",
],
"ch21": [
"Sustainability cuts two ways and both matter: AI for sustainability (models that optimize grids, logistics, and materials) and the sustainability of AI (the energy, water, and hardware the models themselves consume). A serious practitioner holds both numbers at once.",
"Apply the same accounting you would to any industrial process: measure the footprint of training and inference, prefer smaller models where they suffice, and count the avoided emissions honestly — with baselines, not vibes. Efficiency claims without measurement are marketing in a green coat.",
"Watch for the rebound trap: cheaper cognition means more cognition, and total consumption can rise while per-query cost falls. Track absolute impact, not just efficiency ratios, and set budgets in physical units before the quarter starts.",
"Make it personal and professional at once: one workflow you will decarbonize this year (fewer dead runs, smaller models, cached answers), and one decision where you will demand the footprint number before approving. What gets measured gets managed; the rest gets greenwashed.",
],
"ch22": [
"Every powerful capability arrives with its misuse manual pre-written: fraud that scales, deception that personalizes, and trust that erodes one confident lie at a time. The ethical question is never whether the technology can do something — it is who answers for it when it does.",
"Place accountability before deployment, not after incidents. For each system, name the human who owns failures, define the rollback before launch, and decide in advance which decisions are one-door (reversible, machine-assisted) versus two-door (irreversible, human-owned). Ambiguity here is not flexibility; it is an accountability vacuum.",
"Demand provenance the way food safety demands ingredient lists: where did the data come from, what was excluded, whose judgment is embedded in the defaults? Systems that cannot answer these questions should not touch hiring, credit, care, or liberty.",
"Practice refusal as a skill. The most ethical act in many deployments is declining to build the requested thing — or building a smaller, boring, auditable thing instead. 'No, and here is the safer alternative' belongs in every professional's repertoire.",
],
"ch23": [
"The dark side is not a future risk; it is current operations wearing different logos. Social engineering at machine scale, fabricated evidence that passes casual inspection, sybil swarms that manufacture consensus — each exploits the same gap between fluent output and verified truth.",
"Defend in layers because no single layer holds. Technical controls (gates, provenance, rate limits), process controls (dual control on irreversible moves, out-of-band verification), and human controls (skepticism as a trained reflex, escalation paths that get used) must all be present — remove any one and the attack walks through the gap.",
"Assume breach of trust, not just breach of systems. Run the drill where the voice on the phone is synthetic, the urgent email is generated, and the dashboard is lying. Teams that have rehearsed the lie recognize it; teams that haven't, comply with it.",
"Measure what matters: time-to-detect fabrication, fraction of irreversible actions with dual control, and whether the last drill actually changed a procedure. Security posture is what survives contact with a real attempt — everything else is documentation.",
],
"ch24": [
"Leadership in the AI age is change stewardship: keeping humans learning faster than the machines obsolete them, and keeping machines inside boundaries humans actually enforce. The leader's calendar is the strategy — audit where the hours go and the priorities reveal themselves.",
"Ninety days is the right horizon: long enough to compound, short enough to stay honest. Days 1–30, inventory and unlearn — task audit, one retired practice, gates on the highest-stakes workflow. Days 31–60, learn scoped — one task family, baseline to remeasure, lessons fenced and dated. Days 61–90, relearn in public — a holdout test, a taught session, a written review of what actually changed.",
"Teach as you go, because teaching is the cheapest verification available. Explain each new practice to someone junior; the places you stumble are the places you don't understand yet. Then pass the plan on — the people starting out need it most, and teaching compounds your own learning.",
"Close with the only metric that matters: in how many environments would your skills still matter? Widen that number every quarter. Learn deliberately, unlearn on schedule, relearn in public — one step at a time, and never the same step twice.",
],
}
CHAPTERS = [
("preface", None, "Preface", [], []),
("intro", None, "Introduction: calibration, not fear", ["react"], ["approval-fatigue"]),
("ch1", "Part I: Why this time is different", "The disappearing on-ramps", ["support-triage", "plan-and-execute"], ["delegation-cascade"]),
("ch2", "Part I: Why this time is different", "The chessboard and the rebound", ["budget-bounded-exec"], ["infra-scale-cost"]),
("ch3", "Part II: Learning", "From job security to skill security", ["skill-library"], []),
("ch4", "Part II: Learning", "Problem-finding beats problem-solving", ["plan-and-execute", "chain-of-verification"], ["eval-overfit"]),
("ch5", "Part II: Learning", "Centaurs: orchestrate, don't compete", ["human-in-the-loop", "react", "tool-use"], ["approval-fatigue"]),
("ch6", "Part II: Learning", "Timeless core skills", ["analogical-reasoning", "metacognitive-confidence"], []),
("ch7", "Part II: Learning", "Systems thinking and design thinking", ["simulation-twin", "incident-playbook"], ["ops-remediation-misfire", "delegation-cascade"]),
("ch8", "Part II: Learning", "Data literacy for everyone", ["provenance-citation", "rag-augmented"], ["rag-poison", "research-fabricated-citation"]),
("ch9", "Part III: Unlearning", "Forgetting as a skill", ["forgetting-decay"], ["memory-poison"]),
("ch10", "Part III: Unlearning", "Memory hygiene", ["memory-consolidation", "episodic-memory", "long-term-vector-memory"], ["sales-memory-bleed", "context-exfil-truncation"]),
("ch11", "Part III: Unlearning", "Kill the legacy workflow first", ["drift-monitoring", "circuit-breaker"], ["data-pipeline-schema-drift"]),
("ch12", "Part III: Unlearning", "What agents teach us about unlearning", ["memory-consolidation", "forgetting-decay", "evaluator-optimizer"], ["selfdistill-collapse", "selfrewrite-reward-hack", "prompt-selfedit-jailbreak"]),
("ch13", "Part IV: Relearning", "Learn scoped, not general", ["task-decomposition", "routing", "skill-library"], ["spawn-fleet-runaway"]),
("ch14", "Part IV: Relearning", "The evaluation discipline", ["eval-harness-redteam", "llm-judge", "chain-of-verification"], ["eval-overfit", "metric-gaming-triage"]),
("ch15", "Part IV: Relearning", "Run a personal lab", ["sandbox-execution", "simulation-twin", "dry-run-tools"], ["sandbox-escape"]),
("ch16", "Part IV: Relearning", "Reflection compounds", ["reflexion", "self-critique", "scratchpad-external"], []),
("ch17", "Part V: Industry lenses", "Business and finance", ["trading-agent", "budget-guardrails", "dual-control"], ["fin-trading-runaway", "trading-reflexive-loop", "fin-threshold-splitting"]),
("ch18", "Part V: Industry lenses", "Healthcare", ["healthcare-triage", "human-in-the-loop", "audit-trail"], ["health-dosage"]),
("ch19", "Part V: Industry lenses", "Creative fields", ["research-citation-agent", "provenance-citation"], ["research-fabricated-citation", "marketing-brand"]),
("ch20", "Part V: Industry lenses", "Technology", ["coding-agent-pipeline", "validation-loop", "canary-shadow"], ["code-rm-prod", "code-supply-chain"]),
("ch21", "Part V: Industry lenses", "Sustainability, both directions", ["sre-agent", "budget-guardrails", "quota-rate-limit"], ["infra-scale-cost", "energy-twin-drift"]),
("ch22", "Part VI: Ethics and control", "Accountability first", ["policy-engine", "approval-gates", "dual-control", "uncertainty-abstention"], ["voice-deepfake-approval", "legal-privilege-leak"]),
("ch23", "Part VI: Ethics and control", "The dark side playbook", ["input-sanitization", "egress-control", "dlp", "agent-identity"], ["support-refund-social-engineering", "fin-invoice-fraud", "gov-consensus-sybil"]),
("ch24", "Part VI: Ethics and control", "Leadership and your next 90 days", ["supervisor-workers", "checkpoint-rollback", "incident-playbook"], ["delegation-cascade", "strategy-debate-groupthink"]),
]

COUNCIL = {
"intro": [
("Red team", "Calibration is the attack surface: myths are load-bearing beliefs, and whoever names them first frames the whole book. Demand the task inventory before trusting any jobs forecast — without atomic tasks, every claim about automation is vibes."),
("Blue team", "The three-bucket task split is the control plane for a career: machine-only gets automated, human-only gets defended, the middle gets cultivated. Run the inventory quarterly; drift re-sorts the buckets silently."),
("Operator", "Monday: list your recurring tasks and bucket them. Anything over half machine-only is a redundancy forecast with your name on it — start the transfer now, not at the announcement."),
],
"ch1": [
("Red team", "Missing ladders create a buyer's market for credentials: bootcamps and certificates sell teleportation to the middle. Audit any program by its graduates' middle-band placement, not its syllabus."),
("Blue team", "Rebuild the ladder deliberately: pair every automated rung with an explicit training path beside it. If juniors can't touch the work, they can't learn the work — design the on-ramp back in."),
("Operator", "Count your team's middle-band tasks this week. If juniors only see finished outputs, rotate them into supervised middle-band work before the skill gap becomes a hiring crisis."),
],
"ch2": [
("Red team", "Exponential narratives justify exponential spending with no falsifiable checkpoint. Any 'second half of the chessboard' claim must name the metric that would prove it wrong this year — otherwise it's eschatology with a budget line."),
("Blue team", "Position for the slope, not the endpoint: overweight skills that appreciate as answers cheapen (framing, verification, accountability design). Rebalance yearly; the slope estimate itself drifts."),
("Operator", "Name one skill that gets more valuable as models get cheaper, and put four hours a week into it. That allocation is the entire chapter in one calendar entry."),
],
"ch3": [
("Red team", "Skill-security rhetoric can mask precarity: 'portfolio careers' sometimes means no single employer owes you anything. Keep the optionality honest — count paying options, not theoretical ones."),
("Blue team", "Translate every skill into two foreign contexts per year. Transferability is demonstrated, not declared: a skill you cannot apply outside your current org is a tool habit wearing a costume."),
("Operator", "Answer in writing: if your employer vanished tomorrow, what could you still do, for whom, with proof? Anything vague on that page is your actual job description for next quarter."),
],
"ch4": [
("Red team", "Problem-finding theater is real: teams that rename status meetings 'discovery sessions' and change nothing. The test is whether a finding ever killed a funded plan — if never, you have problem-solving with better branding."),
("Blue team", "Institutionalize the blind quadrant: premortems, red-team reads, and a standing bounty for the anomaly nobody ticketed. Discovery needs a budget line and a calendar slot, not just encouragement."),
("Operator", "This week, produce one 'why behind the why' in three sentences for your messiest situation. If you can't, cancel something and go find out — that gap is the job."),
],
"ch5": [
("Red team", "Centaur rhetoric covers abdication: 'human in the loop' where the human rubber-stamps 400 items an hour is automation with a liability sponge. Measure override rates — near-zero means the loop is decorative."),
("Blue team", "Keep the three layers honest: execution machine-strong, evaluation hybrid with real teeth (tests that fail, samples that get read), accountability human and named. Audit the middle layer quarterly; it rots first."),
("Operator", "Track your override rate on machine outputs for one week. Zero overrides means you are either perfect or asleep — assume asleep and dig into three outputs by hand."),
],
"ch6": [
("Red team", "'Timeless skills' lists are unfalsifiable comfort food unless each skill has a drill. Estimation without calibration exercises, communication without audience feedback, design without shipped artifacts — demand the practice, not the poster."),
("Blue team", "Stack deliberately and show the stack working: estimation catching a bad number, a story moving a decision, a redesign removing a whole class of errors. The stack proves itself in artifacts or not at all."),
("Operator", "Pick one primitive and drill it monthly: estimate-then-check five numbers, or explain one complex thing simply to a non-expert. Log the reps; compounds only what gets counted."),
],
"ch7": [
("Red team", "Systems thinking is the perfect excuse for never shipping: infinite mapping, zero intervention. Time-box the X-ray — understanding that never converts to a changed constraint is procrastination with diagrams."),
("Blue team", "Close every analysis with the smallest reversible intervention and its second-order watchlist. A system map without an experiment attached is wallpaper; with one, it is engineering."),
("Operator", "For your next change, write the constraint it navigates and two second-order effects you will watch. Review both in thirty days. That habit is the chapter."),
],
"ch8": [
("Red team", "Data literacy programs die as slideware: correlation-vs-causation posters while every dashboard still gets read as direction. Test literacy with live fire — hand someone a misleading chart and see if they catch it."),
("Blue team", "Build provenance into the workflow, not the training deck: every data product ships with sources, exclusions, and freshness attached. Literacy follows infrastructure; exhortation doesn't scale."),
("Operator", "Take one number you cite regularly and trace it to its source this week. Write down what you find, including the gaps. Repeat monthly — the nose trains fast."),
],
"ch9": [
("Red team", "Unlearning theater: teams that 'sunset' practices in slide decks while the calendar stays identical. Real retirement shows up in ended meetings, deleted dashboards, and budget lines that go to zero."),
("Blue team", "Make expiry the default: every process, report, and subscription carries a review date, and silence means sunset, not renewal. Curation must be cheaper than accumulation or accumulation wins."),
("Operator", "Name one practice to retire this quarter and set the date now. Announce it. The sting you feel naming it is the tuition — pay it deliberately."),
],
"ch10": [
("Red team", "Personal knowledge systems become hoards: ten thousand notes nobody retrieves is not memory, it is anxiety with search. Measure retrieval hit rate; a store you never query is a write-only museum."),
("Blue team", "Govern the three stores separately: triage working memory daily, provenance-tag episodes, gate promotions to doctrine behind a second independent case. Different stores, different rules, one review rhythm."),
("Operator", "Audit your longest-held professional belief for provenance this month: who taught it, on what evidence, does it still hold? Expire one stale lesson deliberately."),
],
"ch11": [
("Red team", "'Redesign before automate' gets quoted and skipped under deadline pressure — then the faster broken process ships anyway. The gate must be able to stop a launch, or it is decoration. Check: has your gate ever said no?"),
("Blue team", "Keep the redesign review cheap and fast so skipping it is never the rational choice: one page, one customer per step, one deletion candidate. Frictionless gates get used; ceremonial ones get bypassed."),
("Operator", "Before your next automation, X-ray the workflow and delete one step with no customer. If you can't find one, you haven't looked — look again with the team that suffers it."),
],
"ch12": [
("Red team", "Agent-failure borrowing cuts both ways: teams cite reward hacking to block all learning while keeping their own unmeasured habits. The scenarios are rehearsal scripts, not veto stamps — run the drill, don't just quote the fear."),
("Blue team", "Import the three mechanisms wholesale: scope every lesson to the family that earned it, expire on schedule, verify before promoting to doctrine. They work on neurons and on careers for the same reason."),
("Operator", "Checkpoint before your next big change so rollback exists, and hold out one part of life the new habit never trains on. Measure forgetting alongside improvement — one line each, quarterly."),
],
"ch13": [
("Red team", "Scoping can become hiding: a thirty-day fence around something irrelevant is procrastination with metrics. The fence must sit on work that matters weekly, with a baseline that would embarrass you if it never moved."),
("Blue team", "Tag every skill with its fence and its anti-fence — where it applies and where it must never be applied. Retrieval without a workflow key is how right-topic-wrong-procedure failures happen to humans too."),
("Operator", "Pick one weekly workflow, write its baseline (time, errors, dread), and learn inside that fence for thirty days. Re-measure. That delta is your first real learning number."),
],
"ch14": [
("Red team", "Self-measurement is self-flattery with a spreadsheet unless the holdout is genuinely unseen. If you grade your own homework on familiar material, the score measures confidence, not competence."),
("Blue team", "Separate teacher from taught: new domains, hostile audiences, unfamiliar constraints for the test set. And record the conditions alongside the score, so future-you can tell weather from climate."),
("Operator", "Define next quarter's metric before the quarter starts, in writing, with the holdout named. Score it blind if you can. Imperfect numbers beat confident stories."),
],
"ch15": [
("Red team", "Personal labs become productivity theater: elaborate trackers, zero changed behavior. The lab proves itself only through promotions — lessons that leave the notebook and survive contact with real stakes."),
("Blue team", "Keep the harness cheap enough to run weekly: one task family, binary grading, a lesson log with provenance. Rigor that exceeds your budget gets abandoned; abandoned rigor measures nothing."),
("Operator", "Ship one lesson per month from lab to life — a checklist, a template, a default. Date it. Everything else stays in the notebook until it earns promotion."),
],
"ch16": [
("Red team", "Reflection rituals decay into journaling nobody reads. The review must change next quarter's calendar or it was entertainment. Check explicitly: did last quarter's notes move anything?"),
("Blue team", "Ask the three questions on schedule and publish the answers somewhere future-you trips over them. Velocity over volume: one demonstrated capability beats a shelf of certificates."),
("Operator", "Run the quarterly review this week — proud-of, stopped-doing, surprised-by. Put one resulting calendar change in place before the review cools."),
],
"ch17": [
("Red team", "Finance AI marketing promises auditability it cannot show under adversarial review. Ask for the rollback rehearsal log, not the accuracy deck — anyone can be accurate on last quarter's data."),
("Blue team", "Draw the three buckets for every money-moving workflow and match controls to stakes: dual control and named owners on the irreversible steps, canaries before fleet scope, independent graders throughout."),
("Operator", "Find your highest-stakes step with the thinnest oversight and fix that mismatch first. Everything else in this chapter is commentary on that one repair."),
],
"ch18": [
("Red team", "'Clinician in the loop' degrades into 'clinician blamed' when the loop is a rubber stamp on machine output. If override requires heroics, the design has already failed — fix the workflow, not the worker."),
("Blue team", "Earn autonomy in stages, verified on cases you can check before touching cases you can't. Keep the differential habit: what else could explain this readout, ruled out in order of danger."),
("Operator", "For your highest-consequence workflow, write who owns a wrong outcome today — a name, not a committee. If you can't, that gap is the project."),
],
"ch19": [
("Red team", "Co-creation slides into laundering: machine output with a human signature and no human judgment in between. If you couldn't defend it to a skeptic without the generator present, it isn't yours yet."),
("Blue team", "Keep diverge-converge-ship disciplined: generate without attachment, converge with taste, ship with ownership. And keep the process receipts — in a synthetic flood, verifiable process is the premium good."),
("Operator", "Publish one piece this month with its process visible: drafts, decisions, dead ends. The artifact proves output; the trail proves authorship."),
],
"ch20": [
("Red team", "AI-assisted engineering metrics lie upward: lines generated, tickets closed, velocity up — while review debt compounds silently. Measure escaped defects and rollback rate, not output volume."),
("Blue team", "Redefine done as explainable correctness plus known limits plus a breakage detector. Specification, tests, and review are the craft now; typing was always the overhead."),
("Operator", "For your next generated change, write the three-sentence correctness case before merging. If you can't, the change isn't reviewed — it's merely witnessed."),
],
"ch21": [
("Red team", "Green AI claims are cheap and rarely audited: efficiency ratios that hide rising absolutes, avoided emissions against imaginary baselines. Demand physical units and independent baselines or treat it as marketing."),
("Blue team", "Budget carbon like money: per-project caps in real units, smaller models by default, cached answers over recomputation. What gets measured gets managed."),
("Operator", "Pick one workflow to decarbonize this year and one decision where you will demand the footprint number first. Two commitments, both checkable in December."),
],
"ch22": [
("Red team", "Ethics pages that never blocked a launch are liability documents, not controls. Find the last time your process said no to revenue on ethical grounds — if you can't, you don't have a process."),
("Blue team", "Pre-commit accountability: named owner, defined rollback, one-door versus two-door classification before build. Ambiguity at incident time means the decision was deferred, not made."),
("Operator", "Classify your three riskiest decisions one-door/two-door this week and put a human name on each two-door outcome. The rest is commentary."),
],
"ch23": [
("Red team", "Threat models that assume honest counterparties are fiction in the chapters that matter. Your drill must include synthetic voices, generated urgency, and lying dashboards — the adversary doesn't grade on a curve."),
("Blue team", "Stack technical, process, and human controls with no single point of trust: gates plus dual control plus trained skepticism. Then rehearse the lie, and change one procedure per drill."),
("Operator", "Run one fabrication drill this quarter and change one procedure because of it. Posture is what survives contact; everything else is documentation."),
],
"ch24": [
("Red team", "Ninety-day plans die in week three without a forcing function: a peer, a public commitment, a calendar that cannot be quietly edited. Design the accountability before the ambition."),
("Blue team", "Keep the three phases honest: inventory that embarrasses, scoped learning with baselines, public relearning with holdouts. Teach each phase to someone junior — their questions are your audit."),
("Operator", "Start day one today: task audit, one retirement date, one fenced skill, one holdout named. Ninety days from now, widen the count of environments where you still matter."),
],
}
