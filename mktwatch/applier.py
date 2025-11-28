import sys


def apply_changes(kite, marketwatch, dry_run=True, verbose=False):
    """Apply marketwatch creation and item addition.

    Creates a new marketwatch and adds items to it via the Kite API.

    Args:
        kite: KiteConnect client instance
        marketwatch: Dict with name and items list
            {"name": "Banking", "items": [{"exchange": "NSE", "tradingsymbol": "SBIN", "weight": 0}, ...]}
        dry_run: If True, only print what would be done
        verbose: If True, print detailed progress

    Returns:
        Dict with stats: marketwatch_created, items_added, errors
    """
    name = marketwatch["name"]
    items = marketwatch["items"]

    print(f"Processing marketwatch '{name}' with {len(items)} items")

    stats = {"marketwatch_created": False, "items_added": 0, "errors": 0}
    errors = []

    if dry_run:
        print(f"  [DRY-RUN] CREATE marketwatch '{name}'")
        for item in items:
            print(f"    [DRY-RUN] ADD {item['exchange']}:{item['tradingsymbol']}")
    else:
        try:
            result = kite._post(
                "marketwatch.create",
                params={"name": name},
            )
            watch_id = result["id"]
            stats["marketwatch_created"] = True
            if verbose:
                print(f"  CREATED marketwatch '{name}' (id={watch_id})")

            for item in items:
                try:
                    kite._post(
                        "marketwatch.items.create",
                        url_args={"watch_id": watch_id},
                        params={
                            "exchange": item["exchange"],
                            "tradingsymbol": item["tradingsymbol"],
                            "weight": item.get("weight", 0),
                        },
                    )
                    stats["items_added"] += 1
                    if verbose:
                        print(f"    ADDED {item['exchange']}:{item['tradingsymbol']}")
                except Exception as e:
                    errors.append(
                        f"Failed to add {item['exchange']}:{item['tradingsymbol']}: {e}"
                    )
                    stats["errors"] += 1

        except Exception as e:
            errors.append(f"Failed to create marketwatch '{name}': {e}")
            stats["errors"] += 1

    # Print summary
    if not dry_run:
        print(f"\nSummary for '{name}':")
        print(f"  Marketwatch created: {stats['marketwatch_created']}")
        print(f"  Items added: {stats['items_added']}")

        if errors:
            print(f"  Errors: {stats['errors']}", file=sys.stderr)
            for err in errors:
                print(f"    - {err}", file=sys.stderr)

    return stats
