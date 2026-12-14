# Xiaoran Dispatch

An ASI:One-discoverable agent that turns one goal into a role-based
dispatch plan (Researcher / Builder / Tester / Reviewer) with evidence
gates. Built for Merry Shipmas: Fetch.ai (main) + Shelled AI.

v2, after peer feedback that v1 returned the same generic template for
different goals: plans are now built from the goal itself - type-specific
work per role (launch/pricing, trip, event, build), hard details stated
in the goal (deadline, budget, scale) pinned into the plan, and missing
specifics listed as questions to confirm instead of being invented.

- `dispatch.py` - pure, testable core; no keys needed.
- `agent.py` - uAgents Agent Chat Protocol wrapper.
- `index.html` - zero-dependency web demo of the same logic.
- Run: `pip install -r requirements.txt && python agent.py`
- Test: `python -m pytest tests/ -q`
