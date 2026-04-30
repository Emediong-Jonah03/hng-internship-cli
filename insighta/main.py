import click
import json
import os
import sys
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from insighta.auth import login, clear_credentials, load_credentials, refresh_if_needed, BACKEND_URL
from insighta.api import api_get, api_post
from insighta.display import print_profiles, print_profile

console = Console()

@click.group()
def cli():
    pass

# AUTH COMMANDS
@cli.command()
def login_cmd():
    login()

cli.add_command(login_cmd, name="login")

@cli.command()
def logout():
    import requests
    creds = load_credentials()
    if not creds:
        console.print("[red]Not logged in[/red]")
        return
    requests.post(f"{BACKEND_URL}/auth/logout", json={"refresh_token": creds.get("refresh_token")})
    clear_credentials()
    console.print("[green]Logged out successfully[/green]")

@cli.command()
def whoami():
    creds = load_credentials()
    if not creds:
        console.print("[red]Not logged in[/red]")
        return
    console.print(f"Logged in as [bold]@{creds.get('username')}[/bold] | Role: {creds.get('role')}")

# PROFILES GROUP
@cli.group()
def profiles():
    pass

@profiles.command(name="list")
@click.option("--gender", default=None)
@click.option("--country", default=None)
@click.option("--age-group", default=None)
@click.option("--min-age", default=None, type=int)
@click.option("--max-age", default=None, type=int)
@click.option("--sort-by", default=None)
@click.option("--order", default="asc")
@click.option("--page", default=1, type=int)
@click.option("--limit", default=10, type=int)
def list_profiles(gender, country, age_group, min_age, max_age, sort_by, order, page, limit):
    params = {k: v for k, v in {
        "gender": gender, "country_id": country, "age_group": age_group,
        "min_age": min_age, "max_age": max_age, "sort_by": sort_by,
        "order": order, "page": page, "limit": limit,
    }.items() if v is not None}

    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
        progress.add_task("Fetching profiles...", total=None)
        resp, err = api_get("/profiles/", params)

    if err:
        console.print(f"[red]{err}[/red]")
        return
    data = resp.json()
    console.print(f"Page {data['page']} of {data['total_pages']} | Total: {data['total']}")
    print_profiles(data.get("data", []))

@profiles.command(name="get")
@click.argument("id")
def get_profile(id):
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
        progress.add_task("Fetching profile...", total=None)
        resp, err = api_get(f"/profiles/{id}")
    if err:
        console.print(f"[red]{err}[/red]")
        return
    print_profile(resp.json().get("data", {}))

@profiles.command(name="search")
@click.argument("query")
@click.option("--page", default=1, type=int)
@click.option("--limit", default=10, type=int)
def search_profiles(query, page, limit):
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
        progress.add_task("Searching...", total=None)
        resp, err = api_get("/profiles/search", {"q": query, "page": page, "limit": limit})
    if err:
        console.print(f"[red]{err}[/red]")
        return
    data = resp.json()
    print_profiles(data.get("data", []))

@profiles.command(name="create")
@click.option("--name", required=True)
def create_profile(name):
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
        progress.add_task("Creating profile...", total=None)
        resp, err = api_post("/profiles/", {"name": name})
    if err:
        console.print(f"[red]{err}[/red]")
        return
    if resp.status_code == 403:
        console.print("[red]Access denied. Admin only.[/red]")
        return
    print_profile(resp.json().get("data", {}))

@profiles.command(name="export")
@click.option("--format", default="csv")
@click.option("--gender", default=None)
@click.option("--country", default=None)
def export_profiles(format, gender, country):
    import requests as req
    from insighta.auth import load_credentials, refresh_if_needed, BACKEND_URL
    from datetime import datetime

    creds = load_credentials()
    if not creds:
        console.print("[red]Not logged in[/red]")
        return

    token = creds.get("access_token") or refresh_if_needed()
    headers = {"Authorization": f"Bearer {token}", "X-API-Version": "1"}
    params = {k: v for k, v in {"gender": gender, "country_id": country}.items() if v}

    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
        progress.add_task("Exporting...", total=None)
        resp = req.get(f"{BACKEND_URL}/api/profiles/export", headers=headers, params=params)

    if resp.status_code != 200:
        console.print(f"[red]Export failed: {resp.text}[/red]")
        return

    filename = f"profiles_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.csv"
    with open(filename, "w") as f:
        f.write(resp.text)
    console.print(f"[green]Exported to {filename}[/green]")