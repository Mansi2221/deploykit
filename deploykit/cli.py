"""Click CLI entrypoint for deploykit."""

import sys
from pathlib import Path

import click
from rich.console import Console

from deploykit import __version__
from deploykit.models import Severity
from deploykit.report import render_html, render_json, render_terminal
from deploykit.scanner import scan


@click.group()
@click.version_option(version=__version__, prog_name="deploykit")
def main() -> None:
    """deploykit - Production readiness scanner for AI applications."""


@main.command()
@click.argument("path", type=click.Path(exists=True, file_okay=False, resolve_path=True))
@click.option(
    "--format", "-f",
    "output_format",
    type=click.Choice(["terminal", "json", "html", "sarif"]),
    default="terminal",
    help="Output format for the report.",
)
@click.option(
    "--output", "-o",
    "output_file",
    type=click.Path(),
    default=None,
    help="Write report to file (required for HTML, optional for JSON).",
)
@click.option(
    "--fail-under",
    type=float,
    default=None,
    help="Exit with code 1 if score is below this threshold.",
)
@click.option(
    "--min-severity",
    type=click.Choice(["pass", "warn", "fail"]),
    default=None,
    help="Only show checks at or above this severity level.",
)
@click.option(
    "--baseline",
    type=click.Path(exists=True),
    default=None,
    help="Compare against a saved baseline JSON and show regressions.",
)
@click.option(
    "--save-baseline",
    type=click.Path(),
    default=None,
    help="Save current scan as a baseline JSON for future comparisons.",
)
def scan_cmd(path: str, output_format: str, output_file: str | None, fail_under: float | None, min_severity: str | None, baseline: str | None, save_baseline: str | None) -> None:
    """Scan a project directory for production readiness."""
    console = Console(stderr=True)

    try:
        report = scan(path)
    except (FileNotFoundError, NotADirectoryError) as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)

    if min_severity:
        severity_rank = {"pass": 0, "warn": 1, "fail": 2}
        min_rank = severity_rank[min_severity]
        filtered = [c for c in report.checks if severity_rank[c.severity.value] >= min_rank]
        report = report.model_copy(update={"checks": filtered})

    if output_format == "terminal":
        render_terminal(report, Console())
    elif output_format == "json":
        output = render_json(report)
        if output_file:
            Path(output_file).write_text(output)
            console.print(f"[green]Report written to {output_file}[/green]")
        else:
            click.echo(output)
    elif output_format == "html":
        output = render_html(report)
        if output_file:
            Path(output_file).write_text(output)
            console.print(f"[green]HTML report written to {output_file}[/green]")
        else:
            default_name = "deploykit-report.html"
            Path(default_name).write_text(output)
            console.print(f"[green]HTML report written to {default_name}[/green]")
    elif output_format == "sarif":
        output = report.to_sarif_json()
        if output_file:
            Path(output_file).write_text(output)
            console.print(f"[green]SARIF report written to {output_file}[/green]")
        else:
            click.echo(output)

    if save_baseline:
        Path(save_baseline).write_text(render_json(report))
        console.print(f"[green]Baseline saved to {save_baseline}[/green]")

    if baseline:
        import json
        baseline_data = json.loads(Path(baseline).read_text())
        from deploykit.models import Report as ReportModel
        baseline_report = ReportModel(**baseline_data)
        diff = report.diff(baseline_report)
        if diff["has_regressions"]:
            console.print(f"\n[red]⚠ {len(diff['regressions'])} regression(s) found vs baseline:[/red]")
            for reg in diff["regressions"]:
                console.print(f"  [red]↓[/red] {reg['check']}: {reg['was']} → {reg['now']}")
        if diff["improvements"]:
            console.print(f"\n[green]✓ {len(diff['improvements'])} improvement(s) vs baseline:[/green]")
            for imp in diff["improvements"]:
                console.print(f"  [green]↑[/green] {imp['check']}: {imp['was']} → {imp['now']}")
        console.print(f"\n  Score delta: {diff['score_delta']:+.1f}")

    if fail_under is not None and report.score < fail_under:
        console.print(f"[red]Score {report.score} is below threshold {fail_under}[/red]")
        sys.exit(1)
