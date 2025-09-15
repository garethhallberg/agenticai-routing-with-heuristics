## Routing Pattern with OpenAI Agents (Python)

A minimal example showing a managing agent (CIO) routing to specialist agents using the OpenAI Agents Python SDK.

### What’s inside
- **`routing_pattern.py`**: Interactive CLI. Orchestrates a CIO agent with multiple specialist analysts via `handoffs` using `Runner.run`.
- **`company_lookup.py`**: Fast, offline sector/ticker mapping with optional API fallbacks (yfinance/SEC/Alpha Vantage).
- **`requirements.txt`**: Dependencies (`openai-agents`, `python-dotenv`, `yfinance`, `requests`).
- **`API_KEYS.md`**: Optional keys for external data sources (SEC, Alpha Vantage).
- **`test_sector_lookup.py`**: Basic checks for sector lookup helpers.

### Prerequisites
- Python 3.9+
- An OpenAI API key with access to the specified models

### Setup
1) Create and activate a virtual environment
```bash
python3 -m venv .venv
source .venv/bin/activate
```

2) Install dependencies
```bash
pip install -r requirements.txt
```

3) Configure environment variables
Create a `.env` file in the project root with:
```bash
OPENAI_API_KEY=sk-...
```

### Run
Use the virtual environment’s Python to avoid using a global interpreter by accident. The app starts an interactive prompt:
```bash
.venv/bin/python routing_pattern.py
```

At the prompt, type a query (e.g., `Analyze Apple, Microsoft, and Google`) and press Enter. Type `quit` to exit.

### Why `from agents import Agent, Runner` when the dependency is `openai-agents`?
- The PyPI distribution name and import name can differ. `openai-agents` installs a top‑level Python package named `agents`, so you import with `from agents import ...`.
- Python module names cannot contain hyphens, which is why the import differs from the package name.

### Troubleshooting
- **ModuleNotFoundError: No module named 'agents'**
  - Ensure the venv is active: `echo $VIRTUAL_ENV` (should not be empty)
  - Use the venv interpreter: `.venv/bin/python -c "import agents; print(agents.__file__)"`
  - Confirm install: `.venv/bin/pip show openai-agents`

- **Using the wrong Python** (e.g., system or Anaconda)
  - Check: `which python` and `python -c 'import sys; print(sys.executable)'`
  - Prefer explicit: `.venv/bin/python routing_pattern.py`

- **OPENAI_API_KEY not picked up**
  - Confirm `.env` exists and contains `OPENAI_API_KEY=...`
  - The script calls `dotenv.load_dotenv()`, so keys in `.env` should be loaded automatically.

- **Optional data sources not used**
  - Some lookups in `company_lookup.py` require optional keys. See `API_KEYS.md` and set any of:
    - `SEC_API_KEY`
    - `ALPHA_VANTAGE_API_KEY`
  - Without these, the script falls back to built-in mappings and yfinance where available.

### Optional
- **Pin versions for reproducibility** (example):
```text
openai-agents==0.2.11
python-dotenv==1.1.1
```
- **Voice features** (not used here): `pip install 'openai-agents[voice]'`


