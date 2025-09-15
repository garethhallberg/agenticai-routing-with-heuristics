import asyncio
import types
import pytest

import routing_pattern as rp


def test_parse_companies_from_decomposition():
    text = (
        "Apple → Alex_Tech_Analyst, Ford → Charlie_Consumer_Discretionary_Analyst, "
        "ExxonMobil → Beatrice_Energy_Analyst"
    )
    companies = rp.parse_companies_from_decomposition(text)
    assert companies == ["Apple", "Ford", "ExxonMobil"]


def test_build_enhanced_decomposition(monkeypatch):
    def fake_sector(name):
        return {
            "Apple": "Technology",
            "Ford": "Consumer Discretionary",
        }[name]

    def fake_analyst(sector):
        return {
            "Technology": "Alex_Tech_Analyst",
            "Consumer Discretionary": "Charlie_Consumer_Discretionary_Analyst",
        }[sector]

    monkeypatch.setattr(rp, "get_company_sector", fake_sector)
    monkeypatch.setattr(rp, "get_sector_analyst", fake_analyst)

    enhanced_text, lines = rp.build_enhanced_decomposition(["Apple", "Ford"])
    assert enhanced_text == (
        "Apple → Alex_Tech_Analyst, Ford → Charlie_Consumer_Discretionary_Analyst"
    )
    assert "📊 Apple: Technology → Alex_Tech_Analyst" in lines[0]
    assert "📊 Ford: Consumer Discretionary → Charlie_Consumer_Discretionary_Analyst" in lines[1]


def test_categorize_companies():
    enhanced = (
        "Apple → Alex_Tech_Analyst, Ford → Charlie_Consumer_Discretionary_Analyst, "
        "ExxonMobil → Beatrice_Energy_Analyst, Pfizer → Edward_Healthcare_Analyst, "
        "JPMorgan → Diana_Financials_Analyst, Acme → Fiona_General_Equity_Analyst"
    )
    cats = rp.categorize_companies(enhanced)
    assert cats["tech"] == ["Apple"]
    assert cats["energy"] == ["ExxonMobil"]
    assert cats["consumer_discretionary"] == ["Ford"]
    assert cats["financials"] == ["JPMorgan"]
    assert cats["healthcare"] == ["Pfizer"]
    assert cats["general"] == ["Acme"]


def test_assemble_final_report():
    sections = ["## A", "## B", "## C"]
    out = rp.assemble_final_report(sections)
    assert out.count("\n\n---\n\n") == 2
    assert out.startswith("## A") and out.endswith("## C")


def test_write_analysis_markdown(tmp_path):
    path = rp.write_analysis_markdown("Hello World", output_dir=str(tmp_path))
    assert path.endswith(".md")
    with open(path, "r", encoding="utf-8") as f:
        data = f.read()
    assert "# Comprehensive Analysis Report" in data
    assert "Hello World" in data


def test_run_specialist_analyses(monkeypatch):
    async def fake_run(agent, query):
        return types.SimpleNamespace(final_output=f"{getattr(agent, 'name', 'agent')} OK")

    monkeypatch.setattr(rp.Runner, "run", fake_run)

    cats = {
        "tech": ["Apple"],
        "energy": ["ExxonMobil"],
        "consumer_discretionary": [],
        "financials": [],
        "healthcare": [],
        "general": ["Acme"]
    }

    sections = asyncio.run(rp.run_specialist_analyses(cats))
    assert len(sections) == 3
    assert sections[0].startswith("## Technology Sector Analysis")
    assert sections[1].startswith("## Energy Sector Analysis")
    assert sections[2].startswith("## General Equity Analysis")


def test_maybe_generate_sector_comparison(monkeypatch):
    async def fake_run(agent, query):
        return types.SimpleNamespace(final_output="comparison")

    monkeypatch.setattr(rp.Runner, "run", fake_run)

    # Single section: no comparison
    assert asyncio.run(rp.maybe_generate_sector_comparison(["only one"])) is None

    # Multiple sections: should produce comparison section
    out = asyncio.run(rp.maybe_generate_sector_comparison(["A", "B"])) 
    assert isinstance(out, str)
    assert out.startswith("## Investment Guidance & Sector Comparison")


