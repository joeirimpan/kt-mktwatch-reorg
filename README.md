# kt-mktwatch-reorg

CLI tools for managing Kite (Zerodha) marketwatch sector categorizations.

## Installation

```bash
devbox init
devbox shell
ub pip install -e .
```

## Environment Variables

Set these before running the CLI commands:

```bash
export KT_API_KEY="your_api_key"
export KT_ACCESS_TOKEN="your_access_token"
```

For token generation, also set:

```bash
export KT_API_SECRET="your_api_secret"
```

## CLI Commands

### dump-mktwatch

Dump marketwatch items to JSON lines format.

```bash
# Dump all marketwatches
dump-mktwatch > items.jsonl
```

Output format (one JSON object per line):

```json
{"watch_id": 1, "watch_name": "My Watch", "group_id": 0, "item_id": 123, "tradingsymbol": "SBIN", "exchange": "NSE", "instrument_token": 779521}
```

### categorize using claude

cat items.jsonl | claude -p "$(cat prompts/categorize.txt)" > categorized.json

### apply-categorization

Create marketwatches from JSON input.

```bash
# Dry run (default)
cat categorized.json | apply-categorization

# Apply changes
cat categorized.json | apply-categorization --apply

# Verbose output
cat categorized.json | apply-categorization --apply --verbose
```

Input format:

```json
[
  {
    "name": "Banking",
    "items": [
      {"exchange": "NSE", "tradingsymbol": "SBIN", "weight": 0},
      {"exchange": "NSE", "tradingsymbol": "HDFCBANK", "weight": 0}
    ]
  }
]
```
