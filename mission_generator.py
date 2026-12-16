from collections import deque
from itertools import product
import random
from typing import Deque, Dict, List, Optional, Set, Tuple

VALID_THEMES: Tuple[str, ...] = ("exploration", "intrigue", "combat", "rescue")
MIN_DIFFICULTY = 1
MAX_DIFFICULTY = 5

THEME_SLOTS: Dict[str, Dict[str, object]] = {
    "exploration": {
        "core_action": "navigate the asteroid field",
        "places": [
            "the Vela Drift",
            "the Glass Nebula",
            "the Cinder Belt",
            "the Shattered Halo",
            "the Outer Kepler Rift",
        ],
        "goals": [
            "chart an uncharted jump route",
            "map a hidden ice moon",
            "recover a lost deep-space probe",
            "scan an ancient Dyson fragment",
            "sample rare crystalline vents",
        ],
    },
    "intrigue": {
        "core_action": "uncover the traitor",
        "places": [
            "Port Meridian",
            "the Obsidian Spire",
            "Docking Ring 9",
            "the Velvet Citadel",
            "the Neutral Embassy",
        ],
        "goals": [
            "intercept the encrypted ledger",
            "extract the double agent before dawn",
            "trace the forged transit codes",
            "bug the syndicate council chamber",
            "swap the diplomatic data core",
        ],
    },
    "combat": {
        "core_action": "break the enemy blockade",
        "places": [
            "the Helion Strait",
            "the Iron Orbit",
            "the Kestrel Chokepoint",
            "the Red Dwarf Perimeter",
            "Bastion Station",
        ],
        "goals": [
            "disable the orbital defense array",
            "escort the supply convoy through",
            "destroy the flagship jammer",
            "hold the jump gate for ten minutes",
            "capture the forward refueling depot",
        ],
    },
    "rescue": {
        "core_action": "answer the distress call",
        "places": [
            "the Sulfur Shoals",
            "the Drifting Ark",
            "Outpost Vesper",
            "the Gravity Well of Ix",
            "the Frozen Relay",
        ],
        "goals": [
            "evacuate the trapped science team",
            "tow the damaged liner to safety",
            "deliver emergency oxygen canisters",
            "extract survivors from the collapsing hull",
            "restart the life-support reactor",
        ],
    },
}

DIFFICULTY_COMPLICATIONS: Dict[int, List[str]] = {
    1: [
        "long-range scanners need recalibrating",
        "a friendly patrol drone drifts into your flight path",
        "the sector star charts are slightly out of date",
        "minor solar wind interferes with docking thrusters",
    ],
    2: [
        "thruster fuel reserves are running low",
        "solar static causes intermittent comms blackouts",
        "a rival salvage crew is heading the same way",
        "automated perimeter buoys flag your transponder",
    ],
    3: [
        "forward shields are failing under micro-impacts",
        "a solar flare is closing in fast",
        "pirates are watching every exit vector",
        "reactor cooling lines show critical stress",
    ],
    4: [
        "the ship's navigation AI is feeding false telemetry",
        "a syndicate bounty just went live on your crew",
        "the engines can survive only one more jump",
        "enemy stealth corvettes are shadowing your wake",
    ],
    5: [
        "the local star will go supernova within the hour",
        "your own fleet command ordered your ship destroyed",
        "there is no way back unless every system holds",
        "a collapsing wormhole destabilizes the entire sector",
    ],
}

DIFFICULTY_REWARDS: Dict[int, List[str]] = {
    1: ["500 Galactic Credits", "a standard star-chart update", "a spare thruster coil"],
    2: ["1,200 Galactic Credits", "an encrypted sector pass", "a tuned sensor array"],
    3: ["2,500 Galactic Credits", "a reinforced shield core", "a prototype cloaking module"],
    4: ["5,000 Galactic Credits", "a military-grade hyperdrive", "an alien telemetry decoder"],
    5: ["10,000 Galactic Credits", "an experimental singularity core", "a Fleet Medal of Valor"],
}

TEMPLATES: Tuple[str, ...] = (
    (
        "In {place}, {core_action} and {goal}. "
        "Expect level {difficulty} challenges: {complication}. "
        "Reward: {reward}."
    ),
    (
        "Mission briefing — {place}: {core_action} to {goal}. "
        "Prepare for level {difficulty} challenges as {complication}. "
        "Reward: {reward}."
    ),
    (
        "Deploy to {place}, where you must {core_action} and {goal}. "
        "Intel warns of level {difficulty} challenges ({complication}). "
        "Reward: {reward}."
    ),
)

SlotTuple = Tuple[str, str, str, str]  # (place, goal, complication, reward)


class DiversityMissionGenerator:
    """Compositional quest generator using recency-penalized diversity sampling."""

    def __init__(self, rng: Optional[random.Random] = None) -> None:
        self._rng = rng or random.Random()
        self._used_combos: Dict[Tuple[str, int], Set[SlotTuple]] = {}
        self._recent_window: Dict[str, Deque[SlotTuple]] = {
            theme: deque(maxlen=3) for theme in VALID_THEMES
        }

    def _build_candidate_space(self, theme: str, difficulty: int) -> List[SlotTuple]:
        slots = THEME_SLOTS[theme]
        return list(
            product(
                slots["places"],  # type: ignore[arg-type]
                slots["goals"],  # type: ignore[arg-type]
                DIFFICULTY_COMPLICATIONS[difficulty],
                DIFFICULTY_REWARDS[difficulty],
            )
        )

    def _similarity_penalty(self, theme: str, candidate: SlotTuple) -> int:
        """Count shared attributes with the last 3 generated missions in this theme."""
        return sum(
            c_part == past_part
            for past in self._recent_window[theme]
            for c_part, past_part in zip(candidate, past)
        )

    def _select_diverse_candidate(self, theme: str, difficulty: int) -> SlotTuple:
        bucket = (theme, difficulty)
        candidates = self._build_candidate_space(theme, difficulty)
        used = self._used_combos.setdefault(bucket, set())

        # 1. Hard uniqueness filter: exclude already-served combinations
        unused = [c for c in candidates if c not in used]
        if not unused:
            used.clear()
            unused = candidates

        # 2. Soft diversity filter: minimize feature overlap with recent outputs
        min_penalty = min(self._similarity_penalty(theme, c) for c in unused)
        frontier = [
            c for c in unused if self._similarity_penalty(theme, c) == min_penalty
        ]

        # 3. Stochastic tie-breaking over the minimum-overlap frontier
        chosen = self._rng.choice(frontier)
        used.add(chosen)
        self._recent_window[theme].append(chosen)
        return chosen

    def generate(self, theme: str, difficulty: int) -> str:
        if not isinstance(theme, str) or theme.strip().lower() not in VALID_THEMES:
            raise ValueError(
                f"Invalid theme '{theme}'. Must be one of: {', '.join(VALID_THEMES)}."
            )
        if (
            isinstance(difficulty, bool)
            or not isinstance(difficulty, int)
            or not (MIN_DIFFICULTY <= difficulty <= MAX_DIFFICULTY)
        ):
            raise ValueError(
                f"Invalid difficulty '{difficulty}'. Must be an integer between 1 and 5."
            )

        clean_theme = theme.strip().lower()
        core_action = str(THEME_SLOTS[clean_theme]["core_action"])
        place, goal, complication, reward = self._select_diverse_candidate(
            clean_theme, difficulty
        )
        template = self._rng.choice(TEMPLATES)

        return template.format(
            place=place,
            core_action=core_action,
            goal=goal,
            difficulty=difficulty,
            complication=complication,
            reward=reward,
        )


_engine = DiversityMissionGenerator()


def generate_mission(theme: str, difficulty: int) -> str:
    """Public entry point matching the StarSprout specification."""
    return _engine.generate(theme, difficulty)