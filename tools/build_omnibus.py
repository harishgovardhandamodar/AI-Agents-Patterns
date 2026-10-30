#!/usr/bin/env python3
"""Assemble the omnibus: every canonical deterministic book plus every
shipped humanized edition and supplement, in one volume.

Excluded by design: Books/Humanized/.axiom/* (lower-fidelity variant runs)
and superseded per-job runs (only the latest securing run is included, as
the sole humanized securing text).

Usage: build_omnibus.py [OUT.md]  (default Books/Collected/COMPLETE-WORKS.md)
Deterministic: same inputs always produce the same output.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PARTS = [
    ("Agentic Design Patterns and Guardrails (Deterministic)",
     "book/AGENTIC-PATTERNS-AND-GUARDRAILS.md"),
    ("Field Playbooks (Deterministic)", "book/FIELD-PLAYBOOKS.md"),
    ("Workflows (Deterministic)", "book/WORKFLOWS.md"),
    ("Rogue Agents (Deterministic)", "book/ROGUE-AGENTS.md"),
    ("OpenShell Reference Architecture (Deterministic)",
     "book/OPENSHELL-REFERENCE-ARCHITECTURE.md"),
    ("Self-Learning Agents (Deterministic)", "book/SELF-LEARNING-AGENTS.md"),
    ("Securing Agentic Systems (Deterministic)", "book/SECURING-AGENTS.md"),
    ("Agentic Design Patterns and Guardrails (Humanized)",
     "Books/Humanized/AGENTIC-PATTERNS-AND-GUARDRAILS.md"),
    ("Field Playbooks (Humanized)", "Books/Humanized/FIELD-PLAYBOOKS.md"),
    ("Workflows (Humanized)", "Books/Humanized/WORKFLOWS.md"),
    ("Rogue Agents (Humanized)", "Books/Humanized/ROGUE-AGENTS.md"),
    ("OpenShell Reference Architecture (Humanized)",
     "Books/Humanized/OPENSHELL-REFERENCE-ARCHITECTURE.md"),
    ("Self-Learning Agents (Humanized)",
     "Books/Humanized/SELF-LEARNING-AGENTS.md"),
    ("Securing Agentic Systems (Humanized, axiom run 2026-10-30)",
     "Books/Humanized/runs/SECURING-AGENTS-20261030-075133.md"),
    ("Securing Agentic Systems: A Survey",
     "Books/Humanized/SECURING-AGENTS-SURVEY.md"),
    ("Security and Privacy Policy of AI Agents and Agentic Operations",
     "Books/Humanized/AI-AGENT-SECURITY-PRIVACY-POLICY.md"),
]

HEADER = """# The Agentic Systems Collection

*The complete works: every canonical deterministic book, every shipped humanized edition, and both securing-agents supplements, in one volume. Assembled deterministically by tools/build_omnibus.py; see each part's provenance note for its source file.*

"""


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else \
        ROOT / "Books" / "Collected" / "COMPLETE-WORKS.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    chunks = [HEADER]
    for i, (title, rel) in enumerate(PARTS, start=1):
        text = (ROOT / rel).read_text(encoding="utf-8")
        # Demote the source's own H1 to a Part divider with provenance.
        text, n = re.subn(r"^# .*$", "# Part %d: %s" % (i, title), text,
                          count=1, flags=re.MULTILINE)
        assert n == 1, rel
        chunks.append(
            "<!-- omnibus provenance: %s assembled as Part %d -->\n\n" % (rel, i)
            + text.rstrip() + "\n")
    out.write_text("\n\n".join(chunks).rstrip() + "\n", encoding="utf-8")
    md = out.read_text(encoding="utf-8")
    print("wrote %s (%d lines, %d chars, %d mermaid)" % (
        out.relative_to(ROOT), len(md.splitlines()), len(md),
        md.count("```mermaid")))


if __name__ == "__main__":
    main()
