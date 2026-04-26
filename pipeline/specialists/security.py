from pathlib import Path
from .base import call_claude, read_key_files, OUTPUT_RULES


async def run(fingerprint: dict, repo_path: Path, out_dir: Path) -> Path:
    code = read_key_files(repo_path, fingerprint)

    prompt = f"""You are a security specialist. Analyse this {', '.join(fingerprint['stack'])} codebase.

{OUTPUT_RULES}

Produce security.md with these sections:

## Trust Boundaries
Where does untrusted input enter the system?
Draw a Mermaid diagram showing trust zones and the boundaries between them.
Mark every point where data crosses from untrusted to trusted.

## Authentication & Authorisation
How does the system verify identity? How does it control access?
Trace the auth flow end-to-end with file:line references.

## Secrets & Configuration
How are secrets (API keys, passwords, tokens) stored and accessed?
Any exposure risks? (env vars, config files, logs, error messages)

## Security Findings
Table: | Severity | Finding | Location (file:line) | Plain-English Explanation |
Severity levels: CRITICAL / HIGH / MEDIUM / LOW / INFO
Be specific — vague findings are useless. If nothing found, say so.

## Dependency Vulnerabilities
Any known-vulnerable dependencies based on versions in manifest files?
Flag outdated or abandoned packages.

## OWASP Top 10 Applicability
Which OWASP risks apply to this system type?
For each applicable risk: is it present, mitigated, or not applicable?

---

Codebase:
{code}

Fingerprint: {fingerprint}"""

    content = call_claude(prompt, max_tokens=4096)
    out_file = out_dir / "security.md"
    out_file.write_text(content, encoding="utf-8")
    return out_file
