"""
Shows how to use Adanos Market Sentiment API data as an event calendar.

Set ADANOS_API_KEY to fetch live Reddit stock sentiment. Without a key, this
example uses sample sentiment and price data so it can run offline. Set
ADANOS_PLOT=1 to render the matplotlib chart.
"""

#
# Copyright 2016-2020 Cuemacro - https://www.cuemacro.com / @cuemacro
#
# Licensed under the Apache License, Version 2.0 (the "License"); you may not
# use this file except in compliance with the License. You may obtain a copy of
# the License at http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software distributed
# under the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR
# CONDITIONS OF ANY KIND, either express or implied.
#
# See the License for the specific language governing permissions and
# limitations under the License.
#

import json
import os
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pandas

from finmarketpy.economics import EventStudy

__author__ = 'saeedamen'  # Saeed Amen

ADANOS_API_KEY_ENV = "ADANOS_API_KEY"
ADANOS_PLOT_ENV = "ADANOS_PLOT"
ADANOS_BASE_URL = "https://api.adanos.org/reddit/stocks/v1"

SAMPLE_TRENDING = [
    {
        "ticker": "TSLA",
        "company_name": "Tesla, Inc.",
        "buzz_score": 82.4,
        "trend": "rising",
        "mentions": 342,
        "sentiment_score": 0.22,
        "bullish_pct": 48,
        "bearish_pct": 19,
        "trend_history": [24.0, 28.5, 35.0, 41.5, 55.0, 68.0, 82.4],
    },
    {
        "ticker": "NVDA",
        "company_name": "NVIDIA Corporation",
        "buzz_score": 66.8,
        "trend": "stable",
        "mentions": 214,
        "sentiment_score": 0.31,
        "bullish_pct": 54,
        "bearish_pct": 16,
        "trend_history": [52.0, 58.5, 62.0, 65.2, 63.4, 64.0, 66.8],
    },
]

SAMPLE_STOCK_SENTIMENT = {
    "ticker": "TSLA",
    "company_name": "Tesla, Inc.",
    "found": True,
    "buzz_score": 82.4,
    "mentions": 342,
    "sentiment_score": 0.22,
    "trend": "rising",
    "daily_trend": [
        {"date": "2025-03-17", "mentions": 18, "sentiment_score": 0.06, "buzz_score": 24.0},
        {"date": "2025-03-18", "mentions": 24, "sentiment_score": 0.11, "buzz_score": 28.5},
        {"date": "2025-03-19", "mentions": 31, "sentiment_score": 0.14, "buzz_score": 35.0},
        {"date": "2025-03-20", "mentions": 43, "sentiment_score": 0.18, "buzz_score": 41.5},
        {"date": "2025-03-21", "mentions": 74, "sentiment_score": 0.24, "buzz_score": 55.0},
        {"date": "2025-03-24", "mentions": 96, "sentiment_score": 0.27, "buzz_score": 68.0},
        {"date": "2025-03-25", "mentions": 112, "sentiment_score": 0.31, "buzz_score": 82.4},
    ],
}


def _get_json(path, api_key, base_url=ADANOS_BASE_URL, params=None, timeout=10):
    url = base_url.rstrip("/") + path
    if params:
        url = url + "?" + urlencode(params)

    request = Request(url, headers={"X-API-Key": api_key})

    with urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def _date_window_params(days, extra_params=None):
    period_to = datetime.now(timezone.utc).date()
    period_from = period_to - timedelta(days=days - 1)
    params = {"from": period_from.isoformat(), "to": period_to.isoformat()}

    if extra_params:
        params.update(extra_params)

    return params


def _sample_stock_sentiment(ticker):
    sample = SAMPLE_STOCK_SENTIMENT.copy()
    sample["ticker"] = ticker
    return sample


def fetch_adanos_trending(api_key=None, days=7, limit=5, base_url=ADANOS_BASE_URL):
    """Fetch trending Reddit stocks from Adanos, or return sample data offline."""
    api_key = api_key or os.environ.get(ADANOS_API_KEY_ENV)
    if not api_key:
        return SAMPLE_TRENDING, "sample"

    try:
        payload = _get_json(
            "/trending",
            api_key,
            base_url=base_url,
            params=_date_window_params(days, {"limit": limit}),
        )
    except (HTTPError, URLError, TimeoutError, ValueError):
        return SAMPLE_TRENDING, "sample"

    if not isinstance(payload, list) or not payload:
        return SAMPLE_TRENDING, "sample"

    return payload, "adanos"


def fetch_adanos_stock_sentiment(ticker, api_key=None, days=30, base_url=ADANOS_BASE_URL):
    """Fetch per-ticker sentiment history from Adanos, or return sample data."""
    api_key = api_key or os.environ.get(ADANOS_API_KEY_ENV)
    if not api_key:
        return _sample_stock_sentiment(ticker), "sample"

    try:
        payload = _get_json(
            "/stock/" + ticker,
            api_key,
            base_url=base_url,
            params=_date_window_params(days),
        )
    except (HTTPError, URLError, TimeoutError, ValueError):
        return _sample_stock_sentiment(ticker), "sample"

    if not isinstance(payload, dict) or not payload.get("daily_trend"):
        return _sample_stock_sentiment(ticker), "sample"

    return payload, "adanos"


def trending_to_frame(trending):
    """Convert Adanos trending payload into a compact pandas DataFrame."""
    rows = []

    for row in trending:
        rows.append({
            "ticker": row.get("ticker"),
            "company_name": row.get("company_name"),
            "buzz_score": row.get("buzz_score"),
            "trend": row.get("trend"),
            "mentions": row.get("mentions"),
            "sentiment_score": row.get("sentiment_score"),
            "bullish_pct": row.get("bullish_pct"),
            "bearish_pct": row.get("bearish_pct"),
        })

    return pandas.DataFrame(rows)


def build_event_dates(stock_sentiment, top_n=3, min_buzz_score=40.0):
    """Pick the highest-buzz Adanos daily sentiment dates for event study."""
    daily_trend = stock_sentiment.get("daily_trend") or []
    frame = pandas.DataFrame(daily_trend)

    if frame.empty or "date" not in frame or "buzz_score" not in frame:
        return pandas.DataFrame()

    frame["date"] = pandas.to_datetime(frame["date"])
    frame["buzz_score"] = pandas.to_numeric(frame["buzz_score"], errors="coerce")
    frame = frame.dropna(subset=["date", "buzz_score"])
    frame = frame[frame["buzz_score"] >= min_buzz_score]
    frame = frame.sort_values("buzz_score", ascending=False).head(top_n)
    frame = frame.sort_values("date")

    return pandas.DataFrame(index=frame["date"])


def build_sample_price_frame(ticker, event_dates):
    """Create a small deterministic daily price series around the event dates."""
    if event_dates.empty:
        end_date = pandas.Timestamp("2025-03-31")
        event_date_set = set()
    else:
        end_date = event_dates.index.max() + timedelta(days=7)
        event_date_set = set(event_dates.index.normalize())

    index = pandas.bdate_range(end=end_date, periods=45)
    close = 100.0
    prices = []

    for i, date in enumerate(index):
        daily_return = ((i % 7) - 3) * 0.001
        if date.normalize() in event_date_set:
            daily_return = daily_return + 0.012
        close = close * (1 + daily_return)
        prices.append(close)

    return pandas.DataFrame(index=index, data={ticker + ".close": prices})


def run_event_study(price_frame, event_dates, day_window=5):
    """Run a simple finmarketpy EventStudy around Adanos event dates."""
    returns = price_frame.pct_change()

    event_study = EventStudy()
    return event_study.get_daily_moves_over_custom_event(
        returns,
        event_dates,
        day_start=day_window,
        days=day_window,
    )


def run_example(api_key=None, plot=False):
    trending, trending_source = fetch_adanos_trending(api_key=api_key)
    trending_frame = trending_to_frame(trending)
    print(trending_frame)

    ticker = trending_frame.iloc[0]["ticker"]
    sentiment, sentiment_source = fetch_adanos_stock_sentiment(ticker, api_key=api_key)
    event_dates = build_event_dates(sentiment)
    prices = build_sample_price_frame(ticker, event_dates)
    event_moves = run_event_study(prices, event_dates)
    event_moves["Avg"] = event_moves.mean(axis=1)

    print("Trending source:", trending_source)
    print("Sentiment source:", sentiment_source)
    print(event_moves)

    if not plot:
        return event_moves

    try:
        from chartpy import Chart, Style

        style = Style()
        style.title = ticker + " moves around high Adanos Reddit buzz days"
        style.source = "Adanos Market Sentiment API"
        style.file_output = "adanos-market-sentiment-event-study.png"
        style.scale_factor = 3

        Chart(engine="matplotlib").plot(event_moves * 100, style=style)
    except ImportError:
        pass

    return event_moves


# Choose run_example = 0 for everything
# run_example = 1 - use Adanos Reddit stock buzz days in a simple event study
run_example_flag = 0

if __name__ == "__main__" and (run_example_flag == 1 or run_example_flag == 0):
    run_example(plot=os.environ.get(ADANOS_PLOT_ENV) == "1")
