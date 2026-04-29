# decode — Phase 1 Implementation Plan

**Scope:** CLI tool. `decode <url>` → local folder with full analysis.

---

## Project Structure

```
decode/
├── cli.py                          ← Click entry point
├── pyproject.toml                  ← pip install decode-cli
├── utils/
│   └── repo.py                     ← clone / collect_files / cleanup
└── pipeline/
    ├── fingerprint.py              ← Stage 1
    ├── synthesis.py                ← Stage 3
    ├── diagrams.py                 ← Stage 4
    ├── critic.py                   ← Stage 5
    ├── review.py                   ← Optional review agent
    └── specialists/
        ├── base.py                 ← call_claude(), read_key_files(), OUTPUT_RULES
        ├── architecture.py
        ├── internals.py
        ├── security.py
        ├── performance.py
        ├── dependencies.py
        ├── rendering.py
        └── doc_writer.py
```

---

## Stage Details

### Stage 1: Fingerprint (`pipeline/fingerprint.py`)
Returns JSON:
```json
{
  "name": "pixijs",
  "stack": ["TypeScript", "WebGL"],
  "system_type": "game engine / rendering library",
  "entry_points": ["src/index.ts"],
  "has_rendering_pipeline": true,
  "size": "large",
  "modules": ["core", "scene", "renderer"],
  "frameworks": ["Pixi.js"]
}
```

### Stage 2: Parallel Specialists

Each specialist:
1. Receives `fingerprint` + `repo_path`
2. Calls `read_key_files()` to select relevant files (uses fingerprint to focus)
3. Calls `call_claude()` with specialist prompt + files
4. Writes its output file to `out_dir`

**doc_writer** is special: `setup()` runs synchronously before `asyncio.gather()` to create folder + skeleton files. `finalise()` runs after synthesis to fill README + index.

### Stage 3: Synthesis (`pipeline/synthesis.py`)
Reads all specialist output files, returns:
```json
{
  "name": "...",
  "description": "...",
  "narrative": "...",
  "what_is_interesting": [],
  "cross_cutting_concerns": [],
  "section_summaries": {}
}
```

### Stage 4: Diagrams (`pipeline/diagrams.py`)
Generates Mermaid `.mmd` files using synthesis output:
- `architecture.mmd`
- `data-flow.mmd`
- `security-boundaries.mmd`
- `rendering-pipeline.mmd` (only if `has_rendering_pipeline`)
- `dependency-graph.mmd`

### Stage 5: Critic (`pipeline/critic.py`)
Reads all output files, returns list of corrections:
```json
[
  {"file": "architecture.md", "issue": "jargon", "detail": "...", "fix": "..."}
]
```
`apply_corrections()` patches each file. One pass only.

### Optional: Review (`pipeline/review.py`)
Triggered by `--review` flag. Knows decode's full product context. Scores each output file 1–10, flags issues, suggests agent prompt improvements. Writes `REVIEW.md`.

---

## Key Implementation Decisions

**Why Python?** Anthropic SDK is first-class Python. asyncio maps cleanly to parallel specialists. GitPython handles cloning.

**Why `asyncio.gather()` for specialists?** Each specialist is an independent LLM call (~30-60s). Sequential would take 5-7 minutes. Parallel takes as long as the slowest specialist (~60s).

**Why `depth=1` git clone?** We only need current state, not history. Saves 90%+ of clone time for large repos.

**Anthropic client config:**
```python
client = anthropic.Anthropic(
    api_key=_api_key,
    base_url=_base_url,  # for Databricks/enterprise endpoints
    default_headers={"Authorization": f"Bearer {_api_key}"},
)
```
The `default_headers` override is needed for Databricks AI gateway which uses Bearer auth instead of x-api-key.

---

## CLI Usage

```bash
# Full analysis (default)
decode https://github.com/org/repo

# Quick scan
decode https://github.com/org/repo --depth quick

# Local repo
decode ./path/to/local/repo

# Custom output directory
decode https://github.com/org/repo --out ~/analyses

# Full analysis + review agent
decode https://github.com/org/repo --review
```

---

## Known Issues / Next Fixes

1. **Truncated output** — 5/7 files truncate mid-sentence in large repos. Need post-generation validator: check code blocks are closed, file ends with newline.
2. **Jargon check** — critic catches some but not all. Needs stricter first-use enforcement.
3. **Version info** — dependencies.md shows "unpinned" when package.json not in top-500 files. Need to specifically prioritize manifest files.
