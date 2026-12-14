"""Core dispatch logic for Xiaoran, independent of any framework.

v2 (after peer feedback on v1: "two different goals returned the same
generic template"): the plan is now built from the goal itself.
- Detects the goal type (launch/pricing, trip, event, build, research)
  and gives each role concrete, type-specific work instead of boilerplate.
- Extracts hard details the user already stated (deadline, budget,
  headcount, dates) and pins them into the plan.
- Lists the specifics still missing (e.g. price point, waitlist target,
  hotel area, dining constraints) as questions to confirm, instead of
  silently inventing them.
Pure functions, fully testable without API keys.
"""
import re

# (keywords, label, per-role concrete work, specifics to confirm)
PLAYBOOKS = [
    (("landing", "waitlist", "pricing", "price", "launch", "signup", "product"),
     "product launch",
     ["Compare 3 comparable landing pages: headline promise, price anchor, "
      "waitlist incentive; note which claims need proof",
      "Build the page with hero, pricing table and waitlist form wired to a "
      "real list (not a mailto); mobile first",
      "Submit the waitlist form end to end, check the confirmation email "
      "arrives, and test every pricing toggle state",
      "Read the page as a stranger: is the price, the deadline and what "
      "joining the waitlist gets you unambiguous in 10 seconds?"],
     ["price point(s) and what each tier includes",
      "waitlist target number and what early joiners get",
      "launch deadline and timezone"]),
    (("trip", "travel", "hotel", "flight", "itinerary", "vacation", "dining",
      "restaurant"),
     "trip",
     ["Shortlist stays by area (walkability, transit, noise) with nightly "
      "price incl. taxes; flag free-cancellation deadlines",
      "Draft a day-by-day itinerary with travel time between stops and one "
      "anchor booking per day, nothing double-booked",
      "Re-check every booking window, opening day and last-entry time "
      "against the actual dates; list what must be reserved now",
      "Sanity-check pacing: no day over ~10h out, meals near where you "
      "already are, a fallback for rain/closure"],
     ["hotel area preference and nightly budget ceiling",
      "dining constraints (cuisine, allergies, must-book spots)",
      "arrival/departure times and luggage plan"]),
    (("event", "meetup", "workshop", "conference", "party", "webinar"),
     "event",
     ["Check venue capacity, AV, and two comparable events' agendas/pricing",
      "Build the run-of-show with owners and minute-level timing, plus the "
      "registration page and reminder emails",
      "Dry-run registration, check-in and the backup plan for a no-show "
      "speaker or dead projector",
      "Confirm capacity vs. registrations, catering count and the "
      "cancellation/refund wording before promoting"],
     ["venue and capacity", "ticket price or free-with-RSVP",
      "registration deadline"]),
    (("app", "website", "site", "tool", "agent", "bot", "game", "ship",
      "build", "demo"),
     "build",
     ["Read the closest existing tools/docs; list what to copy, what to "
      "avoid, and the riskiest unknown to spike first",
      "Implement the smallest end-to-end slice a real user can finish, "
      "then iterate; no mock data in the happy path",
      "Run the real artifact (not just unit tests): fresh install, empty "
      "state, and the failure path; attach output/screenshots",
      "Re-read the diff against the goal; cut scope creep, check secrets "
      "and licences before publishing"],
     ["who the first user is and what 'done' looks like for them",
      "deadline and what can be cut if it slips"]),
]

GENERIC = ("general",
           ["Gather the facts and prior art for this specific goal; cite "
            "sources and flag unknowns by name",
            "Produce the smallest complete version end to end",
            "Check the result against the goal with real evidence (link, "
            "output, screenshot), including the failure path",
            "Re-read the result against the goal; catch drift and missing "
            "specifics before calling it done"],
           ["deadline", "budget or resource limit",
            "what 'done' looks like, in one sentence"])

DEADLINE_RE = re.compile(
    r"\b(by|before|deadline[: ]+)\s+([^.,;]+)", re.I)
BUDGET_RE = re.compile(r"(\$\s?[\d,]+(?:\.\d+)?|\d+\s?(?:usd|dollars|eur|rmb|yuan))", re.I)
COUNT_RE = re.compile(r"\b(\d+)\s+(people|users|guests|signups|attendees|days|nights)\b", re.I)


def _playbook(goal_l: str):
    for keywords, label, work, confirm in PLAYBOOKS:
        if any(k in goal_l for k in keywords):
            return label, work, confirm
    return GENERIC


def dispatch_plan(goal: str) -> str:
    goal = (goal or "").strip()
    if not goal:
        return ("Tell me one goal, e.g. 'launch a landing page with pricing "
                "and a waitlist by Friday', and I will split it into a "
                "dispatch plan with owners, checks and the specifics still "
                "to confirm.")
    label, work, confirm = _playbook(goal.lower())
    lines = [f"Dispatch plan ({label}) for: {goal}", ""]

    pinned = []
    m = DEADLINE_RE.search(goal)
    if m:
        pinned.append(f"deadline: {m.group(2).strip()}")
    m = BUDGET_RE.search(goal)
    if m:
        pinned.append(f"budget mentioned: {m.group(1).strip()}")
    m = COUNT_RE.search(goal)
    if m:
        pinned.append(f"scale: {m.group(1)} {m.group(2)}")
    if pinned:
        lines.append("Pinned from your goal - " + "; ".join(pinned) + ".")
        lines.append("")

    for i, (role, task) in enumerate(
            zip(["Researcher", "Builder", "Tester", "Reviewer"], work), 1):
        lines.append(f"{i}. {role} - {task}.")

    lines += ["", "Still to confirm (not invented for you):"]
    lines += [f"   - {c}" for c in confirm]
    lines += [
        "",
        "Handoff rule: each role reports done only with evidence "
        "(link, test output, or screenshot). Silence is not done.",
        "Final gate: Reviewer confirms the result matches the goal, "
        "including the pinned details above, before shipping.",
    ]
    return "\n".join(lines)
