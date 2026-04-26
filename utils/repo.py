import os
import shutil
import tempfile
from pathlib import Path

import git


def prepare_repo(source: str) -> Path:
    """Accept a GitHub URL or local path. Return a local directory ready to analyse."""
    if source.startswith("http://") or source.startswith("https://") or source.startswith("git@"):
        return _clone(source)
    path = Path(source).expanduser().resolve()
    if not path.exists():
        raise ValueError(f"Path does not exist: {path}")
    return path


def _clone(url: str) -> Path:
    dest = Path(tempfile.mkdtemp(prefix="decode-"))
    git.Repo.clone_from(url, dest, depth=1)
    return dest


def cleanup(path: Path, original_source: str) -> None:
    """Remove temp dir only if we cloned it (not a local path the user owns)."""
    if original_source.startswith("http") or original_source.startswith("git@"):
        shutil.rmtree(path, ignore_errors=True)


def collect_files(repo_path: Path, max_files: int = 500) -> list[dict]:
    """Walk repo and return a list of {path, content} dicts for text files.

    Priority order (most important first):
    1. Source files in src/, lib/, core/, packages/ (the actual code)
    2. Root-level config files (package.json, Cargo.toml, go.mod, etc.)
    3. Everything else — tests, docs, examples, playground
    """
    skip_dirs = {".git", "node_modules", "__pycache__", ".venv", "venv",
                 "dist", "build", "target", ".next", ".nuxt", "coverage"}
    skip_exts = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".woff", ".woff2",
                 ".ttf", ".eot", ".mp4", ".mp3", ".pdf", ".zip", ".tar", ".gz",
                 ".lock", ".snap"}
    low_priority_dirs = {"test", "tests", "__tests__", "spec", "specs",
                         "playground", "examples", "example", "demo", "demos",
                         "docs", "doc", "fixtures", "mocks", "stubs", "e2e"}
    high_priority_dirs = {"src", "lib", "core", "packages", "internal",
                          "app", "server", "client", "api", "cmd"}

    all_files = []
    for root, dirs, filenames in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        for name in filenames:
            fp = Path(root) / name
            if fp.suffix.lower() in skip_exts:
                continue
            try:
                content = fp.read_text(encoding="utf-8", errors="ignore")
                rel = str(fp.relative_to(repo_path))
                parts = set(Path(rel).parts)

                # Score: lower = higher priority
                if parts & high_priority_dirs:
                    score = 0
                elif fp.parent == repo_path:
                    score = 1  # root-level files (manifests, entry points)
                elif parts & low_priority_dirs:
                    score = 3  # tests, examples, playground last
                else:
                    score = 2

                all_files.append({"path": rel, "content": content, "_score": score})
            except (OSError, PermissionError):
                continue

    all_files.sort(key=lambda f: (f["_score"], f["path"]))
    for f in all_files:
        del f["_score"]

    return all_files[:max_files]
