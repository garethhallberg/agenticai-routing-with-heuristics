import pytest

from analysts import get_sector_analyst, _normalize_sector_name


def test_normalize_sector_name_synonyms():
    assert _normalize_sector_name("Financial Services") == "Financials"
    assert _normalize_sector_name("Basic Materials") == "Materials"
    assert _normalize_sector_name("Consumer Defensive") == "Consumer Defensive"


def test_get_sector_analyst_mappings():
    assert get_sector_analyst("Technology") == "Alex_Tech_Analyst"
    assert get_sector_analyst("Information Technology") == "Alex_Tech_Analyst"
    assert get_sector_analyst("Energy") == "Beatrice_Energy_Analyst"
    assert get_sector_analyst("Consumer Discretionary") == "Charlie_Consumer_Discretionary_Analyst"
    assert get_sector_analyst("Financial Services") == "Diana_Financials_Analyst"
    assert get_sector_analyst("Healthcare") == "Edward_Healthcare_Analyst"

    # New direct mappings
    assert get_sector_analyst("Communication Services") == "Grace_Communication_Services_Analyst"
    assert get_sector_analyst("Consumer Defensive") == "Hannah_Consumer_Defensive_Analyst"
    assert get_sector_analyst("Materials") == "Ian_Materials_Analyst"
    assert get_sector_analyst("Industrials") == "Julia_Industrials_Analyst"
    assert get_sector_analyst("Utilities") == "Kevin_Utilities_Analyst"
    assert get_sector_analyst("Real Estate") == "Laura_Real_Estate_Analyst"

    # Generalist fallback
    assert get_sector_analyst("Unknown") == "Fiona_General_Equity_Analyst"


