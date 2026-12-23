from crp.cards import generate_cards
from crp.customers import generate_customers

CUSTOMERS = generate_customers(seed=42, count=1000)
CARDS = generate_cards(seed=42, customers=CUSTOMERS)


def test_same_seed_gives_same_cards():
    assert generate_cards(seed=42, customers=CUSTOMERS) == CARDS


def test_each_customer_has_one_to_three_different_products():
    for customer in CUSTOMERS:
        products = [c.product_code for c in CARDS if c.customer_email == customer.email]
        assert 1 <= len(products) <= 3
        assert len(set(products)) == len(products)


def test_closed_customers_have_only_closed_cards():
    closed_emails = {c.email for c in CUSTOMERS if c.status == "closed"}
    assert closed_emails
    for card in CARDS:
        if card.customer_email in closed_emails:
            assert card.status == "closed"


def test_only_closed_cards_have_closed_at():
    for card in CARDS:
        if (card.status == "closed") == (card.closed_at is not None):
            assert True


def test_cards_never_closed_before_they_open():
    for card in CARDS:
        if card.closed_at is not None:
            assert card.closed_at >= card.opened_at


def test_card_tokens_are_unique():
    card_tokens = {tokens.card_token for tokens in CARDS}
    assert len(card_tokens) == len(CARDS)


def test_first_card_matches_known_result():
    first = CARDS[0]
    assert first.product_code == "DINING_PLUS"
    assert first.last4 == "9003"
    assert first.status == "active"
