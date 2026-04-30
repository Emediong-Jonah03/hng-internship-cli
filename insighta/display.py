from rich.table import Table
from rich.console import Console

console = Console()

def print_profiles(data: list):
    table = Table(show_header=True, header_style="bold cyan")
    table.add_column("ID", style="dim")
    table.add_column("Name")
    table.add_column("Gender")
    table.add_column("Age")
    table.add_column("Age Group")
    table.add_column("Country")
    table.add_column("Created At")

    for p in data:
        table.add_row(
            str(p.get("id", "")),
            str(p.get("name", "")),
            str(p.get("gender", "")),
            str(p.get("age", "")),
            str(p.get("age_group", "")),
            str(p.get("country_id", "")),
            str(p.get("created_at", "")),
        )
    console.print(table)

def print_profile(p: dict):
    for key, value in p.items():
        console.print(f"[bold]{key}:[/bold] {value}")