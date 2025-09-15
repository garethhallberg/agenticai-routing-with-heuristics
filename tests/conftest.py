import os
import sys
import types

# Ensure project root is on sys.path so tests can import project modules
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Provide a consistent stub for the 'agents' package used by project modules
agents_mod = types.ModuleType('agents')

class DummyRunner:
    @staticmethod
    async def run(agent, query):
        # Tests should monkeypatch this where needed
        raise RuntimeError("Runner.run called without monkeypatch in tests")

class DummyAgent:
    def __init__(self, name=None, model=None, instructions=None, handoffs=None):
        self.name = name
        self.model = model
        self.instructions = instructions
        self.handoffs = handoffs or []

agents_mod.Runner = DummyRunner
agents_mod.Agent = DummyAgent
sys.modules['agents'] = agents_mod

# Provide a minimal stub for yfinance to allow import without the real package
yf_mod = types.ModuleType('yfinance')

class DummyTicker:
    def __init__(self, symbol):
        self._symbol = symbol

    @property
    def info(self):
        # Minimal structure; tests monkeypatch callers where needed
        return {}

yf_mod.Ticker = DummyTicker
sys.modules.setdefault('yfinance', yf_mod)


