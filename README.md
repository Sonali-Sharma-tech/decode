# decode

Point at any GitHub repo. Get a diagram-rich, plain-English report that teaches you how the system actually works — architecture, internals, security, rendering pipeline, design patterns, and **WHY** every decision was made.

```bash
decode https://github.com/pixijs/pixijs
# → pixijs/ folder with full analysis
```

## The problem it solves

Every engineer who clones an unfamiliar repo spends days building a mental model a senior teammate could transfer in 30 minutes. No existing tool compresses that. `decode` does.

## What you get

```
pixijs/
├── README.md          ← 30-sec summary: what this is + how to navigate
├── index.md           ← full TOC with one-line summaries
├── architecture.md    ← HLD, LLD, design patterns, data model
├── internals.md       ← execution traces, pipelines, state, concurrency
├── security.md        ← trust boundaries, OWASP findings, secrets
├── performance.md     ← hot paths, scaling cliffs, memory patterns
├── dependencies.md    ← libraries, risks, tight couplings
├── rendering.md       ← stack-adaptive (React render tree / compiler passes / game loop)
└── diagrams/
    ├── architecture.mmd
    ├── data-flow.mmd
    ├── security-boundaries.mmd
    ├── rendering-pipeline.mmd
    └── dependency-graph.mmd
```

Diagrams are [Mermaid](https://mermaid.js.org/) — render natively in GitHub and VS Code.

## How it works

A 5-stage agent pipeline runs on your repo:

```
1. Fingerprint   → detect stack, system type, entry points
2. Specialists   → 7 agents run in parallel (architecture, internals,
                   security, performance, dependencies, rendering, doc writer)
3. Synthesis     → finds the narrative thread + what's interesting
4. Diagrams      → generates all Mermaid diagrams
5. Critic        → checks jargon, accuracy, structure — applies corrections
```

## Install

```bash
pip install decode-cli
export ANTHROPIC_API_KEY=sk-...
decode https://github.com/org/repo
```

## Usage

```bash
# Full analysis (default)
decode https://github.com/org/repo

# Quick scan
decode https://github.com/org/repo --depth quick

# Local repo
decode ./path/to/local/repo

# Full analysis + review agent (scores output quality)
decode https://github.com/org/repo --review

# Custom output directory
decode https://github.com/org/repo --out ~/analyses
```

## What makes it different

| Capability | decode | Others |
|-----------|--------|--------|
| Explains WHY decisions were made | ✓ | ✗ |
| Diagram-first output | ✓ | ✗ |
| Stack-adaptive (rendering pipeline for React/game/compiler) | ✓ | ✗ |
| Works on any tech stack | ✓ | Partial |
| "What's interesting" — surfaces clever decisions | ✓ | ✗ |
| Plain English readable by SDE-1 to Staff | ✓ | ✗ |

## Requirements

- Python 3.11+
- Anthropic API key (`ANTHROPIC_API_KEY`)
- Git (for cloning remote repos)

## Status

Phase 1 — CLI tool. Active development.
Planned: API → Web app → GitHub App.
