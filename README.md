# Xiaoran Dispatch

An ASI:One-discoverable agent that turns one goal into a role-based
dispatch plan (Researcher / Builder / Tester / Reviewer) with evidence
gates. Built for Merry Shipmas: Fetch.ai (main) + Nebius + Shelled AI.

- `dispatch.py` - pure, testable core; no keys needed.
- `agent.py` - uAgents Agent Chat Protocol wrapper; optional Nebius
  Token Factory enrichment when `NEBIUS_API_KEY` is set.
- Run: `pip install -r requirements.txt && python agent.py`
- Test: `python -m pytest tests/ -q`
