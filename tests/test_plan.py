"""Unit tests for the plan tool."""

from datetime import date
from ski_agent_pro.tools.plan import build_itinerary


def test_itinerary_length():
    plan = build_itinerary("Verbier", arrival=date(2027, 1, 10), nights=5)
    assert len(plan["days"]) == 5


def test_itinerary_departure():
    plan = build_itinerary("Zermatt", arrival=date(2027, 2, 1), nights=3)
    assert plan["departure"] == "2027-02-04"


def test_skill_level_default():
    plan = build_itinerary("Chamonix", arrival=date(2027, 3, 5), nights=2)
    assert plan["skill_level"] == "intermediate"


def test_interests_apres_ski():
    plan = build_itinerary(
        "Courchevel",
        arrival=date(2027, 1, 20),
        nights=4,
        interests=["apres-ski"],
    )
    # Day index 1 (second day, not first/last) should include apres-ski
    second_day = plan["days"][1]["activities"]
    assert any("pres" in a for a in second_day)
