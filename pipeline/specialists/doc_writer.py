from pathlib import Path


def setup(fingerprint: dict, out_dir: Path) -> None:
    """Create folder structure and skeleton files immediately — no LLM needed."""
    (out_dir / "diagrams").mkdir(parents=True, exist_ok=True)

    name = fingerprint.get("name", "unknown")
    stack = ", ".join(fingerprint.get("stack", []))
    system_type = fingerprint.get("system_type", "unknown")
    size = fingerprint.get("size", "unknown")

    readme = f"""# {name}

> *Analysis in progress...*

**Stack:** {stack}
**Type:** {system_type}
**Size:** {size}

## How to navigate this analysis

| If you have... | Read... |
|----------------|---------|
| 5 minutes | This file |
| 30 minutes | [architecture.md](architecture.md) + [internals.md](internals.md) |
| Deep study | Everything + [diagrams/](diagrams/) |

→ [Full index](index.md)
"""

    index = f"""# {name} — Analysis Index

> *Analysis in progress...*

## Sections

| File | What's inside |
|------|--------------|
| [architecture.md](architecture.md) | HLD, LLD, design patterns, data model |
| [internals.md](internals.md) | Execution traces, pipeline, state, concurrency |
| [security.md](security.md) | Trust boundaries, auth, OWASP findings |
| [performance.md](performance.md) | Hot paths, scaling cliffs, memory, caching |
| [dependencies.md](dependencies.md) | Libraries, risks, tight couplings |
| [rendering.md](rendering.md) | Pipeline / rendering / frame loop |
| [diagrams/](diagrams/) | All Mermaid diagrams |
"""

    (out_dir / "README.md").write_text(readme, encoding="utf-8")
    (out_dir / "index.md").write_text(index, encoding="utf-8")


def finalise(synthesis: dict, out_dir: Path) -> None:
    """Replace skeleton README and index with real content from synthesis."""
    name = synthesis.get("name", "unknown")
    description = synthesis.get("description", "")
    what_is_interesting = synthesis.get("what_is_interesting", [])
    narrative = synthesis.get("narrative", "")

    interesting_bullets = "\n".join(f"- {item}" for item in what_is_interesting)

    readme = f"""# {name}

{description}

## What makes this codebase interesting
{interesting_bullets}

## How to navigate this analysis

| If you have... | Read... |
|----------------|---------|
| 5 minutes | This file |
| 30 minutes | [architecture.md](architecture.md) + [internals.md](internals.md) |
| Deep study | Everything + [diagrams/](diagrams/) |

{narrative}

→ [Full index](index.md)
"""

    summary_sections = synthesis.get("section_summaries", {})

    index_rows = []
    files = [
        ("architecture.md", "HLD, LLD, design patterns, data model"),
        ("internals.md", "Execution traces, pipeline, state, concurrency"),
        ("security.md", "Trust boundaries, auth, OWASP findings"),
        ("performance.md", "Hot paths, scaling cliffs, memory, caching"),
        ("dependencies.md", "Libraries, risks, tight couplings"),
        ("rendering.md", "Pipeline / rendering / frame loop"),
    ]
    for fname, default_desc in files:
        desc = summary_sections.get(fname, default_desc)
        index_rows.append(f"| [{fname}]({fname}) | {desc} |")

    index = f"""# {name} — Analysis Index

{description}

## Sections

| File | What's inside |
|------|--------------|
{"".join(chr(10) + r for r in index_rows)}
| [diagrams/](diagrams/) | All Mermaid diagrams |

## What's interesting
{interesting_bullets}
"""

    (out_dir / "README.md").write_text(readme, encoding="utf-8")
    (out_dir / "index.md").write_text(index, encoding="utf-8")
