# API Keys Configuration

## Required
- **OPENAI_API_KEY**: Your OpenAI API key (required for the agents to work)

## Optional (for enhanced company lookup)
- **ALPHA_VANTAGE_API_KEY**: Free API key from [Alpha Vantage](https://www.alphavantage.co/support/#api-key)
- **SEC_API_KEY**: API key from [SEC API](https://sec-api.io/)

## How to Set Up
1. Copy `.env.example` to `.env`
2. Add your API keys to the `.env` file
3. The system will work without optional keys, but with enhanced lookup capabilities if provided

## Fallback System
The system uses a smart fallback approach:
1. **Alpha Vantage API** (if key provided) - Best for ticker lookup
2. **SEC API** (if key provided) - Good for company mapping
3. **Yahoo Finance (yfinance)** - Free, no key required
4. **Minimal hardcoded fallback** - For very common companies only

Even without optional API keys, the system will work using Yahoo Finance data.
