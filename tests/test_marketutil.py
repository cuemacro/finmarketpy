__author__ = 'saeedamen'  # Saeed Amen

#
# Copyright 2016-2020 Cuemacro - https://www.cuemacro.com / @cuemacro
#
# Licensed under the Apache License, Version 2.0 (the "License"); you may not use this file except in compliance with the
# License. You may obtain a copy of the License at http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#
# See the License for the specific language governing permissions and limitations under the License.
#

import datetime

import pandas as pd
import pytest

from finmarketpy.util.marketutil import MarketUtil

market_util = MarketUtil()


def test_parse_date_passes_through_non_strings():
    ts = pd.Timestamp("2005-06-01 01:33")
    assert market_util.parse_date(ts) == ts

    d = datetime.datetime(2010, 1, 2, 3, 4)
    assert market_util.parse_date(d) == pd.Timestamp(d)

    assert market_util.parse_date(datetime.date(2019, 12, 31)) == pd.Timestamp(
        "2019-12-31")


@pytest.mark.parametrize("text, fmt", [
    ("Jun 1 2005 01:33", "%b %d %Y %H:%M"),
    ("1 Jun 2005 01:33", "%d %b %Y %H:%M"),
    ("Jun 1 2005", "%b %d %Y"),
    ("1 Jun 2005", "%d %b %Y"),
])
def test_parse_date_accepts_the_documented_string_formats(text, fmt):
    expected = pd.Timestamp(datetime.datetime.strptime(text, fmt))
    assert market_util.parse_date(text) == expected


def test_parse_date_returns_a_timestamp():
    assert isinstance(market_util.parse_date("1 Jun 2005"), pd.Timestamp)
    assert isinstance(market_util.parse_date("year"), pd.Timestamp)


def test_parse_date_midnight_is_start_of_today_utc():
    result = market_util.parse_date("midnight")
    today = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None).date()

    assert result == pd.Timestamp(datetime.datetime(today.year, today.month,
                                                    today.day, 0, 0, 0))


@pytest.mark.parametrize("keyword, days", [
    ("decade", 365 * 10),
    ("year", 365),
    ("month", 30),
    ("week", 7),
    ("day", 1),
])
def test_parse_date_relative_keywords_subtract_the_right_offset(keyword, days):
    # parse_date anchors on "now", so compare the gap between two keywords
    # rather than an absolute value (avoids a clock race across the call).
    now = market_util.parse_date("midnight") + pd.Timedelta(
        hours=datetime.datetime.now(datetime.timezone.utc).hour)
    result = market_util.parse_date(keyword)
    ref = market_util.parse_date("day")

    # result should sit (days - 1) further back than the "day" keyword,
    # within a small tolerance for the clock advancing between the two calls.
    gap = (ref - result).total_seconds()
    assert abs(gap - (days - 1) * 86400) < 5


def test_parse_date_hour_keyword():
    before = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    result = market_util.parse_date("hour")
    after = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)

    assert pd.Timestamp(before - datetime.timedelta(hours=1)) <= result
    assert result <= pd.Timestamp(after - datetime.timedelta(hours=1))
