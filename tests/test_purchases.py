from datetime import date

from crp.cards import generate_cards
from crp.customers import generate_customers
from crp.merchants import MCC_PROFILES, generate_merchants
from crp.purchases import AMOUNT_RANGES_CENTS, generate_purchases

DAY = date(2026, 12, 1)
CARDS = generate_cards(seed=42, customers=generate_customers(seed=42, count=1000))
MERCHANTS = generate_merchants(seed=42, count=100)
PURCHASES = generate_purchases(42, DAY, 5000, CARDS, MERCHANTS)


def test_only_active_cards_are_used():
    active_tokens = {card.card_token for card in CARDS if card.status == "active"}
    assert len(active_tokens) < len(CARDS)
    for purchase in PURCHASES:
        assert purchase.card_token in active_tokens


def test_every_mcc_has_an_amount_range():
    assert set(AMOUNT_RANGES_CENTS) == set(MCC_PROFILES)


def test_amounts_are_within_range_for_the_merchant():
    mcc_by_code = {m.merchant_code: m.mcc for m in MERCHANTS}
    for purchase in PURCHASES:
        smallest, largest = AMOUNT_RANGES_CENTS[mcc_by_code[purchase.merchant_code]]
        assert smallest <= purchase.amount_cents <= largest


def test_same_inputs_give_same_purchases():
    first = generate_purchases(42, DAY, 5000, CARDS, MERCHANTS)
    second = generate_purchases(42, DAY, 5000, CARDS, MERCHANTS)
    assert first == second


def test_different_days_have_different_event_ids():
    next_day = generate_purchases(42, date(2026, 12, 2), 5000, CARDS, MERCHANTS)
    today_ids = {purchase.event_id for purchase in PURCHASES}
    next_day_ids = {purchase.event_id for purchase in next_day}
    assert today_ids.isdisjoint(next_day_ids)


def test_event_ids_are_unique():
    event_ids = {ids.event_id for ids in PURCHASES}
    assert len(event_ids) == len(PURCHASES)


def test_first_purchase_matches_known_result():
    first = PURCHASES[0]
    assert first.merchant_code == "M000031"
    assert first.amount_cents == 3797
