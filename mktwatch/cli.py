import json
import sys

import click

from .applier import apply_changes
from .kite_client import create_kite_client


@click.command()
@click.option("--watch-id", "-w", type=int, help="Specific watch ID (default: all)")
def dump_mktwatch(watch_id):
    """Dump marketwatch items to JSON lines format."""
    kite = create_kite_client()
    watches = kite._get("marketwatch.list")

    for watch in watches[0]["items"]:
        if watch_id is not None and watch["id"] != watch_id:
            continue
        groups = kite._get("marketwatch.items", url_args={"watch_id": watch["id"]})
        for group in groups["groups"]:
            for item in group["items"]:
                print(
                    json.dumps(
                        {
                            "watch_id": watch["id"],
                            "watch_name": watch.get("name", ""),
                            "group_id": group.get("id"),
                            "item_id": item["id"],
                            "tradingsymbol": item["tradingsymbol"],
                            "exchange": item["exchange"],
                            "instrument_token": item.get("instrument_token"),
                        }
                    )
                )


@click.command()
@click.option(
    "--apply", "do_apply", is_flag=True, help="Apply changes (default: dry-run)"
)
@click.option("--verbose", "-v", is_flag=True, help="Show detailed output")
def apply_categorization(do_apply, verbose):
    """Apply sector categorizations from stdin.

    Reads JSON array of marketwatches and creates them via API.
    Expected format: [{"name": "Sector", "items": [{"exchange": "NSE", "tradingsymbol": "SYM", "weight": 0}, ...]}]

    Default is dry-run mode - use --apply to make actual API calls.
    """
    kite = create_kite_client()
    content = sys.stdin.read().strip()

    if not content:
        click.echo("Error: No input provided", err=True)
        sys.exit(1)

    # Parse JSON array of marketwatches
    try:
        marketwatches = json.loads(content)
    except json.JSONDecodeError as e:
        click.echo(f"Error: Invalid JSON - {e}", err=True)
        sys.exit(1)

    if not isinstance(marketwatches, list):
        click.echo("Error: Expected JSON array of marketwatches", err=True)
        sys.exit(1)

    if not do_apply:
        click.echo("DRY RUN - use --apply to execute", err=True)

    total_stats = {"marketwatches_created": 0, "items_added": 0, "errors": 0}

    for mw in marketwatches:
        stats = apply_changes(kite, mw, dry_run=not do_apply, verbose=verbose)
        if stats["marketwatch_created"]:
            total_stats["marketwatches_created"] += 1
        total_stats["items_added"] += stats["items_added"]
        total_stats["errors"] += stats["errors"]

    if not do_apply:
        click.echo(f"\nTotal: {len(marketwatches)} marketwatches to create")
    else:
        click.echo(f"\nTotal: {total_stats['marketwatches_created']} marketwatches created, {total_stats['items_added']} items added, {total_stats['errors']} errors")


if __name__ == "__main__":
    dump_mktwatch()
