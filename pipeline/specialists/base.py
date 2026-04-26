from pathlib import Path
import os
import anthropic

_api_key = os.environ.get("ANTHROPIC_API_KEY", "")
_base_url = os.environ.get("ANTHROPIC_BASE_URL")
MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5")

client = anthropic.Anthropic(
    api_key=_api_key,
    base_url=_base_url,
    default_headers={"Authorization": f"Bearer {_api_key}"},
)


def call_claude(prompt: str, max_tokens: int = 4096) -> str:
    message = client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text.strip()


def read_key_files(repo_path: Path, fingerprint: dict, max_chars: int = 60000) -> str:
    """Read the most relevant files for analysis based on fingerprint entry points + top-level modules."""
    from utils.repo import collect_files
    files = collect_files(repo_path)

    # Prioritise entry points and module roots
    priority = set(fingerprint.get("entry_points", []))
    modules = fingerprint.get("modules", [])

    def score(f):
        if f["path"] in priority:
            return 0
        if any(m in f["path"] for m in modules):
            return 1
        return 2

    files.sort(key=score)

    result = []
    total = 0
    for f in files:
        chunk = f"=== {f['path']} ===\n{f['content']}\n"
        if total + len(chunk) > max_chars:
            break
        result.append(chunk)
        total += len(chunk)

    return "\n".join(result)


OUTPUT_RULES = """
OUTPUT RULES (non-negotiable):
- Every technical term explained on first use in parentheses
- Analogies BEFORE technical details
- Short sentences — max 20 words where possible
- Every specific claim must include a file:line reference
- Diagrams use Mermaid syntax (```mermaid blocks)
- WHY alongside every WHAT — never state a decision without explaining why it was made
- No section longer than needed — depth where it matters, brief where it doesn't
"""
