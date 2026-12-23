INSERT INTO rewards.reward_category (category_code, description)
VALUES
    ('dining', 'Restaurants and fast food'),
    ('grocery', 'Supermarkets and food stores'),
    ('travel', 'Airlines, hotels and taxis'),
    ('gas', 'Fuel'),
    ('other', 'Everything else')
ON CONFLICT DO NOTHING;

INSERT INTO rewards.mcc_category (mcc, category_code, description)
VALUES
    ('5812','dining','Restaurants'),
    ('5814','dining','Fast food'),
    ('5411','grocery','Supermarkets'),
    ('5499','grocery','Specialty food stores'),
    ('4511','travel','Airlines'),
    ('7011','travel','Hotels'),
    ('4121','travel','Taxis'),
    ('5541','gas','Service stations'),
    ('5542','gas','Fuel pumps'),
    ('5311','other','Department stores'),
    ('5732','other','Electronics'),
    ('5912','other','Pharmacies'),
    ('4900','other','Utilities')
ON CONFLICT DO NOTHING;

INSERT INTO rewards.card_product (code, name, annual_fee_cents)
VALUES
    ('TRAVEL_PLUS','Travel Plus', 9500),
    ('DINING_PLUS', 'Dining Plus', 0),
    ('GROCERY_PLUS', 'Grocery Plus', 0),
    ('EVERYDAY', 'Everyday', 0)
ON CONFLICT DO NOTHING;

INSERT INTO rewards.reward_rule
    (card_product_id, category_code, points_per_dollar, valid_from, valid_to)
SELECT p.card_product_id, r.category_code, r.points, r.valid_from, r.valid_to
FROM (VALUES
    ('TRAVEL_PLUS', 'dining', 2.00, timestamptz '2025-01-01 00:00:00+00', timestamptz '2026-12-01 00:00:00+00'),
    ('TRAVEL_PLUS', 'dining', 3.00, timestamptz '2026-12-01 00:00:00+00', NULL),
    ('TRAVEL_PLUS',  'grocery', 1.00, '2025-01-01 00:00:00+00', NULL),
    ('TRAVEL_PLUS',  'travel',  3.00, '2025-01-01 00:00:00+00', NULL),
    ('TRAVEL_PLUS',  'gas',     1.00, '2025-01-01 00:00:00+00', NULL),
    ('TRAVEL_PLUS',  'other',   1.00, '2025-01-01 00:00:00+00', NULL),
    ('DINING_PLUS',  'dining',  4.00, '2025-01-01 00:00:00+00', NULL),
    ('DINING_PLUS',  'grocery', 2.00, '2025-01-01 00:00:00+00', NULL),
    ('DINING_PLUS',  'travel',  1.00, '2025-01-01 00:00:00+00', NULL),
    ('DINING_PLUS',  'gas',     1.00, '2025-01-01 00:00:00+00', NULL),
    ('DINING_PLUS',  'other',   1.00, '2025-01-01 00:00:00+00', NULL),
    ('GROCERY_PLUS', 'dining',  1.00, '2025-01-01 00:00:00+00', NULL),
    ('GROCERY_PLUS', 'grocery', 3.00, '2025-01-01 00:00:00+00', NULL),
    ('GROCERY_PLUS', 'travel',  1.00, '2025-01-01 00:00:00+00', NULL),
    ('GROCERY_PLUS', 'gas',     2.00, '2025-01-01 00:00:00+00', NULL),
    ('GROCERY_PLUS', 'other',   1.00, '2025-01-01 00:00:00+00', NULL),
    ('EVERYDAY',     'dining',  1.50, '2025-01-01 00:00:00+00', NULL),
    ('EVERYDAY',     'grocery', 1.50, '2025-01-01 00:00:00+00', NULL),
    ('EVERYDAY',     'travel',  1.50, '2025-01-01 00:00:00+00', NULL),
    ('EVERYDAY',     'gas',     1.50, '2025-01-01 00:00:00+00', NULL),
    ('EVERYDAY',     'other',   1.50, '2025-01-01 00:00:00+00', NULL)
) AS r (code, category_code, points, valid_from, valid_to)
JOIN rewards.card_product AS p ON p.code = r.code
ORDER BY r.code, r.category_code, r.valid_from
ON CONFLICT DO NOTHING;
