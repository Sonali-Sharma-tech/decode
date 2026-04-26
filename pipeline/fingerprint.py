import json
import os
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

MANIFEST_FILES = {
    "Cargo.toml": "rust",
    "go.mod": "go",
    "package.json": "javascript",
    "pyproject.toml": "python",
    "requirements.txt": "python",
    "pom.xml": "java",
    "build.gradle": "java",
    "*.gemspec": "ruby",
    "Gemfile": "ruby",
    "mix.exs": "elixir",
    "pubspec.yaml": "dart",
    "Package.swift": "swift",
    "CMakeLists.txt": "cpp",
}

RENDERING_INDICATORS = {
    "react", "vue", "angular", "svelte", "next", "nuxt",
    "unity", "unreal", "godot", "pygame",
    "llvm", "cranelift", "compiler",
}


async def run_fingerprint(repo_path: Path, repo_name: str = "") -> dict:
    structure = _get_structure(repo_path)
    manifest_content = _read_manifests(repo_path)

    prompt = f"""Analyse this repository structure and manifest files. Return ONLY valid JSON — no explanation, no markdown.

Directory structure:
{structure}

Manifest file contents:
{manifest_content}

The repository name is: {repo_name or repo_path.name}

Return this exact JSON shape:
{{
  "name": "{repo_name or repo_path.name}",
  "description": "<one sentence: what this system does>",
  "stack": ["<primary language>", "<framework if any>"],
  "system_type": "<one of: web_app | cli_tool | library | compiler | microservice | game | mobile_app | other>",
  "entry_points": ["<relative path to main entry file>"],
  "has_rendering_pipeline": <true if React/Vue/game engine/compiler — false otherwise>,
  "size": "<small if <5K LOC | medium if 5-50K LOC | large if >50K LOC>",
  "modules": ["<list of top-level module/package names>"],
  "frameworks": ["<list of key frameworks/libraries>"]
}}"""

    message = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = message.content[0].text.strip()
    # Strip markdown code fences if model wraps output
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())


def _get_structure(repo_path: Path, max_depth: int = 3) -> str:
    lines = []
    skip = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", "target"}

    def walk(path: Path, depth: int, prefix: str = ""):
        if depth > max_depth:
            return
        try:
            entries = sorted(path.iterdir(), key=lambda e: (e.is_file(), e.name))
        except PermissionError:
            return
        for entry in entries:
            if entry.name in skip:
                continue
            lines.append(f"{prefix}{'└── ' if entry == entries[-1] else '├── '}{entry.name}")
            if entry.is_dir():
                walk(entry, depth + 1, prefix + ("    " if entry == entries[-1] else "│   "))

    lines.append(repo_path.name + "/")
    walk(repo_path, 1)
    return "\n".join(lines[:200])


def _read_manifests(repo_path: Path) -> str:
    results = []
    for filename in MANIFEST_FILES:
        candidate = repo_path / filename
        if candidate.exists():
            try:
                content = candidate.read_text(encoding="utf-8", errors="ignore")
                results.append(f"=== {filename} ===\n{content[:2000]}")
            except OSError:
                pass
    return "\n\n".join(results) if results else "No manifest files found."
