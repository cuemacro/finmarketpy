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

import pandas as pd

from finmarketpy.economics.eventstudy import EventsFactory


def test_get_all_economic_events_date_time_builds_a_populated_frame():
    # Previously this method called DataFrame.append (removed in pandas 2.0)
    # and never assigned the result, so it always returned an empty frame.
    factory = EventsFactory.__new__(EventsFactory)  # skip __init__/data load
    factory.get_all_economic_events = lambda: ["USD-NFP", "EUR-CPI"]
    factory.get_economic_event_date_time = lambda name: (
        [pd.Timestamp("2020-01-03 13:30"), pd.Timestamp("2020-02-07 13:30")]
        if name == "USD-NFP" else [pd.Timestamp("2020-01-17 10:00")])

    df = factory.get_all_economic_events_date_time()

    assert list(df.columns) == ["event-name", "release-date-time-full"]
    assert len(df) == 3
    assert set(df["event-name"]) == {"USD-NFP", "EUR-CPI"}
    assert df["release-date-time-full"].iloc[0] == pd.Timestamp("2020-01-03 13:30")


def test_get_all_economic_events_date_time_handles_no_events():
    factory = EventsFactory.__new__(EventsFactory)
    factory.get_all_economic_events = lambda: []
    factory.get_economic_event_date_time = lambda name: []

    df = factory.get_all_economic_events_date_time()

    assert list(df.columns) == ["event-name", "release-date-time-full"]
    assert len(df) == 0
