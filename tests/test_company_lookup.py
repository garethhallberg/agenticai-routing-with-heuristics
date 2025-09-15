import types
import os
import pytest

import company_lookup as cl


def test_fast_ticker_mapping_known_company():
    assert cl.get_company_ticker("Apple") == "AAPL"
    assert cl.get_company_ticker("Microsoft") == "MSFT"


def test_variation_mapping_ticker_aliases(monkeypatch):
    # Ensure no network paths interfere
    monkeypatch.setattr(cl, "get_company_ticker_alpha_vantage", lambda name: None)
    monkeypatch.setattr(cl, "get_company_ticker_sec_api", lambda name: None)
    monkeypatch.setattr(cl, "yahoo_search_symbol", lambda name: None)
    monkeypatch.setattr(cl, "get_company_ticker_yfinance", lambda name: None)

    assert cl.get_company_ticker("J&J") == "JNJ"


def test_fast_sector_mapping_known_company():
    assert cl.get_company_sector("Tesla") == "Consumer Discretionary"
    assert cl.get_company_sector("ExxonMobil") == "Energy"


def test_variation_mapping_sector_aliases():
    assert cl.get_company_sector("P&G") == "Consumer Defensive"


def test_unknown_company_returns_none_without_api(monkeypatch):
    # Prevent any network/API fallbacks from triggering
    monkeypatch.setattr(cl, "get_company_ticker_alpha_vantage", lambda name: None)
    monkeypatch.setattr(cl, "get_company_ticker_sec_api", lambda name: None)
    monkeypatch.setattr(cl, "yahoo_search_symbol", lambda name: None)
    monkeypatch.setattr(cl, "get_company_ticker_yfinance", lambda name: None)

    assert cl.get_company_ticker("TotallyUnknownCoXYZ") is None


def test_unknown_company_sector_returns_unknown_without_api(monkeypatch):
    monkeypatch.setattr(cl, "get_company_sector_yahoo", lambda name: "Unknown")
    monkeypatch.setattr(cl, "get_company_sector_yfinance", lambda name: "Unknown")
    monkeypatch.setattr(cl, "get_company_sector_sec_api", lambda name: "Unknown")

    assert cl.get_company_sector("TotallyUnknownCoXYZ") == "Unknown"


