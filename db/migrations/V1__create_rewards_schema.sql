CREATE EXTENSION IF NOT EXISTS btree_gist WITH SCHEMA public;

CREATE SCHEMA rewards;

CREATE TABLE rewards.reward_category (
    category_code   text PRIMARY KEY,
    description     text NOT NULL,
    created_at      timestamptz NOT NULL DEFAULT now(),
    updated_at      timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE rewards.mcc_category (
    mcc             char(4) PRIMARY KEY CHECK (mcc ~ '^[0-9]{4}$'),
    category_code   text NOT NULL REFERENCES rewards.reward_category(category_code),
    description     text NOT NULL,
    created_at      timestamptz NOT NULL DEFAULT now(),
    updated_at      timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE rewards.customer (
    customer_id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    first_name          text NOT NULL,
    last_name           text NOT NULL,
    email               text NOT NULL,
    phone               text NOT NULL,
    date_of_birth       date NOT NULL,
    address_line1       text NOT NULL,
    city                text NOT NULL,
    state               char(2) NOT NULL,
    postal_code         text NOT NULL,
    status              text NOT NULL CHECK (status IN ('active','closed')),
    created_at          timestamptz NOT NULL DEFAULT now(),
    updated_at          timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE rewards.card_product (
    card_product_id     int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code                text NOT NULL UNIQUE,
    name                text NOT NULL,
    annual_fee_cents    bigint NOT NULL CHECK (annual_fee_cents >= 0),
    created_at          timestamptz NOT NULL DEFAULT now(),
    updated_at          timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE rewards.card (
    card_id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    card_token          uuid NOT NULL UNIQUE DEFAULT gen_random_uuid(),
    customer_id         bigint NOT NULL REFERENCES rewards.customer(customer_id),
    card_product_id     int NOT NULL REFERENCES rewards.card_product(card_product_id),
    last4               char(4) NOT NULL CHECK (last4 ~ '^[0-9]{4}$'),
    status              text NOT NULL CHECK (status IN ('active','blocked','closed')),
    credit_limit_cents  bigint NOT NULL CHECK (credit_limit_cents > 0),
    opened_at           timestamptz NOT NULL,
    closed_at           timestamptz,
    created_at          timestamptz NOT NULL DEFAULT now(),
    updated_at          timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT card_closed_consistent_chk
        CHECK ((status = 'closed') = (closed_at IS NOT NULL)),
    CONSTRAINT card_closed_after_opened_chk
        CHECK (closed_at IS NULL OR closed_at >= opened_at)
);

CREATE TABLE rewards.merchant (
    merchant_id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name                text NOT NULL,
    mcc                 char(4) NOT NULL REFERENCES rewards.mcc_category(mcc),
    city                text NOT NULL,
    country             char(2) NOT NULL,
    created_at          timestamptz NOT NULL DEFAULT now(),
    updated_at          timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE rewards.reward_rule (
    reward_rule_id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    card_product_id         int NOT NULL REFERENCES rewards.card_product(card_product_id),
    category_code           text NOT NULL REFERENCES rewards.reward_category(category_code),
    points_per_dollar       numeric(5,2) NOT NULL CHECK (points_per_dollar > 0),
    valid_from              timestamptz NOT NULL,
    valid_to                timestamptz,
    created_at              timestamptz NOT NULL DEFAULT now(),
    updated_at              timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT reward_rule_valid_period_chk
        CHECK (valid_to IS NULL OR valid_to > valid_from),
    CONSTRAINT reward_rule_no_overlap_excl
        EXCLUDE USING gist (
            card_product_id WITH =,
            category_code   WITH =,
            tstzrange(valid_from, valid_to, '[)') WITH &&
        )
);

CREATE INDEX card_customer_id_idx       ON rewards.card(customer_id);
CREATE INDEX card_card_product_id_idx   ON rewards.card(card_product_id);
CREATE INDEX merchant_mcc_idx           ON rewards.merchant(mcc);
CREATE UNIQUE INDEX customer_email_lower_uq ON rewards.customer(lower(email));

CREATE FUNCTION rewards.set_updated_at()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at := now();
    RETURN NEW;
END;
$$;

CREATE TRIGGER reward_category_set_updated_at
    BEFORE UPDATE ON rewards.reward_category
    FOR EACH ROW EXECUTE FUNCTION rewards.set_updated_at();

CREATE TRIGGER mcc_category_set_updated_at
    BEFORE UPDATE ON rewards.mcc_category
    FOR EACH ROW EXECUTE FUNCTION rewards.set_updated_at();

CREATE TRIGGER customer_set_updated_at
    BEFORE UPDATE ON rewards.customer
    FOR EACH ROW EXECUTE FUNCTION rewards.set_updated_at();

CREATE TRIGGER card_product_set_updated_at
    BEFORE UPDATE ON rewards.card_product
    FOR EACH ROW EXECUTE FUNCTION rewards.set_updated_at();

CREATE TRIGGER card_set_updated_at
    BEFORE UPDATE ON rewards.card
    FOR EACH ROW EXECUTE FUNCTION rewards.set_updated_at();

CREATE TRIGGER merchant_set_updated_at
    BEFORE UPDATE ON rewards.merchant
    FOR EACH ROW EXECUTE FUNCTION rewards.set_updated_at();

CREATE TRIGGER reward_rule_set_updated_at
    BEFORE UPDATE ON rewards.reward_rule
    FOR EACH ROW EXECUTE FUNCTION rewards.set_updated_at();