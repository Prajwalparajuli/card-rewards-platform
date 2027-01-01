"""
Load generated master data into PostgreSQL. Safe to rerun.
"""

import os
from dataclasses import asdict

import psycopg

from crp.cards import generate_cards
from crp.config import CUSTOMER_COUNT, MERCHANT_COUNT, SEED
from crp.customers import generate_customers
from crp.merchants import generate_merchants

INSERT_CUSTOMER = """
    INSERT INTO rewards.customer
        (first_name, last_name, email, phone, date_of_birth,
         address_line1, city, state, postal_code, status)
    VALUES
        (%(first_name)s, %(last_name)s, %(email)s, %(phone)s, %(date_of_birth)s,
         %(address_line1)s, %(city)s, %(state)s, %(postal_code)s, %(status)s)
    ON CONFLICT DO NOTHING
"""

INSERT_MERCHANT = """
    INSERT INTO rewards.merchant
        (merchant_code, name, mcc, city, country)
    VALUES
        (%(merchant_code)s, %(name)s, %(mcc)s, %(city)s, %(country)s)
    ON CONFLICT DO NOTHING
"""

INSERT_CARD = """
    INSERT INTO rewards.card
        (card_token, customer_id, card_product_id, last4, status,
        credit_limit_cents, opened_at, closed_at)
    SELECT
        %(card_token)s, c.customer_id, p.card_product_id, %(last4)s, %(status)s,
        %(credit_limit_cents)s, %(opened_at)s, %(closed_at)s
    FROM rewards.customer AS c
    CROSS JOIN rewards.card_product AS p
    WHERE lower(c.email) = %(customer_email)s
        AND p.code = %(product_code)s
    ON CONFLICT DO NOTHING
"""


def connect() -> psycopg.Connection:
    return psycopg.connect(
        host="127.0.0.1",
        port=os.environ.get("POSTGRES_PORT", "5432"),
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        dbname=os.environ["POSTGRES_DB"],
    )


def load(conn: psycopg.Connection, name: str, sql: str, items: list) -> None:
    """
    Insert every item with the given SQL, then print how many rows were new.
    """
    rows = [asdict(item) for item in items]
    with conn.cursor() as cur:
        cur.executemany(sql, rows)
        print(f"{name}: {len(rows)} generated, {cur.rowcount} inserted")


def main() -> None:
    customers = generate_customers(SEED, CUSTOMER_COUNT)
    merchants = generate_merchants(SEED, MERCHANT_COUNT)
    cards = generate_cards(SEED, customers)
    with connect() as conn:
        load(conn, "customer", INSERT_CUSTOMER, customers)
        load(conn, "merchant", INSERT_MERCHANT, merchants)
        load(conn, "card", INSERT_CARD, cards)


if __name__ == "__main__":
    main()
