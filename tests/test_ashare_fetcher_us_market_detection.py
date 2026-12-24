# -*- coding: utf-8 -*-
"""A-share-only fetchers must reuse the canonical US-market detector.

Issue #273 added ``us_index_mapping`` and asked providers to stop copying the
US ticker regex. Tushare/Efinance/Pytdx/Baostock kept the old copy, so index
aliases such as ``NASDAQ`` and ``^GSPC`` were not rejected as US-market codes.

Fix: import ``_is_us_market`` from ``data_provider.base`` instead of
reimplementing ``^[A-Z]{1,5}(\\.[A-Z])?$``.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from data_provider.baostock_fetcher import _is_us_code as baostock_is_us_code
from data_provider.base import _is_us_market
from data_provider.efinance_fetcher import _is_us_code as efinance_is_us_code
from data_provider.pytdx_fetcher import _is_us_code as pytdx_is_us_code
from data_provider.tushare_fetcher import _is_us_code as tushare_is_us_code


ROOT = Path(__file__).resolve().parent.parent
DATA_PROVIDER = ROOT / "data_provider"
COPIED_US_TICKER_REGEX = r"^[A-Z]{1,5}(\.[A-Z])?$"
A_SHARE_ONLY_FETCHERS = {
    "tushare_fetcher.py": tushare_is_us_code,
    "efinance_fetcher.py": efinance_is_us_code,
    "pytdx_fetcher.py": pytdx_is_us_code,
    "baostock_fetcher.py": baostock_is_us_code,
}
US_MARKET_CODES = (
    "AAPL",
    "BRK.B",
    "SPX",
    "DJI",
    "NASDAQ",
    "^GSPC",
    "GSPC",
    "DJIA",
)
NON_US_CODES = (
    "600519",
    "000001",
    "HK00700",
    "00700",
)


def test_ashare_fetchers_do_not_copy_us_ticker_regex() -> None:
    offenders = []
    for filename in A_SHARE_ONLY_FETCHERS:
        source = (DATA_PROVIDER / filename).read_text(encoding="utf-8")
        if COPIED_US_TICKER_REGEX in source:
            offenders.append(filename)
    assert offenders == [], (
        "A-share fetchers must not copy the US ticker regex "
        f"{COPIED_US_TICKER_REGEX!r}; import `_is_us_market` from "
        f"`data_provider.base` instead. Offenders: {offenders}"
    )


@pytest.mark.parametrize("code", US_MARKET_CODES + NON_US_CODES)
@pytest.mark.parametrize("filename,detector", sorted(A_SHARE_ONLY_FETCHERS.items()))
def test_ashare_fetcher_us_detection_matches_canonical_helper(
    filename: str, detector, code: str
) -> None:
    assert detector(code) is _is_us_market(code), (
        f"{filename}::_is_us_code({code!r}) disagrees with "
        "data_provider.base._is_us_market; reuse the canonical helper"
    )
