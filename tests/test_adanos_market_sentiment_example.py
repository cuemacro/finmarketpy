import pandas as pd

from finmarketpy_examples import adanos_market_sentiment_example as example


def test_fetch_adanos_trending_without_api_key_uses_sample_data(monkeypatch):
    monkeypatch.delenv(example.ADANOS_API_KEY_ENV, raising=False)

    payload, source = example.fetch_adanos_trending()

    assert source == "sample"
    assert payload[0]["ticker"] == "TSLA"


def test_fetch_adanos_trending_falls_back_on_empty_live_payload(monkeypatch):
    monkeypatch.setattr(example, "_get_json", lambda *args, **kwargs: [])

    payload, source = example.fetch_adanos_trending(api_key="key")

    assert source == "sample"
    assert payload == example.SAMPLE_TRENDING


def test_date_window_params_uses_explicit_utc_dates():
    params = example._date_window_params(3, {"limit": 2})

    period_from = pd.Timestamp(params["from"])
    period_to = pd.Timestamp(params["to"])

    assert (period_to - period_from).days == 2
    assert params["limit"] == 2


def test_build_event_dates_filters_and_orders_high_buzz_days():
    event_dates = example.build_event_dates(
        example.SAMPLE_STOCK_SENTIMENT,
        top_n=2,
        min_buzz_score=60.0,
    )

    assert list(event_dates.index) == [
        pd.Timestamp("2025-03-24"),
        pd.Timestamp("2025-03-25"),
    ]


def test_run_event_study_with_sample_prices():
    event_dates = example.build_event_dates(example.SAMPLE_STOCK_SENTIMENT)
    prices = example.build_sample_price_frame("TSLA", event_dates)

    event_moves = example.run_event_study(prices, event_dates, day_window=3)

    assert "2025-03-21 00:00:00" in [str(column) for column in event_moves.columns]
    assert event_moves.index.min() == -3
    assert event_moves.index.max() == 2
