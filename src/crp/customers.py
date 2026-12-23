"""
Generate synthetic customers.
Pure Python: no database, no clock.
"""

from dataclasses import dataclass
from datetime import date, timedelta

from faker import Faker

OLDEST_BIRTH_DATE = date(1945, 1, 1)
YOUNGEST_BIRTH_DATE = date(2005, 12, 31)
CLOSED_SHARE = 0.05


@dataclass(frozen=True)
class Customer:
    first_name: str
    last_name: str
    email: str
    phone: str
    date_of_birth: date
    address_line1: str
    city: str
    state: str
    postal_code: str
    status: str


def generate_customers(seed: int, count: int) -> list[Customer]:
    """
    Return the same customers every time for the same seed and count.
    """
    fake = Faker("en_US")
    fake.seed_instance(f"{seed}:customer")
    return [_make_customer(fake, number) for number in range(1, count + 1)]


def _make_customer(fake: Faker, number: int) -> Customer:
    first_name = fake.first_name()
    last_name = fake.last_name()
    state = fake.state_abbr(
        include_territories=False, include_freely_associated_states=False
    )
    birth_range_days = (YOUNGEST_BIRTH_DATE - OLDEST_BIRTH_DATE).days
    return Customer(
        first_name=first_name,
        last_name=last_name,
        email=f"{first_name}.{last_name}.{number}@example.com".lower(),
        phone=fake.numerify("+1-%##-555-01##"),
        date_of_birth=OLDEST_BIRTH_DATE
        + timedelta(days=fake.random_int(0, birth_range_days)),
        address_line1=fake.street_address(),
        city=fake.city(),
        state=state,
        postal_code=fake.zipcode_in_state(state),
        status="closed" if fake.random.random() < CLOSED_SHARE else "active",
    )
