"""Plan tool — build a personalised ski trip itinerary."""

from datetime import date, timedelta
from typing import Any


def build_itinerary(
    resort_name: str,
    arrival: date,
    nights: int,
    skill_level: str = "intermediate",
    interests: list[str] | None = None,
) -> dict[str, Any]:
    """Return a day-by-day ski itinerary for the given parameters."""
    interests = interests or []
    departure = arrival + timedelta(days=nights)

    days = []
    for i in range(nights):
        day = arrival + timedelta(days=i)
        is_first = i == 0
        is_last = i == nights - 1

        if is_first:
            activities = ["Check in", "Explore the village", "Afternoon ski run warm-up"]
        elif is_last:
            activities = ["Final morning run", "Equipment return", "Check out"]
        else:
            activities = _daily_activities(skill_level, interests, day_index=i)

        days.append({"date": day.isoformat(), "activities": activities})

    return {
        "resort": resort_name,
        "arrival": arrival.isoformat(),
        "departure": departure.isoformat(),
        "nights": nights,
        "skill_level": skill_level,
        "days": days,
    }


def _daily_activities(skill_level: str, interests: list[str], day_index: int) -> list[str]:
    base = {
        "beginner": ["Ski school lesson (morning)", "Green runs practice"],
        "intermediate": ["Blue run session", "Mogul field practice"],
        "advanced": ["Black diamond run", "Off-piste exploration"],
        "expert": ["Double-black diamond", "Backcountry tour"],
    }.get(skill_level, ["Blue run session"])

    extras = []
    if "apres-ski" in interests:
        extras.append("Apres-ski at the lodge")
    if "spa" in interests and day_index % 2 == 0:
        extras.append("Spa & recovery session")
    if "snowboard" in interests:
        base = ["Snowboard park session", "Rail & jump practice"]

    return base + extras
