# decode — Product Design

**Date:** 2026-04-11
**Status:** Phase 1 shipped (CLI). Phase 2 planned.

---

## The Problem

Every engineer who clones an unfamiliar repo spends days building a mental model a senior teammate could transfer in 30 minutes. No tool compresses that transfer. Static analysis tools give you call graphs. AI chat gives you Q&A. Neither gives you the *narrative* — architecture, internals, security, rendering pipeline, and **WHY every decision was made**.

[gitingest.com](https://gitingest.com) traction confirms the gap: engineers are manually dumping entire repos into Claude as a workaround. `decode` automates and structures that.

---

## What It Is

A CLI tool (and eventually API + web app + GitHub App) that accepts any GitHub URL or local path and produces a diagram-rich, narrative-driven report that teaches you how the system works.

**Target audience:** SDE-1 to Staff engineer. An SDE-1 who has never seen the repo should understand sections 1–5. Senior/Staff get depth in appendices.

---

## Output Structure

```
<repo-name>/
├── README.md           ← 30-sec summary + navigation guide
├── index.md            ← full TOC with one-line summaries
├── architecture.md     ← HLD, LLD, design patterns, data model
├── internals.md        ← execution traces at file:line, pipelines, concurrency
├── security.md         ← trust boundaries, OWASP findings with severity + location
├── performance.md      ← hot paths with Big-O, scaling cliffs, memory patterns
├── dependencies.md     ← each dep: what it does, why chosen, risk level
├── rendering.md        ← stack-adaptive (React render tree / compiler / game loop)
└── diagrams/
    ├── architecture.mmd
    ├── data-flow.mmd
    ├── security-boundaries.mmd
    ├── rendering-pipeline.mmd  ← only if has_rendering_pipeline
    └── dependency-graph.mmd
```

---

## Agent Pipeline

5-stage pipeline, runs on any repo:

```
Stage 1: Fingerprint   — detect stack, system type, entry points, has_rendering_pipeline
Stage 2: Specialists   — 7 agents run in parallel:
                          architecture, internals, security, performance,
                          dependencies, rendering (conditional), doc_writer
Stage 3: Synthesis     — finds narrative thread + what's interesting
Stage 4: Diagrams      — generates all Mermaid .mmd files
Stage 5: Critic        — checks jargon, accuracy, structure, applies corrections
Optional: Review       — scores output quality, suggests prompt improvements (--review flag)
```

### Why parallel specialists?

Each agent gets the same fingerprint + key files but focuses on one lens. Running sequentially would take 5x longer and let one agent's framing bleed into another's.

### Why a doc_writer agent?

The doc_writer sets up folder structure and skeleton files immediately (Stage 2), then fills README + index with synthesis output (Stage 3). This means the output directory exists and is navigable even as analysis runs.

---

## Quality Rules (Non-Negotiable)

1. Every technical term explained on first use — no unexplained jargon, ever
2. Analogies BEFORE technical details — always
3. Short sentences — max 20 words where possible
4. Every specific claim must cite `file:line`
5. WHY alongside every WHAT — never state a decision without explaining why
6. Diagrams for anything with 3+ moving parts
7. Diagrams-first — visuals are the backbone, text supports them

---

## Competitive Gap

| Capability | decode | Others |
|-----------|--------|--------|
| Explains WHY decisions were made | ✓ | ✗ |
| Diagram-first output | ✓ | ✗ |
| Stack-adaptive (rendering pipeline for React/game/compiler) | ✓ | ✗ |
| Works on any tech stack | ✓ | Partial |
| "What's interesting" — surfaces clever decisions | ✓ | ✗ |
| Readable by SDE-1 to Staff | ✓ | ✗ |

---

## Roadmap

| Phase | What | Status |
|-------|------|--------|
| 1 | CLI — `decode <url>` | ✓ Shipped |
| 2 | API — POST /decode, get back JSON + markdown | Planned |
| 3 | Web app — paste URL, get shareable link | Planned |
| 4 | GitHub App — auto-decode on repo push/PR | Planned |

---

## File Prioritization (Large Repos)

To fit large repos in context, files are scored before sending to specialists:

- Score 0: `src/`, `lib/`, `core/`, `packages/`, `internal/`, `app/`, `server/`, `client/`, `api/`, `cmd/`
- Score 1: root-level files (manifests, entry points)
- Score 2: everything else
- Score 3: `test/`, `playground/`, `examples/`, `demo/`, `docs/`

Top 500 files by score are used. This ensures specialists see source code first, not tests or playgrounds.
