from pathlib import Path
from .base import call_claude, read_key_files, OUTPUT_RULES


async def run(fingerprint: dict, repo_path: Path, out_dir: Path) -> Path:
    code = read_key_files(repo_path, fingerprint)

    prompt = f"""You are a performance specialist. Analyse this {', '.join(fingerprint['stack'])} codebase.

{OUTPUT_RULES}

Produce performance.md with these sections:

## Hot Paths
What are the most frequently executed code paths?
For each: location (file:line), what it does, Big-O complexity, and any obvious optimisation opportunities.

## Scaling Cliffs
Where does this system break at 10x current load?
What is the first thing that will fail and why?
Be specific — name the bottleneck with file:line.

## Memory Patterns
How does this system allocate and release memory?
Are there any leak risks? (long-lived collections, event listeners, caches without eviction)

## Caching Strategy
What is cached? Where? What is the eviction policy?
Any risks of stale data or cache stampedes?

## I/O Patterns
Database queries — any N+1 patterns, missing indexes, large scans?
Network calls — connection pooling, retry logic, timeout handling?
File I/O — any blocking reads/writes on the hot path?

## What's Good
Explicit callouts of performance decisions that are well-done.
(Newcomers need to trust the codebase, not just fear it.)

---

Codebase:
{code}

Fingerprint: {fingerprint}"""

    content = call_claude(prompt, max_tokens=4096)
    out_file = out_dir / "performance.md"
    out_file.write_text(content, encoding="utf-8")
    return out_file
