-- Stable public identifier for merchants: used by events and by the seed.
ALTER TABLE rewards.merchant
    ADD COLUMN merchant_code text NOT NULL,
    ADD CONSTRAINT merchant_code_uq UNIQUE (merchant_code),
    ADD CONSTRAINT merchant_code_format_chk CHECK (merchant_code ~ '^M[0-9]{6}$');
