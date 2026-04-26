import json
from pathlib import Path
from pipeline.specialists.base import call_claude

DECODE_CONTEXT = """
You are reviewing the output of a tool called "decode".

WHAT DECODE IS:
A CLI tool that accepts any GitHub repo URL or local path and produces a diagram-rich,
narrative-driven report that teaches you how the system works — architecture, design
patterns, internals, security, rendering pipeline, constraints, and WHY decisions were made.

THE GAP IT FILLS:
Every engineer who clones an unfamiliar repo spends days building a mental model a senior
teammate could transfer in 30 minutes. Decode compresses that. No existing tool does this.

TARGET AUDIENCE: SDE-1 to Staff engineer. An SDE-1 who has never seen the repo should
understand sections 1-5. Senior/Staff get depth in appendices.

NON-NEGOTIABLE QUALITY RULES:
1. Every technical term explained on first use (no unexplained jargon — ever)
2. Analogies BEFORE technical details — always
3. Short sentences — max 20 words where possible
4. Every specific claim must cite file:line
5. WHY alongside every WHAT — never state a decision without explaining why
6. Diagrams for anything with 3+ moving parts
7. Diagrams-first — visuals are the backbone, text supports them

WHAT GOOD LOOKS LIKE:
- README: A PM who has never seen the repo understands it in 30 seconds
- architecture.md: The Mermaid diagram IS the explanation. Text fills in the why.
- internals.md: "When you do X, here's exactly what happens..." — a story, not a list
- security.md: Real findings with severity + file:line. Not generic OWASP boilerplate.
- performance.md: Specific hot paths named. "Breaks at 10x because of X at file:line"
- rendering.md: The pipeline as a narrative with a flow diagram. Stage-by-stage.

WHAT BAD LOOKS LIKE:
- Jargon walls (47+ unexplained terms — this happened in v1)
- Lists of facts with no WHY
- Vague claims ("uses efficient caching") without specifics
- Generic OWASP checklist with no repo-specific evidence
- Diagrams that are just boxes with no labels or flow
- Missing file:line references for claims
"""

REVIEW_FILES = [
    "README.md",
    "architecture.md",
    "internals.md",
    "security.md",
    "performance.md",
    "dependencies.md",
    "rendering.md",
]


async def run_review(out_dir: Path, repo_name: str) -> Path:
    """Read all output files and produce a structured REVIEW.md."""
    files_content = {}
    for fname in REVIEW_FILES:
        fpath = out_dir / fname
        if fpath.exists():
            files_content[fname] = fpath.read_text(encoding="utf-8")

    if not files_content:
        raise ValueError(f"No output files found in {out_dir}")

    combined = "\n\n".join(f"=== {k} ===\n{v}" for k, v in files_content.items())

    prompt = f"""{DECODE_CONTEXT}

You are reviewing the decode output for the "{repo_name}" repository.

Review every file present. For each file produce:
1. A score out of 10 with one-line justification
2. What's good (be specific — quote the good parts)
3. What's missing or wrong (be specific — quote the problem)
4. One concrete suggestion to improve the specialist agent prompt that produced this file

Then produce an overall assessment:
- Overall score (average, with your weighting reasoning)
- The single most important thing to fix across all files
- The single best thing about this output worth preserving
- 3 specific prompt improvements for the specialist agents (ranked by impact)

Format your output as clean markdown so it can be saved as REVIEW.md.
Use this structure:

# Decode Output Review — {repo_name}

## File Reviews

### README.md — X/10
**What's good:** ...
**What's missing/wrong:** ...
**Agent prompt improvement:** ...

### architecture.md — X/10
...

(repeat for each file)

## Overall Assessment

**Overall score:** X/10
**Why:** ...

**Most important fix:** ...
**Best thing to preserve:** ...

## Agent Prompt Improvements (ranked by impact)
1. ...
2. ...
3. ...

---

Output files to review:
{combined[:50000]}"""

    review = call_claude(prompt, max_tokens=4096)
    review_path = out_dir / "REVIEW.md"
    review_path.write_text(review, encoding="utf-8")
    return review_path
