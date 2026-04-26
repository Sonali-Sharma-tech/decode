from pathlib import Path
from .base import call_claude, read_key_files, OUTPUT_RULES


async def run(fingerprint: dict, repo_path: Path, out_dir: Path) -> Path:
    code = read_key_files(repo_path, fingerprint)

    prompt = f"""You are an internals specialist. Analyse this {', '.join(fingerprint['stack'])} codebase.

{OUTPUT_RULES}

Produce internals.md with these sections:

## How It Works — The Main Loop
Identify the single most important user action (e.g. "run a command", "make a request", "render a frame").
Trace it COMPLETELY: trigger → every layer it passes through → final output.
Name specific files and line numbers at each step.
Tell it as a story: "When you do X, here's exactly what happens..."
Include a Mermaid sequence diagram of this trace.

## Execution Traces
Repeat the above for 2-4 more critical paths. Each gets:
- A one-sentence description of what's being traced
- Step-by-step walkthrough with file:line references
- A short Mermaid sequence diagram

## Pipeline / State Machine
How does this system manage state?
What is the lifecycle of the core object (request, job, session, frame)?
Mermaid state diagram if there's a meaningful state machine.

## Concurrency Model
Is there parallelism? Async? Threads? Actors?
How does it avoid race conditions?
What are the failure modes if concurrency goes wrong?

---

Codebase:
{code}

Fingerprint: {fingerprint}"""

    content = call_claude(prompt, max_tokens=4096)
    out_file = out_dir / "internals.md"
    out_file.write_text(content, encoding="utf-8")
    return out_file
