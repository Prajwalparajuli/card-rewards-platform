from crp.merchants import generate_merchants


def test_same_seed_gives_same_merchants():
    first = generate_merchants(seed=42, count=100)
    second = generate_merchants(seed=42, count=100)
    assert first == second


def test_different_seed_gives_different_merchants():
    first = generate_merchants(seed=42, count=100)
    second = generate_merchants(seed=43, count=100)
    assert first != second


def test_merchant_codes_are_unique():
    merchants = generate_merchants(seed=42, count=2000)
    merchant_codes = {merchant.merchant_code for merchant in merchants}
    assert len(merchant_codes) == 2000


def test_first_merchant_matches_known_result():
    merchant = generate_merchants(seed=42, count=1)[0]
    assert merchant.merchant_code == "M000001"
    assert merchant.name == "Smith Burgers"
    assert merchant.mcc == "5814"
