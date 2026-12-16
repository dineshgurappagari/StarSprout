# StarSprout – Space Mission Generator

## Project Overview

StarSprout is a lightweight Python web application and REST API built with FastAPI that helps game designers generate varied, player-ready space missions on demand based on a selected theme and difficulty level.

Users can choose from four mission themes:
- **Exploration**
- **Intrigue**
- **Combat**
- **Rescue**

The difficulty level ranges from **1 to 5**, scaling both the mission complications and rewards.

## Features

- Generate unique, non-repetitive space mission descriptions using compositional slot factorization and recency-penalized diversity sampling.
- Support four mission themes (`exploration`, `intrigue`, `combat`, `rescue`) with fixed theme invariants (`navigate the asteroid field`, `uncover the traitor`, `break the enemy blockade`, `answer the distress call`).
- Scale mission complications and rewards across difficulty levels `1` to `5`.
- Interactive **Mission Command** web UI (`index.html`) plus auto-generated Swagger API docs (`/docs`).
- Strict input validation returning HTTP `400` responses with descriptive error messages for invalid, missing, or empty fields.
- Store the last five generated missions in an in-memory bounded queue (`collections.deque(maxlen=5)`) and expose them via `GET /last-missions`.
- Automated unit and API integration tests using `pytest`.

## How the Selection Logic Works

Instead of selecting randomly from a small list of static sentences—which often repeats locations or hazards back-to-back—`mission_generator.py` uses a four-stage compositional pipeline:

1. **Compositional Slot Factorization:** Each mission combines one fixed theme core action with four variable slots (`Place × Goal × Complication × Reward`), producing `5 × 5 × 4 × 3 = 300` unique combinations per `(theme, difficulty)` tier (`6,000` unique combinations across the app, and `18,000` phrased variations across 3 sentence templates).
2. **Hard Deduplication (`_used_combos`):** Tracks served combinations per `(theme, difficulty)` tier in a `set` so no exact mission repeats until all 300 combinations for that tier are exhausted.
3. **Recency-Penalized Diversity Scoring (`_similarity_penalty`):** Scores every unused candidate against a 3-mission sliding window (`deque(maxlen=3)`) for that theme by counting shared attributes (`place`, `goal`, `complication`, `reward`).
4. **Minimum-Overlap Frontier Sampling:** Filters candidates down to the lowest-overlap tier and randomly picks from that frontier, balancing novelty with unpredictability.

## Technologies Used

- Python 3.11+
- FastAPI
- Uvicorn
- Pydantic
- Pytest & HTTPX

## Project Structure

```text
StarSprout/
├── .gitignore
├── index.html
├── main.py
├── mission_generator.py
├── README.md
├── requirements.txt
└── tests/
    └── test_missions.py
