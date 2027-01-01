import json
from collections import Counter
from datetime import date

from crp.cards import generate_cards
from crp.customers import generate_customers
from crp.faults import inject_faults
from crp.merchants import generate_merchants
from crp.purchases import generate_purchases, to_json_line

DAY = date(2026, 12, 1)
CARDS = generate_cards(seed=42, customers=generate_customers(seed=42, count=1000))
MERCHANTS = generate_merchants(seed=42, count=100)
PURCHASES = generate_purchases(42, DAY, 5000, CARDS, MERCHANTS)
LINES, MANIFEST = inject_faults(42, DAY, PURCHASES)
BROKEN = MANIFEST["event_ids"]


def read_good_events(lines: list[str]) -> list[dict]:
    """Return only the events that a careful reader would accept."""
    good = []
    for line in lines:
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if "card_token" in event and event["amount_cents"] > 0:
            good.append(event)
    return good


GOOD_EVENTS = read_good_events(LINES)


def test_malformed_events_match_the_manifest():
    good_ids = {event["event_id"] for event in GOOD_EVENTS}
    rejected_ids = {purchase.event_id for purchase in PURCHASES} - good_ids
    assert len(rejected_ids) == 25
    assert rejected_ids == set(BROKEN["malformed"])


def test_other_purchases_are_unchanged():
    lines = set(LINES)
    changed_ids = set(BROKEN["late"]) | set(BROKEN["malformed"])
    for purchase in PURCHASES:
        if purchase.event_id not in changed_ids:
            assert to_json_line(purchase) in lines


def test_same_inputs_give_same_faults():
    first = inject_faults(42, DAY, PURCHASES)
    second = (LINES, MANIFEST)
    assert first == second


def test_duplicates_match_the_manifest():
    times_seen = Counter(event["event_id"] for event in GOOD_EVENTS)
    repeated_ids = {event_id for event_id, times in times_seen.items() if times > 1}
    assert len(repeated_ids) == 50
    assert repeated_ids == set(BROKEN["duplicate"])


def test_late_events_match_the_manifest():
    late_ids = {
        event["event_id"]
        for event in GOOD_EVENTS
        if not event["occurred_at"].startswith("2026-12-01")
    }

    assert len(late_ids) == 100
    assert late_ids == set(BROKEN["late"])
