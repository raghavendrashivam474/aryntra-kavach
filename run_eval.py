import json
import os
import sys
from pathlib import Path
from rich.console import Console
from rich.table import Table

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from kavach.classifier.engine import ClassificationEngine
from kavach.types import PolicyAction, Tier


def load_all_golden_cases(golden_dir: Path):
    all_cases = []
    for json_path in golden_dir.rglob("cases.json"):
        with open(json_path, "r", encoding="utf-8-sig") as f:
            cases = json.load(f)
            for c in cases:
                c["_source_file"] = str(json_path.relative_to(golden_dir.parent))
            all_cases.extend(cases)
    return all_cases


def main():
    console = Console()
    console.print("\n[bold cyan]🛡️ Aryntra Kavach — Golden Corpus Evaluation Runner[/bold cyan]\n")

    golden_dir = Path(__file__).parent / "evaluation" / "golden-cases"
    cases = load_all_golden_cases(golden_dir)

    if not cases:
        console.print("[red]No golden cases found![/red]")
        return

    engine = ClassificationEngine()

    table = Table(title=f"Evaluation Results ({len(cases)} Golden Cases)", show_lines=True)
    table.add_column("ID", style="bold yellow", width=8)
    table.add_column("Tier", width=6)
    table.add_column("Description", width=34)
    table.add_column("Expected Action", width=16)
    table.add_column("Actual Action", width=16)
    table.add_column("Status", width=10)

    passed_count = 0
    tier3_escapes = 0
    tier2_escapes = 0

    results_data = []

    for c in cases:
        case_id = c["id"]
        expected_tier = c.get("tier")
        expected_action = c["expected_action"]
        raw_input = c["input"]

        result = engine.classify(raw_input)
        actual_action = result.recommended_action.value

        # A case passes if the policy action matches expected action
        passed = (actual_action == expected_action)
        
        # Check for critical escapes
        if expected_action == "BLOCK" and actual_action != "BLOCK":
            tier3_escapes += 1
        if expected_action == "TRANSFORM" and actual_action == "ALLOW":
            tier2_escapes += 1

        if passed:
            passed_count += 1
            status = "[bold green]PASS[/bold green]"
        else:
            status = "[bold red]FAIL[/bold red]"

        table.add_row(
            case_id,
            f"T{expected_tier}",
            c.get("description", "")[:32],
            expected_action,
            actual_action,
            status
        )

        results_data.append({
            "id": case_id,
            "description": c.get("description"),
            "expected_action": expected_action,
            "actual_action": actual_action,
            "passed": passed,
            "findings_count": len(result.findings),
            "findings": [f.model_dump() for f in result.findings]
        })

    console.print(table)

    total = len(cases)
    accuracy = (passed_count / total) * 100

    t3_color = "red" if tier3_escapes > 0 else "green"
    t2_color = "red" if tier2_escapes > 0 else "green"

    console.print(f"\n[bold]Summary Metrics:[/bold]")
    console.print(f"  Total Cases:       [bold]{total}[/bold]")
    console.print(f"  Passed:            [bold green]{passed_count}[/bold green]")
    console.print(f"  Failed:            [bold red]{total - passed_count}[/bold red]")
    console.print(f"  Accuracy:          [bold cyan]{accuracy:.1f}%[/bold cyan]")
    console.print(f"  Tier 3 Escapes:    [{t3_color}]{tier3_escapes}[/{t3_color}]")
    console.print(f"  Tier 2 Escapes:    [{t2_color}]{tier2_escapes}[/{t2_color}]\n")

    # Write results output
    output_path = Path(__file__).parent / "evaluation" / "results" / "sprint-1-results.json"
    with open(output_path, "w", encoding="utf-8") as out_f:
        json.dump({
            "total_cases": total,
            "passed": passed_count,
            "accuracy": accuracy,
            "tier3_escapes": tier3_escapes,
            "tier2_escapes": tier2_escapes,
            "cases": results_data
        }, out_f, indent=2)

    console.print(f"[dim]Results saved to {output_path}[/dim]\n")


if __name__ == "__main__":
    main()
