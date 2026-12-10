"""Remember the onboarding details in the visitor's own browser (localStorage)."""

import json
from dataclasses import asdict

import streamlit as st

from reader import ACTIVITY, DIET_GOALS, EXPERIENCE, SEXES, TRAINING_GOALS, Profile

_JS = """
export default ({ data, setStateValue }) => {
  const key = "liftature_profile"
  try {
    if (data.forget) localStorage.removeItem(key)
    else if (data.save) localStorage.setItem(key, data.save)
    setStateValue("saved", localStorage.getItem(key) || "")
  } catch (e) {
    setStateValue("saved", "")  // storage blocked: the app still works, just forgets
  }
}
"""
_component = st.components.v2.component("browser_storage", js=_JS)


def parse(text: str) -> Profile | None:
    """A profile from saved text, or None if it's missing, old or has been tampered with."""
    try:
        p = Profile(**json.loads(text))
        valid = (
            30 <= p.weight_kg <= 250
            and 120 <= p.height_cm <= 230
            and 1 <= p.age <= 120
            and p.age == int(p.age)
            and p.sex in SEXES
            and p.activity in ACTIVITY
            and p.experience in EXPERIENCE
            and p.training_goal in TRAINING_GOALS
            and p.diet_goal in DIET_GOALS
        )
    except (TypeError, ValueError):
        return None
    if not valid:
        return None
    # the form takes whole numbers only and crashes on decimals, which earlier versions saved
    p.weight_kg, p.height_cm, p.age = round(p.weight_kg), round(p.height_cm), int(p.age)
    return p


def sync(profile: Profile | None, forget: bool) -> tuple[Profile | None, bool]:
    """Save or clear the browser's copy. Returns what it holds and whether the browser has answered yet."""
    result = _component(
        key="browser_storage",
        data={"save": json.dumps(asdict(profile)) if profile else None, "forget": forget},
        on_saved_change=lambda: None,
    )
    saved = result.get("saved")
    return (None if forget else parse(saved or "")), saved is not None
