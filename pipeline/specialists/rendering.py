from pathlib import Path
from .base import call_claude, read_key_files, OUTPUT_RULES


async def run(fingerprint: dict, repo_path: Path, out_dir: Path) -> Path:
    code = read_key_files(repo_path, fingerprint)
    stack = ', '.join(fingerprint['stack'])

    prompt = f"""You are a rendering/pipeline specialist. Analyse this {stack} codebase.

{OUTPUT_RULES}

This system has a dominant pipeline. Identify what kind it is and document it:
- React/Vue/Angular → rendering pipeline (component tree, reconciliation, updates)
- Compiler/transpiler → compilation passes (parse → AST → transform → emit)
- Game engine → frame loop (input → update → render → present)
- Request/response server → request pipeline (receive → middleware → handler → response)
- Data pipeline → processing stages (ingest → transform → output)

Produce rendering.md with these sections:

## The Pipeline
One sentence: what kind of pipeline is this and what does it do?
Mermaid flowchart of the complete pipeline stages.

## Stage-by-Stage Breakdown
For each stage:
- What happens here (plain English + analogy)
- Entry point (file:line)
- Input → Output data transformation
- Where things can go wrong

## Performance Characteristics
What makes this pipeline fast or slow?
Where is the most expensive stage?
Any batching, lazy evaluation, or caching strategies?

## Extension Points
Where can developers hook into this pipeline?
How are plugins/middleware/transforms registered?

---

Codebase:
{code}

Fingerprint: {fingerprint}"""

    content = call_claude(prompt, max_tokens=3000)
    out_file = out_dir / "rendering.md"
    out_file.write_text(content, encoding="utf-8")
    return out_file
