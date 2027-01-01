"""
Generate one day of purchase events. Pure Python: no database, no clock.
"""

import json
from dataclasses import asdict, dataclass
from datetime import UTC, date, datetime, time, timedelta
from random import Random
from uuid import UUID

from crp.cards import Card
from crp.merchants import Merchant

SECONDS_PER_DAY = 86_400

# mcc: (smallest, largest) purchase in cents
AMOUNT_RANGES_CENTS = {
    "5812": (1_200, 15_000),
    "5814": (500, 3_000),
    "5411": (800, 25_000),
    "5499": (500, 6_000),
    "4511": (9_000, 90_000),
    "7011": (8_000, 60_000),
    "4121": (700, 7_000),
    "5541": (1_500, 9_000),
    "5542": (1_500, 9_000),
    "5311": (1_000, 30_000),
    "5732": (2_000, 150_000),
    "5912": (400, 8_000),
    "4900": (3_000, 30_000),
}


@dataclass(frozen=True)
class Purchase:
    event_id: str
    card_token: str
    merchant_code: str
    amount_cents: int
    currency: str
    occurred_at: datetime


def generate_purchases(
    seed: int, day: date, count: int, cards: list[Card], merchants: list[Merchant]
) -> list[Purchase]:
    """Return the same purchases, in time order, for the same inputs."""
    rng = Random(f"{seed}:purchase:{day.isoformat()}")
    active_cards = [card for card in cards if card.status == "active"]
    purchases = [
        _make_purchase(rng, day, active_cards, merchants) for _ in range(count)
    ]
    return sorted(purchases, key=lambda purchase: purchase.occurred_at)


def _make_purchase(
    rng: Random, day: date, active_cards: list[Card], merchants: list[Merchant]
) -> Purchase:
    card = rng.choice(active_cards)
    merchant = rng.choice(merchants)
    smallest, largest = AMOUNT_RANGES_CENTS[merchant.mcc]
    day_start = datetime.combine(day, time.min, tzinfo=UTC)
    return Purchase(
        event_id=str(UUID(int=rng.getrandbits(128), version=4)),
        card_token=card.card_token,
        merchant_code=merchant.merchant_code,
        amount_cents=int(rng.triangular(smallest, largest, smallest)),
        currency="USD",
        occurred_at=day_start + timedelta(seconds=rng.randrange(SECONDS_PER_DAY)),
    )


def to_json_line(purchase: Purchase) -> str:
    event = asdict(purchase)
    event["occurred_at"] = purchase.occurred_at.isoformat()
    return json.dumps(event)
