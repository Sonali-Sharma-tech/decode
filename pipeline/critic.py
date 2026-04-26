import json
from pathlib import Path
from pipeline.specialists.base import call_claude

REVIEW_FILES = ["architecture.md", "internals.md", "security.md",
                "performance.md", "dependencies.md", "README.md"]


async def run_critic(out_dir: Path) -> list[dict]:
    """Review all output files. Return list of corrections or empty list if clean."""
    files_content = {}
    for fname in REVIEW_FILES:
        fpath = out_dir / fname
        if fpath.exists():
            files_content[fname] = fpath.read_text(encoding="utf-8")[:6000]

    if not files_content:
        return []

    combined = "\n\n".join(f"=== {k} ===\n{v}" for k, v in files_content.items())

    prompt = f"""You are a technical writing critic. Review these analysis files for quality issues.

Return ONLY valid JSON — no explanation.

Check each file for:
1. Jargon used without explanation (first use of a technical term must have a plain-English explanation)
2. Claims made without file:line references (specific facts need locations)
3. Missing sections (e.g. architecture.md should have System Overview, HLD, LLD, Design Patterns, Data Model)
4. Vague "what" without "why" (every design decision must explain why it was made)

Return this shape — empty array means the file is clean:
[
  {{
    "file": "<filename>",
    "issues": [
      {{
        "type": "jargon | missing_reference | missing_section | missing_why",
        "location": "<quote the problematic text or section name>",
        "fix": "<specific correction to apply>"
      }}
    ]
  }}
]

Only include files that have real issues. If everything is clean, return [].

Files to review:
{combined}"""

    raw = call_claude(prompt, max_tokens=2048)
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    try:
        return json.loads(raw.strip())
    except json.JSONDecodeError:
        return []


async def apply_corrections(corrections: list[dict], out_dir: Path) -> None:
    """Apply critic corrections to affected files — one pass only."""
    for item in corrections:
        fname = item.get("file")
        issues = item.get("issues", [])
        if not fname or not issues:
            continue

        fpath = out_dir / fname
        if not fpath.exists():
            continue

        content = fpath.read_text(encoding="utf-8")
        issues_text = "\n".join(
            f"- [{i['type']}] At: \"{i['location']}\" → Fix: {i['fix']}"
            for i in issues
        )

        prompt = f"""Apply these corrections to the markdown document. Return the full corrected document only.

Corrections to apply:
{issues_text}

Document:
{content}"""

        corrected = call_claude(prompt, max_tokens=5000)
        fpath.write_text(corrected, encoding="utf-8")
