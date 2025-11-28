import os

from kiteconnect import KiteConnect


def create_kite_client() -> KiteConnect:
    """Create KiteConnect client with marketwatch routes registered."""
    api_key = os.environ.get("KT_API_KEY")
    access_token = os.environ.get("KT_ACCESS_TOKEN")

    if not api_key:
        raise ValueError("KT_API_KEY environment variable required")
    if not access_token:
        raise ValueError("KT_ACCESS_TOKEN environment variable required")

    kite = KiteConnect(
        root="https://kite.zerodha.com", api_key=api_key, access_token=access_token
    )

    # Register marketwatch routes using the pattern:
    # kite._routes["route.name"] = "/path"
    # Call with: kite._get("route.name")
    kite._routes["marketwatch.list"] = "/api/marketwatch"
    kite._routes["marketwatch.create"] = "/api/marketwatch"
    kite._routes["marketwatch.items"] = "/api/marketwatch/{watch_id}/items"
    kite._routes["marketwatch.items.create"] = "/api/marketwatch/{watch_id}/items"

    return kite
