"""Game state and transition engine for Open Source Odyssey."""

from dataclasses import dataclass, field
from typing import List, Tuple

from .story import SCENES, Choice, Scene


def clamp(value: int, low: int = 0, high: int = 100) -> int:
    return max(low, min(high, value))


@dataclass
class GameState:
    current_scene_id: str = "start"
    energy: int = 80
    reputation: int = 20
    build_health: int = 50
    inventory: List[str] = field(default_factory=list)
    history: List[str] = field(default_factory=lambda: ["start"])
    turns: int = 0

    @property
    def current_scene(self) -> Scene:
        return SCENES[self.current_scene_id]

    @property
    def is_finished(self) -> bool:
        return self.current_scene.ending_rank is not None or not self.current_scene.choices

    def available_choices(self) -> List[Choice]:
        return [
            choice
            for choice in self.current_scene.choices
            if choice.requires_item is None or choice.requires_item in self.inventory
        ]

    def apply_choice(self, index: int) -> Tuple[Choice, Scene]:
        choices = self.available_choices()
        if index < 0 or index >= len(choices):
            raise IndexError(f"Choice index {index} out of range (0..{len(choices) - 1})")

        choice = choices[index]
        self.energy = clamp(self.energy + choice.energy_delta)
        self.reputation = clamp(self.reputation + choice.reputation_delta)
        self.build_health = clamp(self.build_health + choice.build_delta)
        if choice.add_item and choice.add_item not in self.inventory:
            self.inventory.append(choice.add_item)

        self.current_scene_id = choice.target
        self.history.append(choice.target)
        self.turns += 1
        return choice, self.current_scene

    def score(self) -> int:
        return self.reputation * 2 + self.build_health + self.energy + len(self.inventory) * 15
