"""Core dispatch logic for Xiaoran, independent of any framework.

Turns one goal into a role-based dispatch plan: who does what, in what
order, and how completion is verified. Pure functions, fully testable
without API keys. The uAgent wrapper (agent.py) optionally enriches the
plan with Nebius Token Factory inference when a key is present.
"""

ROLES = [
    ("Researcher", "gather facts and prior art; cite sources, flag unknowns"),
    ("Builder", "implement the smallest working version end to end"),
    ("Tester", "run checks against the real artifact; report evidence, not vibes"),
    ("Reviewer", "re-read the diff/output against the goal; catch drift"),
]


def dispatch_plan(goal: str) -> str:
    goal = (goal or "").strip()
    if not goal:
        return ("Tell me one goal, e.g. 'ship a landing page for my agent', "
                "and I will split it into a dispatch plan with owners and checks.")
    lines = [f"Dispatch plan for: {goal}", ""]
    for i, (role, duty) in enumerate(ROLES, 1):
        lines.append(f"{i}. {role} - {duty}.")
    lines += [
        "",
        "Handoff rule: each role reports done only with evidence "
        "(link, test output, or screenshot). Silence is not done.",
        "Final gate: Reviewer confirms the result matches the goal before shipping.",
    ]
    return "\n".join(lines)
