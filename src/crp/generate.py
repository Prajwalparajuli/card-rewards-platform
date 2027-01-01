"""
Write one day of purchase events to a file. Safe to rerun.
"""

import argparse
import json
from datetime import date
from pathlib import Path

from crp.cards import generate_cards
from crp.config import CUSTOMER_COUNT, MERCHANT_COUNT, PURCHASES_PER_DAY, SEED
from crp.customers import generate_customers
from crp.faults import inject_faults
from crp.merchants import generate_merchants
from crp.purchases import generate_purchases

EVENTS_DIR = Path("data/events/purchases")
MANIFESTS_DIR = Path("data/manifests/purchases")


def write_lines(path: Path, lines: list[str]) -> None:
    """Write to a temporary file, then rename it, so readers never see half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(".tmp")
    with temporary_path.open("w", encoding="utf-8", newline="\n") as file:
        for line in lines:
            file.write(line + "\n")
    temporary_path.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", type=date.fromisoformat, required=True)
    parser.add_argument("--count", type=int, default=PURCHASES_PER_DAY)
    args = parser.parse_args()

    cards = generate_cards(SEED, generate_customers(SEED, CUSTOMER_COUNT))
    merchants = generate_merchants(SEED, MERCHANT_COUNT)
    purchases = generate_purchases(SEED, args.date, args.count, cards, merchants)

    lines, manifest = inject_faults(SEED, args.date, purchases)

    events_path = EVENTS_DIR / f"date={args.date}" / "purchases.jsonl"
    manifest_path = MANIFESTS_DIR / f"date={args.date}.json"
    write_lines(events_path, lines)
    write_lines(manifest_path, [json.dumps(manifest, indent=2)])
    print(f"{events_path}: {len(lines)} lines")
    print(f"{manifest_path}: {manifest['counts']}")


if __name__ == "__main__":
    main()
