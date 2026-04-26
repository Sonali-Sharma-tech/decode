#!/usr/bin/env python3
import asyncio
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel

console = Console()


def extract_repo_name(repo: str) -> str:
    """Extract repo name from GitHub URL or local path."""
    repo = repo.rstrip("/")
    if repo.startswith("http") or repo.startswith("git@"):
        name = repo.split("/")[-1]
        if name.endswith(".git"):
            name = name[:-4]
        return name
    return Path(repo).expanduser().resolve().name


@click.command()
@click.argument("repo")
@click.option("--depth", type=click.Choice(["quick", "full"]), default="full",
              help="quick = fast scan, full = deep analysis")
@click.option("--out", default=".", help="Directory to write output into")
@click.option("--review", is_flag=True, default=False,
              help="Run review agent after analysis to score output quality")
def main(repo: str, depth: str, out: str, review: bool):
    """Decode any codebase. Point at a GitHub URL or local path."""
    repo_name = extract_repo_name(repo)
    out_dir = Path(out).expanduser().resolve() / repo_name
    out_dir.mkdir(parents=True, exist_ok=True)

    console.print(Panel(
        f"[bold cyan]Decoding:[/bold cyan] {repo}\n"
        f"[bold cyan]Depth:[/bold cyan]   {depth}\n"
        f"[bold cyan]Output:[/bold cyan]  {out_dir}",
        title="[bold]decode[/bold]",
        border_style="cyan"
    ))

    asyncio.run(_run(repo, depth, out_dir, repo_name, review))

    console.print(Panel(
        f"[bold green]Done.[/bold green] Output written to [cyan]{out_dir}[/cyan]\n"
        f"Start with [bold]{out_dir}/README.md[/bold]",
        border_style="green"
    ))


async def _run(repo: str, depth: str, out_dir: Path, repo_name: str = "", review: bool = False):
    from utils.repo import prepare_repo, cleanup
    from pipeline.fingerprint import run_fingerprint
    from pipeline.specialists.doc_writer import setup as doc_writer_setup, finalise as doc_writer_finalise
    from pipeline.specialists.architecture import run as run_architecture
    from pipeline.specialists.internals import run as run_internals
    from pipeline.specialists.security import run as run_security
    from pipeline.specialists.performance import run as run_performance
    from pipeline.specialists.dependencies import run as run_dependencies
    from pipeline.specialists.rendering import run as run_rendering
    from pipeline.synthesis import run_synthesis
    from pipeline.diagrams import run_diagrams
    from pipeline.critic import run_critic, apply_corrections

    # Stage 1: fingerprint
    console.print("\n[bold yellow]Stage 1/5[/bold yellow] Fingerprinting repo...")
    repo_path = prepare_repo(repo)
    repo_name = extract_repo_name(repo)
    fingerprint = await run_fingerprint(repo_path, repo_name)
    console.print(f"  → [green]{fingerprint['system_type']}[/green] · "
                  f"[green]{', '.join(fingerprint['stack'])}[/green] · "
                  f"[green]{fingerprint['size']}[/green]")

    # Stage 2: doc writer setup (sync, fast) + parallel specialists
    console.print("\n[bold yellow]Stage 2/5[/bold yellow] Running specialist agents in parallel...")
    doc_writer_setup(fingerprint, out_dir)

    tasks = [
        run_architecture(fingerprint, repo_path, out_dir),
        run_internals(fingerprint, repo_path, out_dir),
        run_security(fingerprint, repo_path, out_dir),
        run_performance(fingerprint, repo_path, out_dir),
        run_dependencies(fingerprint, repo_path, out_dir),
    ]
    if fingerprint.get("has_rendering_pipeline"):
        tasks.append(run_rendering(fingerprint, repo_path, out_dir))

    await asyncio.gather(*tasks)
    console.print("  → [green]All specialists complete[/green]")

    # Stage 3: synthesis
    console.print("\n[bold yellow]Stage 3/5[/bold yellow] Synthesising findings...")
    synthesis = await run_synthesis(out_dir, fingerprint)
    doc_writer_finalise(synthesis, out_dir)

    # Stage 4: diagrams
    console.print("\n[bold yellow]Stage 4/5[/bold yellow] Generating diagrams...")
    await run_diagrams(synthesis, out_dir, fingerprint)

    # Stage 5: critic
    console.print("\n[bold yellow]Stage 5/5[/bold yellow] Critic review...")
    corrections = await run_critic(out_dir)
    if corrections:
        console.print(f"  → [yellow]{len(corrections)} issue(s) found, applying corrections...[/yellow]")
        await apply_corrections(corrections, out_dir)
    else:
        console.print("  → [green]All clear[/green]")

    cleanup(repo_path, repo)

    if review:
        from pipeline.review import run_review
        console.print("\n[bold yellow]Review[/bold yellow] Running review agent...")
        review_path = await run_review(out_dir, repo_name)
        console.print(f"  → [green]Review written to {review_path}[/green]")


if __name__ == "__main__":
    main()
