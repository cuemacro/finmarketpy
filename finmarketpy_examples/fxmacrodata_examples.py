__author__ = 'saeedamen'  # Saeed Amen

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

"""
Shows how to use FXMacroData through findatapy to fetch FX spot rates.

This example expects a findatapy version that includes the FXMacroData
DataVendor.  Set FXMACRODATA_API_KEY in your environment for protected
history windows.
"""

import os

from chartpy import Chart, Style
from findatapy.market import Market, MarketDataGenerator, MarketDataRequest
from findatapy.timeseries import Calculations
from findatapy.util.loggermanager import LoggerManager


logger = LoggerManager().getLogger(__name__)
chart = Chart(engine="matplotlib")
market = Market(market_data_generator=MarketDataGenerator())
calc = Calculations()

# Choose run_example = 0 for everything
# run_example = 1 - download FX spot rates from FXMacroData
# run_example = 2 - plot daily returns for FXMacroData spot rates

run_example = 0

fxmacrodata_api_key = os.environ.get("FXMACRODATA_API_KEY")


###### fetch FX spot rates from FXMacroData
if run_example == 1 or run_example == 0:
    md_request = MarketDataRequest(
        start_date="01 Jan 2025",
        finish_date="31 Dec 2025",
        data_source="fxmacrodata",
        category="fx",
        tickers=["EURUSD", "GBPUSD", "AUDUSD"],
        fields=["close"],
        cache_algo="internet_load_return",
        fxmacrodata_api_key=fxmacrodata_api_key)

    df = market.fetch_market(md_request)

    logger.info(df.tail())


###### plot daily FX returns from FXMacroData spot rates
if run_example == 2 or run_example == 0:
    md_request = MarketDataRequest(
        start_date="01 Jan 2025",
        finish_date="31 Dec 2025",
        data_source="fxmacrodata",
        category="fx",
        tickers=["EURUSD", "GBPUSD", "AUDUSD"],
        fields=["close"],
        cache_algo="internet_load_return",
        fxmacrodata_api_key=fxmacrodata_api_key)

    df = market.fetch_market(md_request)
    returns = calc.calculate_returns(df)

    style = Style()
    style.title = "FXMacroData daily FX spot returns"
    style.scale_factor = 3
    style.file_output = "fxmacrodata-fx-returns.png"
    style.source = "FXMacroData"

    chart.plot(returns, style=style)
