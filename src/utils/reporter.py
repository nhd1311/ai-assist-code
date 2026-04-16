"""
Hiển thị kết quả review ra terminal với màu sắc (rich).
"""
from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.rule import Rule

console = Console(stderr=True)


def print_banner(project_name: str, changed_files: list[str]) -> None:
    console.print()
    console.print(Rule("[bold cyan]AI Code Review Gate — Powered by CrewAI + Claude[/bold cyan]", style="cyan"))
    console.print(f"  [cyan]Project:[/cyan] {project_name}")
    console.print(f"  [cyan]Files changed:[/cyan] {len(changed_files)}")
    for f in changed_files[:10]:
        console.print(f"    [dim]•[/dim] {f}")
    if len(changed_files) > 10:
        console.print(f"    [dim]... and {len(changed_files) - 10} more[/dim]")
    console.print()
    console.print("  [cyan]Squads:[/cyan]")
    console.print("    [dim]1.[/dim] Brain      — Requirement Specialist")
    console.print("    [dim]2.[/dim] Technical  — Code Review + Security + Performance")
    console.print("    [dim]3.[/dim] Experience — Functional/UAT + Compatibility/UI")
    console.print("    [dim]4.[/dim] Gatekeeper — QA Reviewer")
    console.print("    [dim]5.[/dim] Decision   — Orchestrator")
    console.print()
    console.print("  [yellow]Running 7 AI agents... (60-120s)[/yellow]")
    console.print()


def print_agent_start(agent_name: str) -> None:
    console.print(f"  [dim]→ Running:[/dim] {agent_name}")


def print_report(report: str, passed: bool) -> None:
    console.print()
    console.print(Rule("[bold]Review Report[/bold]", style="white"))
    console.print()

    for line in report.splitlines():
        console.print(_style_line(line))

    console.print()

    if passed:
        console.print(Panel(
            Text("✓  PUSH ALLOWED  ✓", justify="center", style="bold green"),
            style="green", padding=(1, 4),
        ))
    else:
        console.print(Panel(
            Text("✗  PUSH BLOCKED  ✗\n\nFix the issues above, then push again.",
                 justify="center", style="bold red"),
            style="red", padding=(1, 4),
        ))
    console.print()


def print_error(message: str) -> None:
    console.print(f"[bold red][ERROR][/bold red] {message}")


def _style_line(line: str) -> Text:
    t = Text(line)
    upper = line.upper().strip()

    if "CRITICAL" in upper:
        t.stylize("bold red")
    elif upper.startswith("DECISION:") and "FAIL" in upper:
        t.stylize("bold red")
    elif upper.startswith("DECISION:") and "PASS" in upper:
        t.stylize("bold green")
    elif "FAIL" in upper and ("│" in line or line.strip().startswith("-")):
        t.stylize("red")
    elif "PASS" in upper and ("│" in line or line.strip().startswith("-")):
        t.stylize("green")
    elif upper.startswith("==="):
        t.stylize("bold yellow")
    elif "HIGH" in upper and ("ISSUE" in upper or upper.startswith("-")):
        t.stylize("yellow")
    elif "OVERALL" in upper:
        t.stylize("bold white")
    elif "QA_APPROVED" in upper:
        t.stylize("bold green")
    elif "QA_REJECTED" in upper:
        t.stylize("bold red")
    elif "OVERTURNED" in upper:
        t.stylize("bold red")
    elif "CONFIRMED" in upper and ("│" in line):
        t.stylize("green")

    return t
