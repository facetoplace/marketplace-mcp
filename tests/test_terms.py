from marketplace_mcp import terms


def test_title_has_months_matches_russian_and_english():
    assert terms.title_has_months("Spotify Premium 12 месяцев", 12)
    assert terms.title_has_months("Spotify 1 год", 12)
    assert terms.title_has_months("Spotify 12 MONTHS", 12)
    assert terms.title_has_months("Spotify Premium 1 месяц", 1)
    assert terms.title_has_months("Spotify полгода", 6)
    assert terms.title_has_months("Spotify 3 месяца", 3)


def test_title_has_months_avoids_false_positives():
    # «1 мес» не должно ловить «11 месяцев»
    assert not terms.title_has_months("Spotify 11 месяцев", 1)
    assert not terms.title_has_months("Spotify Premium", 12)
    assert not terms.title_has_months(None, 12)
    assert not terms.title_has_months("Spotify 12 месяцев", None)


def test_months_key_rejects_fractional():
    assert terms.months_key(12) == 12
    assert terms.months_key(12.0) == 12
    assert terms.months_key(None) is None
    assert terms.months_key(1.5) is None


def test_sort_offers_by_price_both_directions():
    class O:
        def __init__(self, price):
            self.price_rub = price

    cheap = O(10.0)
    mid = O(100.0)
    none = O(None)
    assert terms.sort_offers([mid, none, cheap]) == [cheap, mid, none]
    assert terms.sort_offers([cheap, mid, none], sort="price_desc") == [mid, cheap, none]


def test_title_has_months_no_false_hit_on_mes_stem():
    # «мес» без окончания не должно ловить «место/места/мессенджер»
    assert terms.title_has_months("Spotify 1 место в семье", 1) is False
    assert terms.title_has_months("Spotify 3 места", 3) is False
    assert terms.title_has_months("Spotify 1 мес.", 1) is True


def test_title_has_months_year_forms_and_polgoda():
    assert terms.title_has_months("Spotify 1 год", 12) is True
    assert terms.title_has_months("Spotify годовая подписка", 12) is True
    assert terms.title_has_months("Spotify 2 года", 24) is True
    # «полгода» = 6 месяцев, не 12
    assert terms.title_has_months("Spotify полгода", 12) is False
    assert terms.title_has_months("Spotify полгода", 6) is True
