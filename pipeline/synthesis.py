import json
from pathlib import Path
from pipeline.specialists.base import call_claude


async def run_synthesis(out_dir: Path, fingerprint: dict) -> dict:
    specialist_files = ["architecture.md", "internals.md", "security.md",
                        "performance.md", "dependencies.md", "rendering.md"]

    combined = ""
    for fname in specialist_files:
        fpath = out_dir / fname
        if fpath.exists():
            combined += f"\n\n=== {fname} ===\n{fpath.read_text(encoding='utf-8')}"

    prompt = f"""You have read the full specialist analysis of the {fingerprint.get('name', 'unknown')} codebase.
Your job: synthesise it into a coherent narrative and surface what's genuinely interesting.

Return ONLY valid JSON — no explanation, no markdown wrapper.

{{
  "name": "<repo name>",
  "description": "<2-3 sentences: what this system is and who it's for. No jargon. A PM should understand it.>",
  "narrative": "<3-5 sentences: the story of this system. How do the pieces connect? What problem does the architecture solve?>",
  "what_is_interesting": [
    "<the single most clever or unusual engineering decision in this codebase — be specific>",
    "<second most interesting thing>",
    "<third — only include if genuinely interesting, not filler>"
  ],
  "cross_cutting_concerns": [
    "<any finding that connects multiple specialist areas — e.g. an architecture decision that creates a security risk>"
  ],
  "section_summaries": {{
    "architecture.md": "<one sentence summary of the architecture findings>",
    "internals.md": "<one sentence summary>",
    "security.md": "<one sentence summary>",
    "performance.md": "<one sentence summary>",
    "dependencies.md": "<one sentence summary>",
    "rendering.md": "<one sentence summary or omit if not applicable>"
  }}
}}

Specialist analysis:
{combined[:40000]}"""

    raw = call_claude(prompt, max_tokens=2048)
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())
