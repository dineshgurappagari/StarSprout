
from fastapi.testclient import TestClient
from main import app
from mission_generator import generate_mission

client = TestClient(app)


def test_required_exploration_mission():
    mission = generate_mission("exploration", 3)

    assert "navigate the asteroid field" in mission.lower()
    assert "level 3 challenges" in mission.lower()


def test_valid_api_request():
    response = client.post(
        "/generate-mission",
        json={"theme": "intrigue", "difficulty": 2}
    )

    assert response.status_code == 200
    assert "mission" in response.json()


def test_invalid_theme():
    response = client.post(
        "/generate-mission",
        json={"theme": "adventure", "difficulty": 2}
    )

    assert response.status_code == 400


def test_invalid_difficulty():
    response = client.post(
        "/generate-mission",
        json={"theme": "exploration", "difficulty": 6}
    )

    assert response.status_code == 400


def test_empty_theme():
    response = client.post(
        "/generate-mission",
        json={"theme": "", "difficulty": 2}
    )

    assert response.status_code == 400


def test_mission_history():
    response = client.get("/last-missions")

    assert response.status_code == 200
    assert "missions" in response.json()
