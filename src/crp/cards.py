"""
Generate synthetic cards for customers. Pure Python: no database, no clock.
"""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from faker import Faker

from crp.customers import Customer

PRODUCT_CODES = ["TRAVEL_PLUS", "DINING_PLUS", "GROCERY_PLUS", "EVERYDAY"]
CREDIT_LIMITS_CENTS = [200_000, 500_000, 1_000_000, 2_000_000]
FIRST_OPENED_AT = datetime(2022, 1, 1, tzinfo=UTC)
LAST_OPENED_AT = datetime(2025, 12, 31, tzinfo=UTC)
LAST_CLOSED_AT = datetime(2026, 10, 31, tzinfo=UTC)


@dataclass(frozen=True)
class Card:
    card_token: str
    customer_email: str
    product_code: str
    last4: str
    status: str
    credit_limit_cents: int
    opened_at: datetime
    closed_at: datetime | None


def generate_cards(seed: int, customers: list[Customer]) -> list[Card]:
    """Return 1 to 3 cards per customer, each for a different product."""
    fake = Faker("en_US")
    fake.seed_instance(f"{seed}:card")
    cards = []
    for customer in customers:
        card_count = fake.random_int(1, 3)
        for product_code in fake.random.sample(PRODUCT_CODES, k=card_count):
            cards.append(_make_card(fake, customer, product_code))
    return cards


def _make_card(fake: Faker, customer: Customer, product_code: str) -> Card:
    status = _choose_status(fake, customer)
    opened_at = _random_day(fake, FIRST_OPENED_AT, LAST_OPENED_AT)
    closed_at = None
    if status == "closed":
        closed_at = _random_day(fake, opened_at, LAST_CLOSED_AT)
    return Card(
        card_token=fake.uuid4(),
        customer_email=customer.email,
        product_code=product_code,
        last4=fake.numerify("####"),
        status=status,
        credit_limit_cents=fake.random.choice(CREDIT_LIMITS_CENTS),
        opened_at=opened_at,
        closed_at=closed_at,
    )


def _random_day(fake: Faker, start: datetime, end: datetime) -> datetime:
    return start + timedelta(days=fake.random_int(0, (end - start).days))


def _choose_status(fake: Faker, customer: Customer) -> str:
    if customer.status == "closed":
        return "closed"
    roll = fake.random.random()
    if roll < 0.05:
        return "closed"
    elif roll < 0.08:
        return "blocked"
    return "active"
