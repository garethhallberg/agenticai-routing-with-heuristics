"""
Company lookup utilities for ticker and sector information.
Handles dynamic lookup with multiple API fallbacks and fast local caching.
"""

import os
import requests
import yfinance as yf
import logging
import contextlib
import io
from typing import Optional
@contextlib.contextmanager
def _quiet_external_libs():
    """Temporarily silence noisy logs/prints from yfinance/urllib3.

    This suppresses repeated HTTP 404 lines emitted by dependencies during
    fallback lookups. Our own warnings still surface as needed.
    """
    logger_names = [
        "yfinance",
        "urllib3",
        "urllib3.connectionpool",
    ]
    saved_levels = {}
    for name in logger_names:
        lg = logging.getLogger(name)
        saved_levels[name] = lg.level
        lg.setLevel(logging.CRITICAL)

    stderr_buf = io.StringIO()
    try:
        with contextlib.redirect_stderr(stderr_buf):
            yield
    finally:
        for name, level in saved_levels.items():
            logging.getLogger(name).setLevel(level)


def yahoo_search_symbol(company_name: str) -> Optional[str]:
    """Search Yahoo Finance for a company's trading symbol (no API key required).

    Prefers EQUITY results; returns the first best match symbol or None.
    """
    try:
        params = {
            "q": company_name,
            "quotesCount": 5,
            "newsCount": 0,
            "listsCount": 0,
        }
        with _quiet_external_libs():
            resp = requests.get(
                "https://query2.finance.yahoo.com/v1/finance/search",
                params=params,
                timeout=5,
            )
        if resp.status_code != 200:
            return None
        data = resp.json() or {}
        quotes = data.get("quotes", [])
        for q in quotes:
            if q.get("quoteType") == "EQUITY" and q.get("symbol"):
                return q.get("symbol")
        return quotes[0].get("symbol") if quotes else None
    except Exception:
        return None


def yahoo_get_sector(symbol: str) -> Optional[str]:
    """Retrieve sector for a given symbol using Yahoo Finance quoteSummary API."""
    try:
        params = {"modules": "assetProfile"}
        with _quiet_external_libs():
            resp = requests.get(
                f"https://query2.finance.yahoo.com/v10/finance/quoteSummary/{symbol}",
                params=params,
                timeout=5,
            )
        if resp.status_code != 200:
            return None
        payload = resp.json() or {}
        result_list = payload.get("quoteSummary", {}).get("result") if isinstance(payload, dict) else None
        if not result_list:
            return None
        first = result_list[0] if isinstance(result_list[0], dict) else None
        if not first:
            return None
        asset_profile = first.get("assetProfile")
        sector = asset_profile.get("sector") if isinstance(asset_profile, dict) else None
        return sector if isinstance(sector, str) and sector.strip() else None
    except Exception:
        return None


def get_company_ticker_yfinance(company_name):
    """
    Gets company ticker using yfinance search functionality.
    """
    try:
        # Try different search variations
        search_terms = [
            company_name,
            company_name.replace(" ", ""),
            company_name.replace("&", "and"),
            company_name.replace("Corporation", "Corp"),
            company_name.replace("Company", "Co"),
            company_name.replace("Incorporated", "Inc"),
            company_name.replace("Limited", "Ltd"),
        ]
        
        for term in search_terms:
            try:
                # Try direct ticker lookup first
                with _quiet_external_libs():
                    ticker = yf.Ticker(term)
                    info = ticker.info
                
                # Check if we got valid data with a reasonable company name
                if info and 'symbol' in info and 'longName' in info:
                    # Verify the company name matches reasonably
                    long_name = info.get('longName', '').lower()
                    short_name = info.get('shortName', '').lower()
                    search_term = term.lower()
                    
                    if (search_term in long_name or 
                        search_term in short_name or 
                        any(word in long_name for word in search_term.split() if len(word) > 2)):
                        return info['symbol']
                        
            except Exception:
                continue
                
        return None
        
    except Exception as e:
        # Only print warning for unexpected errors, not 404s
        if "404" not in str(e) and "HTTP Error" not in str(e):
            print(f"Warning: Could not get ticker for {company_name} via yfinance search: {e}")
        return None


def get_company_ticker_sec_api(company_name):
    """
    Gets company ticker using SEC API (fallback method).
    """
    try:
        api_key = os.getenv("SEC_API_KEY")
        if not api_key:
            return None
            
        # SEC API endpoint for company mapping
        url = f"https://api.sec-api.io/mapping/name/{company_name}"
        headers = {
            'Authorization': f'Bearer {api_key}'
        }
        
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data and len(data) > 0:
                return data[0].get('ticker', None)
        
        return None
        
    except Exception as e:
        # Only print warning for unexpected errors, not 404s or missing API keys
        if "404" not in str(e) and "HTTP Error" not in str(e) and "SEC_API_KEY" not in str(e):
            print(f"Warning: Could not get ticker for {company_name} via SEC API: {e}")
        return None


def get_company_ticker_alpha_vantage(company_name):
    """
    Gets company ticker using Alpha Vantage API (free tier available).
    """
    try:
        api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
        if not api_key:
            return None
            
        # Alpha Vantage symbol search endpoint
        url = f"https://www.alphavantage.co/query"
        params = {
            'function': 'SYMBOL_SEARCH',
            'keywords': company_name,
            'apikey': api_key
        }
        
        response = requests.get(url, params=params, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if 'bestMatches' in data and data['bestMatches']:
                # Return the first match
                return data['bestMatches'][0]['1. symbol']
        
        return None
        
    except Exception as e:
        # Only print warning for unexpected errors, not 404s or missing API keys
        if "404" not in str(e) and "HTTP Error" not in str(e) and "ALPHA_VANTAGE_API_KEY" not in str(e):
            print(f"Warning: Could not get ticker for {company_name} via Alpha Vantage: {e}")
        return None


def get_company_ticker(company_name):
    """
    Gets company ticker using optimized lookup: fast fallback first, then APIs.
    """
    # Normalize company name
    normalized_name = company_name.strip().replace(" Inc", "").replace(" Corp", "").replace(" Ltd", "")
    
    # STEP 1: Fast fallback lookup for well-known companies (no API calls)
    fast_fallback_mapping = {
        # Technology
        "Apple": "AAPL",
        "Microsoft": "MSFT", 
        "Google": "GOOGL",
        "IBM": "IBM",
        "Meta": "META",
        "Amazon": "AMZN",
        "Netflix": "NFLX",
        "Nvidia": "NVDA",
        "Oracle": "ORCL",
        "Salesforce": "CRM",
        "Adobe": "ADBE",
        "Intel": "INTC",
        "Cisco": "CSCO",
        
        # Energy
        "ExxonMobil": "XOM",
        "Chevron": "CVX",
        "Shell": "SHEL",
        "BP": "BP",
        "ConocoPhillips": "COP",
        "EOG Resources": "EOG",
        
        # Consumer Discretionary (Automotive)
        "Tesla": "TSLA",
        "Ford": "F",
        "Toyota": "TM",
        "General Motors": "GM",
        "GM": "GM",
        "Honda": "HMC",
        "Nissan": "NSANY",
        "BMW": "BMWYY",
        "Mercedes": "DMLRY",
        
        # Financials
        "JPMorgan": "JPM",
        "Bank of America": "BAC",
        "Wells Fargo": "WFC",
        "Goldman Sachs": "GS",
        "Morgan Stanley": "MS",
        "Citigroup": "C",
        "American Express": "AXP",
        "Visa": "V",
        "Mastercard": "MA",
        
        # Healthcare
        "Pfizer": "PFE",
        "Johnson & Johnson": "JNJ",
        "Merck": "MRK",
        "AbbVie": "ABBV",
        "Bristol Myers": "BMY",
        "Gilead": "GILD",
        "Amgen": "AMGN",
        "Moderna": "MRNA",
        
        # Communication Services
        "AT&T": "T",
        "Verizon": "VZ",
        "Comcast": "CMCSA",
        "Disney": "DIS",
        "Spotify": "SPOT",
        
        # Consumer Staples
        "Procter & Gamble": "PG",
        "Coca-Cola": "KO",
        "PepsiCo": "PEP",
        "Walmart": "WMT",
        "Costco": "COST",
        
        # Utilities
        "NextEra Energy": "NEE",
        "Duke Energy": "DUK",
        "Southern Company": "SO",
        
        # Industrials
        "Boeing": "BA",
        "Caterpillar": "CAT",
        "General Electric": "GE",
        "3M": "MMM",
        "Honeywell": "HON",
        
        # Materials
        "Dow": "DOW",
        "DuPont": "DD",
        "Freeport-McMoRan": "FCX",
    }
    
    # Check fast fallback first (instant lookup)
    ticker = fast_fallback_mapping.get(normalized_name, None)
    if ticker:
        return ticker
    
    # STEP 2: API lookups for unknown companies (slower)
    # Try Alpha Vantage first (if API key available)
    ticker = get_company_ticker_alpha_vantage(normalized_name)
    
    if not ticker:
        # Try SEC API (if API key available)
        ticker = get_company_ticker_sec_api(normalized_name)
    
    if not ticker:
        # Try Yahoo Finance symbol search (no API key)
        ticker = yahoo_search_symbol(normalized_name)

    if not ticker:
        # Try yfinance search
        ticker = get_company_ticker_yfinance(normalized_name)
        print(f"yfinance Ticker for {normalized_name} via yfinance: {ticker}")
    
    # STEP 3: Final fallback (should rarely be needed now)
    if not ticker:
        # Handle common variations
        variation_mapping = {
            "J&J": "JNJ",
            "JPM": "JPM",
            "BofA": "BAC",
            "Wells": "WFC",
            "Goldman": "GS",
            "P&G": "PG",
            "Coke": "KO",
            "Pepsi": "PEP",
        }
        ticker = variation_mapping.get(normalized_name, None)
    
    return ticker


def get_company_sector_yfinance(company_name):
    """
    Gets company sector using yfinance (Yahoo Finance) API.
    """
    try:
        ticker = get_company_ticker(company_name)
        if not ticker:
            return "Unknown"
        
        # Get company info from Yahoo Finance
        with _quiet_external_libs():
            stock = yf.Ticker(ticker)
            info = stock.info
        
        # Check if we got valid data
        if not info or len(info) < 5:  # yfinance returns minimal data if ticker not found
            return "Unknown"
        
        # Extract sector information
        sector = info.get('sector', 'Unknown')
        return sector if sector and sector != 'Unknown' else "Unknown"
        
    except Exception as e:
        # Only print warning for unexpected errors, not 404s
        if "404" not in str(e) and "HTTP Error" not in str(e):
            print(f"Warning: Could not get sector for {company_name} via yfinance: {e}")
        return "Unknown"


def get_company_sector_yahoo(company_name):
    """Gets company sector using Yahoo Finance quoteSummary for the best-found symbol."""
    try:
        symbol = get_company_ticker(company_name)
        if not symbol:
            return "Unknown"
        sector = yahoo_get_sector(symbol)
        return sector if sector else "Unknown"
    except Exception:
        return "Unknown"


def get_company_sector_sec_api(company_name):
    """
    Gets company sector using SEC API (fallback method).
    """
    try:
        api_key = os.getenv("SEC_API_KEY")
        if not api_key:
            return "Unknown"
            
        # SEC API endpoint for company mapping
        url = f"https://api.sec-api.io/mapping/name/{company_name}"
        headers = {
            'Authorization': f'Bearer {api_key}'
        }
        
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data and len(data) > 0:
                return data[0].get('sector', 'Unknown')
        
        return "Unknown"
        
    except Exception as e:
        # Only print warning for unexpected errors, not 404s or missing API keys
        if "404" not in str(e) and "HTTP Error" not in str(e) and "SEC_API_KEY" not in str(e):
            print(f"Warning: Could not get sector for {company_name} via SEC API: {e}")
        return "Unknown"


def get_company_sector(company_name):
    """
    Gets company sector using optimized lookup: fast fallback first, then APIs.
    """
    # Normalize company name
    normalized_name = company_name.strip().replace(" Inc", "").replace(" Corp", "").replace(" Ltd", "")
    
    # STEP 1: Fast fallback lookup for well-known companies (no API calls)
    fast_sector_mapping = {
        # Technology
        # "Apple": "Technology",
        "Microsoft": "Technology", 
        "Google": "Technology",
        "IBM": "Technology",
        "Nvidia": "Technology",
        "Oracle": "Technology",
        "Salesforce": "Technology",
        "Adobe": "Technology",
        "Intel": "Technology",
        "Cisco": "Technology",
        
        # Energy
        "ExxonMobil": "Energy",
        "Chevron": "Energy",
        "Shell": "Energy",
        "BP": "Energy",
        "OMV": "Energy",
        "ConocoPhillips": "Energy",
        "EOG Resources": "Energy",
        
        # Consumer Discretionary (Automotive)
        "Tesla": "Consumer Discretionary",
        "Ford": "Consumer Discretionary",
        "Toyota": "Consumer Discretionary",
        "General Motors": "Consumer Discretionary",
        "GM": "Consumer Discretionary",
        "Honda": "Consumer Discretionary",
        "Nissan": "Consumer Discretionary",
        "BMW": "Consumer Discretionary",
        "Mercedes": "Consumer Discretionary",
        "Amazon": "Consumer Discretionary",  # Note: Amazon is actually Consumer Discretionary
        "Netflix": "Consumer Discretionary",
        
        # Financials
        "JPMorgan": "Financial Services",
        "Bank of America": "Financial Services",
        "Wells Fargo": "Financial Services",
        "Goldman Sachs": "Financial Services",
        "Morgan Stanley": "Financial Services",
        "Citigroup": "Financial Services",
        "American Express": "Financial Services",
        "Visa": "Financial Services",
        "Mastercard": "Financial Services",
        
        # Healthcare
        "Pfizer": "Healthcare",
        "Johnson & Johnson": "Healthcare",
        "Merck": "Healthcare",
        "AbbVie": "Healthcare",
        "Bristol Myers": "Healthcare",
        "Gilead": "Healthcare",
        "Amgen": "Healthcare",
        "Moderna": "Healthcare",
        
        # Communication Services
        "Meta": "Communication Services",
        "AT&T": "Communication Services",
        "Verizon": "Communication Services",
        "Comcast": "Communication Services",
        "Disney": "Communication Services",
        "Spotify": "Communication Services",
        
        # Consumer Staples
        "Procter & Gamble": "Consumer Defensive",
        "Coca-Cola": "Consumer Defensive",
        "PepsiCo": "Consumer Defensive",
        "Walmart": "Consumer Defensive",
        "Costco": "Consumer Defensive",
        
        # Utilities
        "NextEra Energy": "Utilities",
        "Duke Energy": "Utilities",
        "Southern Company": "Utilities",
        
        # Industrials
        "Boeing": "Industrials",
        "Caterpillar": "Industrials",
        "General Electric": "Industrials",
        "3M": "Industrials",
        "Honeywell": "Industrials",
        
        # Materials
        "Dow": "Basic Materials",
        "DuPont": "Basic Materials",
        "Freeport-McMoRan": "Basic Materials",
    }
    
    # Check fast fallback first (instant lookup)
    sector = fast_sector_mapping.get(normalized_name, None)
    if sector:
        return sector
    
    # STEP 2: API lookups for unknown companies (slower)
    # Try Yahoo JSON first (no API key)
    sector = get_company_sector_yahoo(company_name)
    
    if sector == "Unknown":
        # Then try yfinance (no API key)
        sector = get_company_sector_yfinance(company_name)
        print(f"yfinance Sector for {company_name} via yfinance: {sector}")

    if sector == "Unknown":
        # Fallback to SEC API if available
        if os.getenv("SEC_API_KEY"):
            sector = get_company_sector_sec_api(company_name)
    
    # STEP 3: Final fallback (should rarely be needed now)
    if sector == "Unknown":
        # Handle common variations
        variation_mapping = {
            "J&J": "Healthcare",
            "JPM": "Financial Services",
            "BofA": "Financial Services",
            "Wells": "Financial Services",
            "Goldman": "Financial Services",
            "P&G": "Consumer Defensive",
            "Coke": "Consumer Defensive",
            "Pepsi": "Consumer Defensive",
        }
        sector = variation_mapping.get(normalized_name, "Unknown")
    
    return sector

