from pathlib import Path
from .base import call_claude, read_key_files, OUTPUT_RULES


async def run(fingerprint: dict, repo_path: Path, out_dir: Path) -> Path:
    code = read_key_files(repo_path, fingerprint)

    prompt = f"""You are an architecture specialist. Analyse this {', '.join(fingerprint['stack'])} codebase.

{OUTPUT_RULES}

Produce architecture.md with these sections:

## System Overview
A Mermaid diagram showing the major components and how they connect.
Then 3-5 sentences explaining what the system is and how the pieces fit together.
Use a real-world analogy to explain the overall structure.

## High-Level Design (HLD)
What are the major subsystems? How do they communicate?
Include a Mermaid diagram showing subsystem boundaries and communication paths.

## Low-Level Design (LLD)
Key modules/packages with their responsibilities.
Table format: | Module | Location | Responsibility (one sentence) |

## Design Patterns
List every significant design pattern used. For each:
- Pattern name
- Where it's used (file:line)
- WHY this pattern was chosen here (not just "for flexibility" — be specific)

## Data Model
What are the core data structures/entities?
How is data stored, passed between components, and transformed?

---

Codebase:
{code}

Fingerprint: {fingerprint}"""

    content = call_claude(prompt, max_tokens=4096)
    out_file = out_dir / "architecture.md"
    out_file.write_text(content, encoding="utf-8")
    return out_file
