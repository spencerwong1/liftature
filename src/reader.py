"""What the user tells us about themselves during onboarding."""

from dataclasses import dataclass

SEXES = ["Male", "Female", "Other", "Prefer not to say"]
ACTIVITY = ["Mostly sitting", "Lightly active", "Moderately active", "Very active"]
EXPERIENCE = ["Never lifted", "Under 1 year", "1 year or more"]
TRAINING_GOALS = ["Hypertrophy", "Strength", "General fitness"]
DIET_GOALS = ["Bulk", "Cut", "Maintain"]


@dataclass
class Profile:
    weight_kg: int
    height_cm: int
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
        if self.weight_kg / (self.height_cm / 100) ** 2 < 18.5:
            lines.append("UNDERWEIGHT by BMI: no weight-loss or calorie-deficit suggestions.")
        return "\n".join(lines)
