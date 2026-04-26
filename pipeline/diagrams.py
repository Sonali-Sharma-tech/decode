from pathlib import Path
from pipeline.specialists.base import call_claude


DIAGRAM_SPECS = {
    "architecture.mmd": {
        "description": "System component overview — major components and how they connect",
        "source_files": ["architecture.md"],
    },
    "data-flow.mmd": {
        "description": "How data moves through the system from input to output",
        "source_files": ["architecture.md", "internals.md"],
    },
    "security-boundaries.mmd": {
        "description": "Trust zones and entry points — where untrusted input enters and how it's handled",
        "source_files": ["security.md"],
    },
    "rendering-pipeline.mmd": {
        "description": "The dominant pipeline — rendering, compilation, or request processing stages",
        "source_files": ["rendering.md", "internals.md"],
        "requires_rendering": True,
    },
    "dependency-graph.mmd": {
        "description": "Key dependencies and their relationships",
        "source_files": ["dependencies.md"],
    },
}


async def run_diagrams(synthesis: dict, out_dir: Path, fingerprint: dict) -> None:
    diagrams_dir = out_dir / "diagrams"
    diagrams_dir.mkdir(exist_ok=True)

    has_rendering = fingerprint.get("has_rendering_pipeline", False)

    for filename, spec in DIAGRAM_SPECS.items():
        if spec.get("requires_rendering") and not has_rendering:
            continue

        source_content = ""
        for src in spec["source_files"]:
            fpath = out_dir / src
            if fpath.exists():
                source_content += f"\n=== {src} ===\n{fpath.read_text(encoding='utf-8')[:8000]}"

        if not source_content.strip():
            continue

        prompt = f"""Generate a Mermaid diagram for: {spec['description']}

Rules:
- Output ONLY valid Mermaid syntax — no explanation, no markdown fences
- Use graph TD (top-down) for component/architecture diagrams
- Use sequenceDiagram for flows with interactions
- Use stateDiagram-v2 for state machines
- Keep it readable — max 15-20 nodes
- Label edges meaningfully
- Group related nodes with subgraphs where helpful

Source material:
{source_content}"""

        mermaid = call_claude(prompt, max_tokens=1024)

        # Strip any accidental markdown fences
        mermaid = mermaid.strip()
        if mermaid.startswith("```"):
            lines = mermaid.split("\n")
            mermaid = "\n".join(lines[1:-1]) if lines[-1] == "```" else "\n".join(lines[1:])

        (diagrams_dir / filename).write_text(mermaid.strip(), encoding="utf-8")
