"""Break some purchase events on purpose, and record exactly which ones."""

import json
from dataclasses import replace
from datetime import date, timedelta
from random import Random

from crp.purchases import Purchase, to_json_line

DUPLICATE_SHARE = 0.01
LATE_SHARE = 0.02
MALFORMED_SHARE = 0.005


def inject_faults(
    seed: int, day: date, purchases: list[Purchase]
) -> tuple[list[str], dict]:
    """Return the lines to write, and a manifest of what was broken."""
    rng = Random(f"{seed}:fault:{day.isoformat()}")
    duplicate_count = round(len(purchases) * DUPLICATE_SHARE)
    late_count = round(len(purchases) * LATE_SHARE)
    malformed_count = round(len(purchases) * MALFORMED_SHARE)

    # sample() never repeats, so each purchase gets at most one fault.
    picked = rng.sample(
        range(len(purchases)), k=duplicate_count + late_count + malformed_count
    )
    duplicates = set(picked[:duplicate_count])
    late = set(picked[duplicate_count : duplicate_count + late_count])
    malformed = set(picked[duplicate_count + late_count :])

    lines = []  # pairs of (place in the file, text)
    faults = {"duplicate": [], "late": [], "malformed": []}
    for place, purchase in enumerate(purchases):
        if place in late:
            days_late = rng.randint(1, 3)
            purchase = replace(
                purchase, occurred_at=purchase.occurred_at - timedelta(days=days_late)
            )
            faults["late"].append(purchase.event_id)
        line = to_json_line(purchase)
        if place in malformed:
            line = _break_line(rng, line)
            faults["malformed"].append(purchase.event_id)
        lines.append((place, line))
        if place in duplicates:
            lines.append((place + rng.randint(1, 500), line))
            faults["duplicate"].append(purchase.event_id)

    lines.sort(key=lambda pair: pair[0])
    manifest = {
        "date": day.isoformat(),
        "counts": {
            "lines": len(lines),
            "purchases": len(purchases),
            **{name: len(event_ids) for name, event_ids in faults.items()},
        },
        "event_ids": faults,
    }
    return [line for _, line in lines], manifest


def _break_line(rng: Random, line: str) -> str:
    kind = rng.choice(["cut_off", "missing_field", "negative_amount"])
    if kind == "cut_off":
        return line[: len(line) // 2]

    event = json.loads(line)
    if kind == "missing_field":
        del event["card_token"]
    else:
        event["amount_cents"] = -event["amount_cents"]
    return json.dumps(event)
