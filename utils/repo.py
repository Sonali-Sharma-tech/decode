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
    """Walk repo and return a list of {path, content} dicts for text files."""
    skip_dirs = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", "target"}
    skip_exts = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".woff", ".woff2",
                 ".ttf", ".eot", ".mp4", ".mp3", ".pdf", ".zip", ".tar", ".gz"}

    files = []
    for root, dirs, filenames in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        for name in filenames:
            if len(files) >= max_files:
                break
            fp = Path(root) / name
            if fp.suffix.lower() in skip_exts:
                continue
            try:
                content = fp.read_text(encoding="utf-8", errors="ignore")
                rel = str(fp.relative_to(repo_path))
                files.append({"path": rel, "content": content})
            except (OSError, PermissionError):
                continue
    return files
