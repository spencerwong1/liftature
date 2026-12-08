"""What the user tells us about themselves during onboarding."""

from dataclasses import dataclass

SEXES = ["Male", "Female", "Prefer not to say"]
ACTIVITY = ["Mostly sitting", "Lightly active", "Moderately active", "Very active"]
EXPERIENCE = ["Never lifted", "Under 1 year", "1 year or more"]
TRAINING_GOALS = ["Muscle size", "Strength", "General fitness"]
DIET_GOALS = ["Bulk", "Cut", "Maintain"]


@dataclass
class Profile:
    weight_kg: float
    height_cm: float
    age: int
    sex: str
    activity: str
    experience: str
    training_goal: str
    diet_goal: str

    def describe(self) -> str:
        """What Claude is told about the reader."""
        lines = [
            f"Age {self.age}, sex: {self.sex}, {self.weight_kg:g} kg, {self.height_cm:g} cm",
            f"Activity: {self.activity}. Lifting experience: {self.experience}",
            f"Training goal: {self.training_goal}. Diet goal: {self.diet_goal}",
        ]
        # safety limits are decided here in code, not left to the model
        if self.age < 18:
            lines.append(
                "UNDER 18: give what the research suggests, but open the second section by "
                "warning that the studies were in adults (if they were), so take it with a "
                "grain of salt and check with a parent and doctor before changing diet or "
                "taking supplements. For supplements (creatine, caffeine and the like), never "
                "work out or suggest an amount for this reader, not even from a per-kg figure: "
                "only report what the adults studied took, in the first section."
            )
        if self.weight_kg / (self.height_cm / 100) ** 2 < 18.5:
            lines.append("UNDERWEIGHT by BMI: no weight-loss or calorie-deficit suggestions.")
        return "\n".join(lines)
