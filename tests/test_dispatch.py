import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from dispatch import dispatch_plan

def test_empty_goal_prompts():
    assert "one goal" in dispatch_plan("  ")

def test_plan_has_all_roles_and_gate():
    out = dispatch_plan("ship a demo video")
    for role in ["Researcher", "Builder", "Tester", "Reviewer"]:
        assert role in out
    assert "ship a demo video" in out
    assert "evidence" in out
