from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

LEFT = "left"
RIGHT = "right"
BOAT = "boat"
ITEMS = ("farmer", "fox", "rabbit", "cabbage")


@dataclass
class PuzzleState:
    """Encapsulates the logic for the river-crossing puzzle."""

    capacity: int = 2
    positions: Dict[str, str] = field(default_factory=lambda: {item: LEFT for item in ITEMS})
    boat_side: str = LEFT

    def reset(self) -> None:
        self.positions = {item: LEFT for item in ITEMS}
        self.boat_side = LEFT

    # ---------- Derived properties ----------
    @property
    def manifest(self) -> List[str]:
        return [item for item, side in self.positions.items() if side == BOAT]

    def _side_occupants(self, side: str) -> List[str]:
        occupants = [item for item, loc in self.positions.items() if loc == side]
        if self.boat_side == side:
            occupants.extend(self.manifest)
        return occupants

    # ---------- Actions ----------
    def toggle_item(self, item: str) -> Tuple[bool, str]:
        if item not in ITEMS:
            return False, "Unknown item."

        if self.positions[item] == BOAT:
            self.positions[item] = self.boat_side
            return True, f"{item.capitalize()} steps off on the {self.boat_side} bank."

        if self.positions[item] != self.boat_side:
            return False, f"{item.capitalize()} is not on the {self.boat_side} bank."

        if len(self.manifest) >= self.capacity:
            return False, "The boat is already full."

        self.positions[item] = BOAT
        return True, f"{item.capitalize()} hops onto the boat."

    def move_boat(self) -> Tuple[bool, str]:
        if "farmer" not in self.manifest:
            return False, "The farmer must be on the boat to sail."

        self.boat_side = RIGHT if self.boat_side == LEFT else LEFT
        for passenger in list(self.manifest):
            self.positions[passenger] = self.boat_side

        if self.is_state_unsafe():
            return False, "You left an unsafe pairing behind!"

        if self.is_solved():
            return True, "All passengers made it safely!"

        return True, f"Boat docks on the {self.boat_side} bank."

    # ---------- Evaluation helpers ----------
    def is_state_unsafe(self) -> bool:
        for side in (LEFT, RIGHT):
            occupants = set(self._side_occupants(side))
            if "farmer" not in occupants:
                if {"fox", "rabbit"}.issubset(occupants):
                    return True
                if {"rabbit", "cabbage"}.issubset(occupants):
                    return True
        return False

    def is_solved(self) -> bool:
        return all(side == RIGHT for side in self.positions.values())

    def snapshot(self) -> Dict[str, str]:
        return {**self.positions, "boat": self.boat_side}
