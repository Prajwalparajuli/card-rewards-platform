"""
Generate synthetic merchants. Pure Python: no database, no clock.
"""

from dataclasses import dataclass

from faker import Faker

# mcc: (word used in the merchant name, relative share of merchants)
MCC_PROFILES = {
    "5812": ("Restaurant", 25),
    "5814": ("Burgers", 15),
    "5411": ("Market", 10),
    "5499": ("Fine Foods", 4),
    "4511": ("Airlines", 1),
    "7011": ("Hotel", 5),
    "4121": ("Taxi", 3),
    "5541": ("Service Station", 6),
    "5542": ("Fuel", 6),
    "5311": ("Department Store", 5),
    "5732": ("Electronics", 6),
    "5912": ("Pharmacy", 8),
    "4900": ("Utilities", 6),
}


@dataclass(frozen=True)
class Merchant:
    merchant_code: str
    name: str
    mcc: str
    city: str
    country: str


def generate_merchants(seed: int, count: int) -> list[Merchant]:
    """
    Return the same merchants every time for the same seed and count.
    """
    fake = Faker("en_US")
    fake.seed_instance(f"{seed}:merchant")
    return [_make_merchant(fake, number) for number in range(1, count + 1)]


def _make_merchant(fake: Faker, number: int) -> Merchant:
    mccs = list(MCC_PROFILES)
    weights = [share for _, share in MCC_PROFILES.values()]
    mcc = fake.random.choices(mccs, weights=weights)[0]
    name_word, _ = MCC_PROFILES[mcc]
    return Merchant(
        merchant_code=f"M{number:06d}",
        name=f"{fake.last_name()} {name_word}",
        mcc=mcc,
        city=fake.city(),
        country="US",
    )
