from marketplace_mcp import compare
from marketplace_mcp.compare import Offer


def _o(platform, id_, price, volume=10, rating=None):
    return Offer(platform=platform, id=id_, title=f"t{id_}", price_rub=price,
                 seller="s", volume=volume, funpay_rating=rating, url="u")


def test_cheapest_with_volume_ranks_first():
    offers = [_o("funpay", 1, 500, volume=5, rating=5),
              _o("funpay", 2, 100, volume=500, rating=5),
              _o("plati", 3, 900, volume=1)]
    ranked = compare.rank(offers)
    assert ranked[0].id == 2
    assert ranked[0].score >= ranked[-1].score


def test_offers_without_price_are_excluded():
    offers = [_o("plati", 1, None), _o("plati", 2, 0), _o("plati", 3, 50)]
    assert [o.id for o in compare.rank(offers)] == [3]


def test_empty_input_returns_empty():
    assert compare.rank([]) == []


def test_single_price_gives_full_price_score():
    ranked = compare.rank([_o("plati", 1, 70, volume=3)])
    assert ranked[0].score == round(compare.PRICE_WEIGHT * 1.0 + compare.TRUST_WEIGHT * 1.0, 4)


def test_funpay_rating_scales_trust_but_plati_rating_is_ignored():
    low = _o("funpay", 1, 100, volume=100, rating=1)
    high = _o("funpay", 2, 100, volume=100, rating=5)
    ranked = compare.rank([low, high])
    assert ranked[0].id == 2
    # plati: rating не участвует, отличается только объём
    p1 = _o("plati", 3, 100, volume=100, rating=None)
    assert compare.rank([p1])[0].score > 0


def test_duplicates_removed_by_platform_and_id():
    offers = [_o("funpay", 1, 100), _o("funpay", 1, 100), _o("plati", 1, 100)]
    assert len(compare.rank(offers)) == 2


def test_price_outlier_does_not_compress_other_scores():
    # один дорогой выброс не должен сжимать баллы дешёвых предложений в узкий диапазон
    offers = [_o("plati", 1, 10, volume=1), _o("plati", 2, 20, volume=1),
              _o("plati", 3, 30, volume=1), _o("plati", 4, 1_000_000, volume=1)]
    by_id = {o.id: o.score for o in compare.rank(offers)}
    assert by_id[1] > by_id[2] > by_id[3] > by_id[4]
    assert by_id[2] - by_id[3] > 0.2


def test_equal_prices_get_equal_price_score():
    offers = [_o("plati", 1, 50, volume=1), _o("funpay", 2, 50, volume=1, rating=5)]
    ranked = {o.id: o.score for o in compare.rank(offers)}
    assert ranked[1] == ranked[2]


def test_limit_is_respected():
    offers = [_o("plati", i, 10 + i) for i in range(20)]
    assert len(compare.rank(offers, limit=5)) == 5


def _t(platform, id_, price, title):
    return Offer(platform=platform, id=id_, title=title, price_rub=price,
                 seller="s", volume=1, funpay_rating=None, url="u")


def test_is_noise_flags_promotion_services():
    assert compare.is_noise("Spotify накрутка прослушиваний 1000") is True
    assert compare.is_noise("Накрутка подписчиков Instagram") is True
    assert compare.is_noise("Spotify Premium 12 месяцев") is False
    assert compare.is_noise(None) is False


def test_rank_excludes_noise_and_filters_months():
    offers = [
        _t("funpay", 1, 10.0, "Spotify прослушивания (накрутка)"),
        _t("funpay", 2, 100.0, "Spotify Premium 1 месяц"),
        _t("funpay", 3, 1500.0, "Spotify Premium 12 месяцев"),
    ]
    assert [o.id for o in compare.rank(offers, exclude_noise=True)] == [2, 3]
    assert [o.id for o in compare.rank(offers, exclude_noise=True, months=12)] == [3]
    assert [o.id for o in compare.rank(offers)] == [1, 2, 3]  # без флагов ничего не теряем


def test_is_noise_flags_articles_and_save_services():
    assert compare.is_noise("Советы для популярности в Spotify") is True
    assert compare.is_noise("Как получить скидки на Spotify Premium: советы") is True
    assert compare.is_noise("SPOTIFY СОХРАНЕНИЯ ТРЕКА И АЛЬБОМА") is True
    # границы слова: «reviews»/«previews» не должны считаться шумом
    assert compare.is_noise("Spotify Premium reviews bonus") is False
    assert compare.is_noise("Spotify Premium 12 месяцев") is False
