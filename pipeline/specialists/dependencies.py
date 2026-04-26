from pathlib import Path
from .base import call_claude, read_key_files, OUTPUT_RULES


async def run(fingerprint: dict, repo_path: Path, out_dir: Path) -> Path:
    code = read_key_files(repo_path, fingerprint)

    prompt = f"""You are a dependencies specialist. Analyse this {', '.join(fingerprint['stack'])} codebase.

{OUTPUT_RULES}

Produce dependencies.md with these sections:

## Dependency Overview
Mermaid graph showing the key dependencies and what they're used for.

## Key Dependencies
Table for every significant dependency:
| Package | Version | What It Does (with analogy) | Why This One (not an alternative) | Risk Level |

Risk levels: LOW (stable, maintained) / MEDIUM (active but could change) / HIGH (abandoned, vulnerable, or tightly coupled)

## Tight Couplings
Which dependencies would be hardest to replace?
What would it take to swap them out? (days / weeks / months — be specific)

## What's Interesting
Any unusual or clever dependency choices?
Any dependencies that are doing heavy lifting most people wouldn't notice?

---

Codebase:
{code}

Fingerprint: {fingerprint}"""

    content = call_claude(prompt, max_tokens=2048)
    out_file = out_dir / "dependencies.md"
    out_file.write_text(content, encoding="utf-8")
    return out_file
