from fastapi.testclient import TestClient
import pytest

from main import app, recent_missions
from mission_generator import DiversityMissionGenerator, generate_mission

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_history():
    recent_missions.clear()
    yield
    recent_missions.clear()


def test_generate_mission_exploration_level_3():
    mission = generate_mission("exploration", 3)
    assert "navigate the asteroid field" in mission
    assert "level 3 challenges" in mission


def test_diversity_generator_avoids_immediate_slot_overlap():
    gen = DiversityMissionGenerator()
    m1 = gen.generate("exploration", 3)
    m2 = gen.generate("exploration", 3)
    assert m1 != m2


def test_diversity_generator_exhausts_all_300_combos_before_repeat():
    gen = DiversityMissionGenerator()
    seen = {gen.generate("combat", 4) for _ in range(300)}
    assert len(seen) == 300


def test_post_generate_mission_intrigue_level_2():
    res = client.post(
        "/generate-mission",
        json={"theme": "intrigue", "difficulty": 2},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["theme"] == "intrigue"
    assert body["difficulty"] == 2
    assert "uncover the traitor" in body["mission"]
    assert "level 2 challenges" in body["mission"]


def test_post_generate_mission_invalid_inputs_returns_400():
    res = client.post(
        "/generate-mission",
        json={"theme": "unknown", "difficulty": 6},
    )
    assert res.status_code == 400
    error_msg = res.json()["error"]
    assert "Invalid theme" in error_msg
    assert "Invalid difficulty" in error_msg


def test_post_generate_mission_empty_inputs_returns_400():
    res = client.post(
        "/generate-mission",
        json={"theme": "", "difficulty": ""},
    )
    assert res.status_code == 400
    assert "required" in res.json()["error"].lower()


def test_get_last_missions_returns_only_latest_five():
    generated = []
    for i in range(6):
        res = client.post(
            "/generate-mission",
            json={"theme": "rescue", "difficulty": (i % 5) + 1},
        )
        assert res.status_code == 200
        generated.append(res.json()["mission"])

    hist = client.get("/last-missions")
    assert hist.status_code == 200
    missions = hist.json()["missions"]
    assert len(missions) == 5
    assert missions == generated[-5:]