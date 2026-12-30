"""
Write one day of purchase events to a file. Safe to rerun.
"""

import argparse
import json
from dataclasses import asdict
from datetime import date
from pathlib import Path

from crp.cards import generate_cards
from crp.config import CUSTOMER_COUNT, MERCHANT_COUNT, PURCHASES_PER_DAY, SEED
from crp.customers import generate_customers
from crp.merchants import generate_merchants
from crp.purchases import Purchase, generate_purchases

EVENTS_DIR = Path("data/events/purchases")


def to_json_line(purchase: Purchase) -> str:
    event = asdict(purchase)
    event["occurred_at"] = purchase.occurred_at.isoformat()
    return json.dumps(event)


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

    path = EVENTS_DIR / f"date={args.date}" / "purchases.jsonl"
    write_lines(path, [to_json_line(purchase) for purchase in purchases])
    print(f"{path}: {len(purchases)} events")


if __name__ == "__main__":
    main()
