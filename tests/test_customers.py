from datetime import date

from crp.customers import generate_customers


def test_same_seed_gives_same_customers():
    first = generate_customers(seed=42, count=100)
    second = generate_customers(seed=42, count=100)
    assert first == second


def test_different_seed_gives_different_customers():
    first = generate_customers(seed=42, count=100)
    second = generate_customers(seed=43, count=100)
    assert first != second


def test_emails_are_unique():
    customers = generate_customers(seed=42, count=5000)
    emails = {customer.email for customer in customers}
    assert len(emails) == 5000


def test_first_customer_matches_known_result():
    customer = generate_customers(seed=42, count=1)[0]
    assert customer.email == "logan.wells.1@example.com"
    assert customer.date_of_birth == date(1978, 11, 19)
    assert customer.postal_code == "34129"
