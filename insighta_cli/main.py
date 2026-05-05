"""Main CLI module with all commands."""

import os
import sys
from datetime import datetime
import click
from typing import Optional

from .auth import OAuthFlow
from .config import Credentials
from .api_client import APIClient
from .token_manager import TokenManager
from .utils import (
    print_success,
    print_error,
    print_info,
    print_warning,
    format_table,
    format_profile_table,
    format_paginator_info,
    console,
)


@click.group()
def cli():
    """Insighta CLI - Secure access to Insighta Labs+ Profile Intelligence System."""
    pass


# ============================================================================
# AUTH COMMANDS (Top Level)
# ============================================================================


@cli.command()
def login():
    """Login to Insighta Labs+ using GitHub OAuth."""
    # Check if already authenticated
    if Credentials.is_authenticated():
        user_info = Credentials.get_user_info()
        username = user_info.get("username", "user") if user_info else "user"
        print_warning(f"Already logged in as @{username}")
        response = click.confirm("Do you want to login again?", default=False)
        if not response:
            return

    print_info("Starting GitHub OAuth authentication...")

    success, tokens, error = OAuthFlow.authenticate()

    if not success:
        print_error(f"Authentication failed: {error}")
        sys.exit(1)

    # Save tokens
    access_token = tokens["access_token"]
    refresh_token = tokens["refresh_token"]
    user_info = tokens["user_info"]

    TokenManager.save_tokens(access_token, refresh_token, user_info)

    username = user_info.get("username", "user")
    print_success(f"Successfully logged in as @{username}")


@cli.command()
def logout():
    """Logout from Insighta Labs+."""
    if not Credentials.is_authenticated():
        print_warning("Not currently logged in")
        return

    # Logout from server
    success, error = APIClient.logout()
    if error:
        print_warning(f"Server logout: {error}")

    # Clear local credentials
    Credentials.clear()
    print_success("Logged out successfully")


@cli.command()
def whoami():
    """Display current user information."""
    if not Credentials.is_authenticated():
        print_error("Not authenticated. Run 'insighta login' first.")
        sys.exit(1)

    success, user_info, error = APIClient.get_whoami()

    if not success:
        print_error(f"Failed to get user info: {error}")
        sys.exit(1)

    # Display user info
    console.print("\n[bold cyan]Current User:[/bold cyan]")
    data = [
        {
            "Field": "Username",
            "Value": user_info.get("username", "N/A"),
        },
        {
            "Field": "Email",
            "Value": user_info.get("email", "N/A"),
        },
        {
            "Field": "Role",
            "Value": user_info.get("role", "N/A"),
        },
        {
            "Field": "GitHub ID",
            "Value": user_info.get("github_id", "N/A"),
        },
    ]
    format_table(data, ["Field", "Value"])


# ============================================================================
# AUTH COMMANDS (Group - kept for backward compatibility)
# ============================================================================


@cli.group()
def auth():
    """Authentication commands."""
    pass


@auth.command()
def login_group():
    """Login to Insighta Labs+ using GitHub OAuth."""
    # Call the top-level login function
    login()


@auth.command()
def logout_group():
    """Logout from Insighta Labs+."""
    # Call the top-level logout function
    logout()


@auth.command()
def whoami_group():
    """Display current user information."""
    # Call the top-level whoami function
    whoami()


# ============================================================================
# PROFILES COMMANDS
# ============================================================================


@cli.group()
def profiles():
    """Profile management commands."""
    pass


@profiles.command("list")
@click.option("--page", type=int, default=1, help="Page number")
@click.option("--limit", type=int, default=10, help="Results per page")
@click.option("--gender", type=str, help="Filter by gender (male/female)")
@click.option("--country", type=str, help="Filter by country code (e.g., NG, US)")
@click.option("--age-group", type=str, help="Filter by age group (child/adult/senior)")
@click.option("--min-age", type=int, help="Minimum age")
@click.option("--max-age", type=int, help="Maximum age")
@click.option("--sort-by", type=str, default="created_at", help="Sort field")
@click.option("--order", type=click.Choice(["asc", "desc"]), default="desc", help="Sort order")
def list_profiles(page, limit, gender, country, age_group, min_age, max_age, sort_by, order):
    """List profiles with optional filtering and pagination."""
    if not Credentials.is_authenticated():
        print_error("Not authenticated. Run 'insighta login' first.")
        sys.exit(1)

    console.print("[cyan]Fetching profiles...[/cyan]", end="\r")

    success, data, error = APIClient.get_profiles(
        page=page,
        limit=limit,
        gender=gender,
        country=country,
        age_group=age_group,
        min_age=min_age,
        max_age=max_age,
        sort_by=sort_by,
        order=order,
    )

    console.print("[K", end="")  # Clear the line

    if not success:
        print_error(f"Failed to fetch profiles: {error}")
        sys.exit(1)

    # Display results
    profiles_list = data.get("data", [])
    pagination = {
        "page": data.get("page"),
        "limit": data.get("limit"),
        "total": data.get("total"),
        "total_pages": data.get("total_pages"),
    }

    if profiles_list:
        format_profile_table(profiles_list)
        console.print()
        format_paginator_info(
            pagination["page"],
            pagination["limit"],
            pagination["total"],
            pagination["total_pages"],
        )
    else:
        print_info("No profiles found")


@profiles.command("get")
@click.argument("profile_id")
def get_profile(profile_id):
    """Get details of a specific profile."""
    if not Credentials.is_authenticated():
        print_error("Not authenticated. Run 'insighta login' first.")
        sys.exit(1)

    console.print("[cyan]Fetching profile...[/cyan]", end="\r")

    success, data, error = APIClient.get_profile(profile_id)

    console.print("[K", end="")  # Clear the line

    if not success:
        print_error(f"Failed to fetch profile: {error}")
        sys.exit(1)

    # Display profile details
    profile = data.get("data", {})
    console.print("\n[bold cyan]Profile Details:[/bold cyan]")

    display_data = [
        {"Field": "ID", "Value": profile.get("id", "N/A")},
        {"Field": "Name", "Value": profile.get("name", "N/A")},
        {"Field": "Gender", "Value": profile.get("gender", "N/A")},
        {"Field": "Gender Probability", "Value": f"{profile.get('gender_probability', 0):.2%}"},
        {"Field": "Age", "Value": profile.get("age", "N/A")},
        {"Field": "Age Group", "Value": profile.get("age_group", "N/A")},
        {"Field": "Country", "Value": profile.get("country_name", "N/A")},
        {"Field": "Country Code", "Value": profile.get("country_id", "N/A")},
        {"Field": "Country Probability", "Value": f"{profile.get('country_probability', 0):.2%}"},
        {"Field": "Created At", "Value": profile.get("created_at", "N/A")},
    ]

    format_table(display_data, ["Field", "Value"])


@profiles.command("search")
@click.argument("query")
@click.option("--page", type=int, default=1, help="Page number")
@click.option("--limit", type=int, default=10, help="Results per page")
def search_profiles(query, page, limit):
    """Search profiles using natural language."""
    if not Credentials.is_authenticated():
        print_error("Not authenticated. Run 'insighta login' first.")
        sys.exit(1)

    console.print("[cyan]Searching profiles...[/cyan]", end="\r")

    success, data, error = APIClient.search_profiles(query, page=page, limit=limit)

    console.print("[K", end="")  # Clear the line

    if not success:
        print_error(f"Search failed: {error}")
        sys.exit(1)

    # Display results
    profiles_list = data.get("data", [])
    pagination = {
        "page": data.get("page"),
        "limit": data.get("limit"),
        "total": data.get("total"),
        "total_pages": data.get("total_pages"),
    }

    if profiles_list:
        format_profile_table(profiles_list)
        console.print()
        format_paginator_info(
            pagination["page"],
            pagination["limit"],
            pagination["total"],
            pagination["total_pages"],
        )
    else:
        print_info("No profiles found matching your search")


@profiles.command("create")
@click.option("--name", prompt="Profile name", help="Name of the person to profile")
def create_profile(name):
    """Create a new profile (admin only)."""
    if not Credentials.is_authenticated():
        print_error("Not authenticated. Run 'insighta login' first.")
        sys.exit(1)

    console.print("[cyan]Creating profile...[/cyan]", end="\r")

    success, data, error = APIClient.create_profile(name)

    console.print("[K", end="")  # Clear the line

    if not success:
        print_error(f"Failed to create profile: {error}")
        sys.exit(1)

    # Display created profile
    profile = data.get("data", {})
    print_success(f"Profile created successfully!")

    console.print("\n[bold cyan]Created Profile:[/bold cyan]")
    display_data = [
        {"Field": "ID", "Value": profile.get("id", "N/A")},
        {"Field": "Name", "Value": profile.get("name", "N/A")},
        {"Field": "Gender", "Value": profile.get("gender", "N/A")},
        {"Field": "Age", "Value": profile.get("age", "N/A")},
        {"Field": "Country", "Value": profile.get("country_name", "N/A")},
    ]
    format_table(display_data, ["Field", "Value"])


@profiles.command("export")
@click.option("--format", type=click.Choice(["csv"]), default="csv", help="Export format")
@click.option("--gender", type=str, help="Filter by gender")
@click.option("--country", type=str, help="Filter by country code")
@click.option("--age-group", type=str, help="Filter by age group")
@click.option("--min-age", type=int, help="Minimum age")
@click.option("--max-age", type=int, help="Maximum age")
@click.option("--sort-by", type=str, help="Sort field")
@click.option("--order", type=click.Choice(["asc", "desc"]), default="asc", help="Sort order")
def export_profiles(format, gender, country, age_group, min_age, max_age, sort_by, order):
    """Export profiles to CSV."""
    if not Credentials.is_authenticated():
        print_error("Not authenticated. Run 'insighta login' first.")
        sys.exit(1)

    console.print("[cyan]Exporting profiles...[/cyan]", end="\r")

    success, csv_data, error = APIClient.export_profiles(
        format=format,
        gender=gender,
        country=country,
        age_group=age_group,
        min_age=min_age,
        max_age=max_age,
        sort_by=sort_by,
        order=order,
    )

    console.print("[K", end="")  # Clear the line

    if not success:
        print_error(f"Export failed: {error}")
        sys.exit(1)

    # Save to file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"profiles_{timestamp}.csv"

    try:
        with open(filename, "w") as f:
            f.write(csv_data)
        print_success(f"Profiles exported to {filename}")
    except IOError as e:
        print_error(f"Failed to save file: {str(e)}")
        sys.exit(1)


# ============================================================================
# VERSION COMMAND
# ============================================================================


@cli.command()
def version():
    """Display CLI version."""
    from . import __version__

    console.print(f"[cyan]Insighta CLI[/cyan] version [bold]{__version__}[/bold]")


if __name__ == "__main__":
    cli()
