### Routing Pattern for Agentic AI with the OpenAI Agents SDK

A practical, minimal demo showing how to orchestrate multiple AI agents using the routing pattern to deliver sector‑aware tech stock analysis. This post is for programmers who want a concrete feel for agentic systems without wading through heavyweight frameworks.

## TL;DR
- **What it is**: A CLI app where a managing agent delegates to specialist analyst agents, then synthesises results into investment guidance.
- **Why it matters**: The routing pattern keeps agents small and purposeful, improving reliability and making the system easy to extend.
- **Key ideas**: `Agent`, `handoffs`, and `Runner.run` from the OpenAI Agents Python SDK; fast company sector lookup with optional API fallbacks.

## Why the routing pattern?
The routing pattern organises several narrow agents behind a single manager. Each agent concentrates on one capability (e.g., “Technology Analyst”), and the manager coordinates which agent should handle which part of the request. This leads to:
- **Simpler prompts**: Each specialist focuses on one domain.
- **Better debuggability**: Failures localise to a specific agent.
- **Easier growth**: Add or swap agents without rewriting the whole system.

## What this demo does
You type something like: “Analyse Apple, Microsoft, and Tesla.” The system:
1) Decomposes the query into companies
2) Looks up each company’s sector
3) Routes each company to the right specialist
4) Runs focused analyses in parallel-ish fashion
5) Optionally compares sectors and offers guidance
6) Prints a consolidated report

## Architecture at a glance
- **CIO (manager)**: Orchestrates the flow, declares `handoffs` to specialist agents.
- **Query Decomposer**: Parses companies from the request and proposes initial routing.
- **Specialist Analysts**: Technology, Energy, Consumer Discretionary, Financials, Healthcare, plus a generalist fallback.
- **Sector Comparison Agent**: Synthesises cross‑sector guidance when there’s more than one sector.
- **Company Lookup**: Fast, offline mappings for well‑known firms; optional online fallbacks.

### The CIO declares handoffs to the specialists
```206:235:/Users/gareth/Medium/routing_pattern/analysts.py
cio_agent = Agent(
    name="CIO",
    model="gpt-4o",
    instructions="""
    You are the Chief Investment Officer (CIO) of a multi-agent financial analysis system.
    
    Your role is to coordinate comprehensive financial analysis by:
    1. First delegating to the Query_Decomposer to break down the user's request
    2. Then coordinating with specialist analysts based on the decomposition
    3. Finally synthesizing all reports into a comprehensive analysis
    
    You should:
    - Delegate query decomposition to Query_Decomposer
    - Coordinate with appropriate specialist analysts
    - Synthesize findings into a comprehensive report
    - Provide clear, actionable investment insights
    
    Always start by delegating to Query_Decomposer for any analysis request.
    """,
    handoffs=[
        query_decomposer,
        alex_tech_analyst,
        beatrice_energy_analyst,
        charlie_consumer_discretionary_analyst,
        diana_financials_analyst,
        edward_healthcare_analyst,
        fiona_general_equity_analyst,
        sector_comparison_agent,
    ],
)
```

## End‑to‑end flow

### 1) Decompose the query under CIO supervision
The orchestrator kicks things off by asking the CIO to coordinate decomposition and routing. The SDK’s `Runner.run(agent, input)` executes agents and returns their `final_output`.
```27:43:/Users/gareth/Medium/routing_pattern/routing_pattern.py
async def run_intelligent_analysis(user_query):
    """
    Runs the intelligent multi-agent analysis system.
    """
    print(f"🔍 Running Intelligent Analysis for: '{user_query}'")
    print()
    
    # Step 1: Decompose the query
    print("🧠 CIO Agent coordinating the analysis workflow...")
    print()
    print("📋 Step 1: Decomposing query with real-time sector lookup...")
    
    # Get initial decomposition from Query Decomposer
    decomposition_result = await Runner.run(cio_agent, user_query)
    decomposition_text = str(decomposition_result.final_output)
    
    # Extract companies from decomposition
```

The result is then “grounded” with a quick sector lookup so we don’t rely solely on the model’s guesswork when routing.

### 2) Targeted specialist hand‑offs
Based on the enhanced decomposition (company → analyst), the script collects companies per sector and runs each specialist with `Runner.run`.
```75:83:/Users/gareth/Medium/routing_pattern/routing_pattern.py
    # Parse the enhanced decomposition
    assignments = decomposition_text.split(",")
    for assignment in assignments:
        assignment = assignment.strip()
        if "→ Alex_Tech_Analyst" in assignment:
            company = assignment.split("→")[0].strip()
            tech_companies.append(company)
        elif "→ Beatrice_Energy_Analyst" in assignment:
```

### 3) Cross‑sector synthesis
If there’s more than one sector involved, a dedicated agent aggregates insights and suggests where to focus (strengths, themes, risks, timing considerations). The output is appended to the report.

## Sector lookup: fast fallback first, APIs later
Why mix heuristics and APIs? To avoid excessive network calls and keep the demo robust without keys. The lookup module normalises names, checks a fast mapping for common companies, and only then calls online sources (`yfinance`, SEC, Alpha Vantage) if needed.
```309:318:/Users/gareth/Medium/routing_pattern/company_lookup.py
def get_company_sector(company_name):
    """
    Gets company sector using optimized lookup: fast fallback first, then APIs.
    """
    # Normalize company name
    normalized_name = company_name.strip().replace(" Inc", "").replace(" Corp", "").replace(" Ltd", "")
    
    # STEP 1: Fast fallback lookup for well-known companies (no API calls)
    fast_sector_mapping = {
    # Technology
```

If you provide `SEC_API_KEY` or `ALPHA_VANTAGE_API_KEY`, the system will use them; otherwise it sticks to built‑ins and Yahoo Finance. See `API_KEYS.md` for details.

## Key OpenAI Agents SDK concepts used
- **Agent**: A configured capability with a name, model, and instructions (prompt). Agents can call tools or hand off to other agents.
- **Handoffs**: A whitelist of agents that a coordinator is allowed to invoke/route to, keeping orchestration explicit and safe.
- **Runner.run(agent, input)**: Executes an agent with some input and returns a result object containing `final_output`.

This project uses the Python SDK (installed as `openai-agents`, imported as `agents`). The import/package difference is expected:
```42:45:/Users/gareth/Medium/routing_pattern/README.md
### Why `from agents import Agent, Runner` when the dependency is `openai-agents`?
- The PyPI distribution name and import name can differ. `openai-agents` installs a top‑level Python package named `agents`, so you import with `from agents import ...`.
- Python module names cannot contain hyphens, which is why the import differs from the package name.
```

## Running it locally
Prerequisites: Python 3.9+, an OpenAI API key with access to the chosen models.

1) Create a virtual environment
```bash
python3 -m venv .venv
source .venv/bin/activate
```

2) Install dependencies
```bash
pip install -r requirements.txt
```

3) Configure environment
```bash
# in .env
OPENAI_API_KEY=sk-...
# Optional for richer lookups
SEC_API_KEY=...
ALPHA_VANTAGE_API_KEY=...
```

4) Run the CLI
```bash
.venv/bin/python routing_pattern.py
```

Try queries like:
- “Analyse Apple, Microsoft, and Google”
- “What’s the outlook for ExxonMobil, Chevron, and Shell?”
- “Compare Ford, Tesla, and Toyota”

## Code tour
- **`routing_pattern.py`**: The interactive CLI and the end‑to‑end workflow (`run_intelligent_analysis`).
- **`analysts.py`**: All agent definitions (CIO, decomposer, specialists, comparison agent) and CIO `handoffs`.
- **`company_lookup.py`**: Normalisation, fast fallback mappings, and optional API lookups for tickers and sectors.
- **`test_sector_lookup.py`**: A tiny test script demonstrating lookup speed and behaviour.
- **`API_KEYS.md`**: What keys are optional/required and how the fallback order works.

## Extending the demo
- **Add more specialists**: e.g., Industrials, Materials, Utilities.
- **Stronger data grounding**: Pull fundamentals via a market data API and feed them into analysts.
- **Tracing/observability**: Log each `Runner.run` call and include timing to spot slow agents.
- **Guardrails**: Validate agent outputs (e.g., JSON schemas) before synthesising.
- **Session memory**: Maintain user preferences across multiple questions.
- **UI**: Wrap the CLI in a simple web view and stream partial results.

## Takeaways
- The routing pattern keeps each agent focused and the whole system understandable.
- `handoffs` make orchestration explicit and safe.
- A pragmatic combination of fast fallbacks plus optional APIs keeps demos reliable.
- The OpenAI Agents SDK primitives are small but expressive—perfect for multi‑agent workflows without the ceremony.

If you build on this, I’d love to hear what you route next—quant research, risk analysis, or a portfolio optimiser. Cheers!

---

## Pragmatic Agent Routing in Finance: Why Heuristics Still Matter

Agentic AI is powerful, but in production you usually want something else too: deterministic control. In this article I’ll walk through a simple, battle‑tested routing pattern for multi‑agent systems that uses small heuristics to ground model behavior, contrast it with a purer agentic approach, and outline a hybrid design. Spoiler: for financial analysis, a little routing logic goes a long way.

### TL;DR
- **Our approach**: Deterministic, testable routing with light heuristics for sector/ticker lookup, then targeted specialist agents, then a synthesizer.
- **Why it works**: Predictability, lower latency/cost, and easy unit testing around critical decisions like “which analyst handles Tesla?”
- **Compared to pure agentic**: More reliable and cheaper, but less emergent flexibility. Pure agentic is elegant, yet fragile without guardrails.
- **Hybrid**: Great for scale, but adds complexity. Start deterministic, grow hybrid when needed.

### What we built
The project is a CLI that routes a user’s question (e.g., “Compare Ford, Tesla, Toyota, IBM and Meta”) to sector specialists, then synthesizes an investment view. The orchestration lives in `routing_pattern.py`, the agents in `analysts.py`, and the grounding heuristics in `company_lookup.py`.

#### 1) A manager agent with explicit handoffs
We declare a CIO‑style coordinator and the specialists it can delegate to. That keeps routing transparent and auditably bounded:

```265:283:/Users/gareth/Medium/routing_pattern/analysts.py
def get_sector_analyst(sector: str) -> str:
    """Maps sector names (with normalization) to specialist analyst names."""
    normalized = _normalize_sector_name(sector)
    sector_analyst_mapping = {
        "Information Technology": "Alex_Tech_Analyst",
        "Energy": "Beatrice_Energy_Analyst",
        "Consumer Discretionary": "Charlie_Consumer_Discretionary_Analyst",
        "Financials": "Diana_Financials_Analyst",
        "Healthcare": "Edward_Healthcare_Analyst",
        "Communication Services": "Grace_Communication_Services_Analyst",
        "Consumer Defensive": "Hannah_Consumer_Defensive_Analyst",
        "Materials": "Ian_Materials_Analyst",
        "Industrials": "Julia_Industrials_Analyst",
        "Utilities": "Kevin_Utilities_Analyst",
        "Real Estate": "Laura_Real_Estate_Analyst",
        "Unknown": "Fiona_General_Equity_Analyst",
    }
    return sector_analyst_mapping.get(normalized, "Fiona_General_Equity_Analyst")
```

The CIO’s `handoffs` whitelist is explicit, so we always know which agents can be invoked.

#### 2) Grounded routing via small, testable helpers
We don’t ask an LLM to guess sectors; we look them up with a simple, fast heuristic first, and only call APIs if needed. That’s cheaper, faster, and easier to test.

```421:445:/Users/gareth/Medium/routing_pattern/company_lookup.py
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
        ...
```

This file also provides resilient fallbacks for tickers/sectors using Yahoo Finance, SEC, or Alpha Vantage when available—without making them mandatory.

#### 3) Deterministic categorization, targeted specialist runs
Once we build an enhanced decomposition, we categorize by analyst and run only the relevant specialists:

```68:91:/Users/gareth/Medium/routing_pattern/routing_pattern.py
def categorize_companies(enhanced_decomposition_text: str) -> dict:
    """Parse the enhanced decomposition into sector-specific company lists."""
    categories = {
        "tech": [],
        "energy": [],
        "consumer_discretionary": [],
        ...
    }
    assignments = enhanced_decomposition_text.split(",")
    for assignment in assignments:
        assignment = assignment.strip()
        if "→ Alex_Tech_Analyst" in assignment:
            company = assignment.split("→")[0].strip()
            categories["tech"].append(company)
        elif "→ Beatrice_Energy_Analyst" in assignment:
            ...
```

This looks “manual,” but it buys us consistency, observability, and unit tests that don’t depend on model mood swings.

### Why this deterministic pattern beats a pure agentic router (here)

- **Predictability over cleverness**: In finance, who analyzes what should be the most predictable part of the system. Our helpers and mappings ensure Tesla won’t drift between Technology and Consumer Discretionary because of phrasing.
- **Testability**: We unit‑test routing and writing capabilities without mocking an entire LLM stack. See `tests/test_routing_pattern.py` and `tests/test_company_lookup.py`.
- **Latency and cost**: Grounding with local heuristics avoids unnecessary LLM/tool calls, making the system snappy for interactive use.
- **Auditability**: You can diff the routing table and know exactly why an assignment occurred.

Pure agentic routing—asking a manager LLM to decide everything—shines for open‑ended creativity and novel domains, but it increases variability, error risk (misrouting), and spend. You can mitigate with longer prompts and more tools, but now you’re rebuilding guardrails that heuristics already give you.

### When a pure agentic router wins
- **Unbounded domains**: New asset classes or niche sectors you haven’t mapped yet.
- **Rapid prototyping**: When codifying rules would slow you down.
- **Exploratory workflows**: Let the model take wider latitude to discover structure.

Tradeoffs: harder to unit test, less consistent, higher latency/cost, and routing explanations become probabilistic rather than explicit.

### A pragmatic hybrid
If you need scale and flexibility, add a thin hybrid layer:

- **Heuristic‑first routing**: Try `get_company_sector` and `get_sector_analyst` first.
- **LLM fallback**: If sector is `Unknown`, let the CIO ask a Router agent to classify with citations.
- **Feedback loop**: Log unknowns and periodically bake them into the fast mapping.

This preserves determinism for common paths while allowing growth at the edges.

### Pros and cons at a glance

**Deterministic routing (this repo)**
- Pros: predictable, cheap/fast, easy to test, explicit handoffs, great observability.
- Cons: mapping maintenance, less emergent flexibility, coverage gaps until updated.

**Pure agentic router**
- Pros: maximal flexibility, handles novel inputs, fewer up‑front rules.
- Cons: variable cost/latency, misrouting risk, brittle without guardrails, harder to test.

**Hybrid**
- Pros: strong defaults with flexible edges; learn‑and‑codify loop.
- Cons: more moving parts and telemetry to maintain.

### Developer ergonomics and tests
We favored tiny, testable helpers that prove intent:

```8:15:/Users/gareth/Medium/routing_pattern/tests/test_routing_pattern.py
def test_parse_companies_from_decomposition():
    text = (
        "Apple → Alex_Tech_Analyst, Ford → Charlie_Consumer_Discretionary_Analyst, "
        "ExxonMobil → Beatrice_Energy_Analyst"
    )
    companies = rp.parse_companies_from_decomposition(text)
    assert companies == ["Apple", "Ford", "ExxonMobil"]
```

The test suite locks in routing and composition behavior so refactors don’t silently change outcomes.

### Extending the system
- Add more sectors or sub‑sectors by expanding `get_sector_analyst` and fast mappings.
- Strengthen data grounding by fetching fundamentals and passing them to specialists.
- Add tracing (timings per `Runner.run`) and schema validation for agent outputs.
- Wrap with a UI and stream partial results for better UX.

### Closing thought
AI is great, but a little heuristics never did any harm. In domains where correctness, explainability, and cost discipline matter, deterministic routing with selective agentic depth hits a sweet spot. Start pragmatic; go hybrid when the edges demand it.
