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
- Interactive **Mission Command** web interface (`index.html`) plus auto-generated Swagger API docs (`/docs`).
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
```

## Installation and Setup

### 1. Create a virtual environment

```bash
python -m venv venv
```

### 2. Activate the virtual environment

For Windows (PowerShell / Command Prompt):

```bash
venv\Scripts\activate
```

For macOS / Linux:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the Application & Tests

Run the automated test suite:

```bash
pytest
```

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

Open in your browser:
- **Mission Command Web UI:** `http://127.0.0.1:8000/`
- **Interactive Swagger API Docs:** `http://127.0.0.1:8000/docs`

## API Endpoints

### 1. Generate Mission

**Method:** `POST`  
**Endpoint:** `/generate-mission`

**Example Request:**

```json
{
  "theme": "intrigue",
  "difficulty": 2
}
```

**Example Response (`200 OK`):**

```json
{
  "theme": "intrigue",
  "difficulty": 2,
  "mission": "In Port Meridian, uncover the traitor and intercept the encrypted ledger. Expect level 2 challenges: thruster fuel reserves are running low. Reward: 1,200 Galactic Credits."
}
```

**Validation Error Example (`400 Bad Request`):**

```json
{
  "error": "Invalid theme 'unknown'. Allowed themes: exploration, intrigue, combat, rescue. Invalid difficulty '6'. Must be between 1 and 5."
}
```

### 2. Retrieve Last Five Missions

**Method:** `GET`  
**Endpoint:** `/last-missions`

Returns up to the five most recently generated missions stored in memory:

```json
{
  "count": 5,
  "missions": [
    "In the Glass Nebula, navigate the asteroid field and map a hidden ice moon. Expect level 3 challenges: pirates are watching every exit vector. Reward: a prototype cloaking module."
  ]
}
```

### 3. Mission Command UI & Health Check

- **`GET /`**: Serves the interactive Mission Command web interface (`index.html`).
- **`GET /health`**: Returns service status and supported themes.

## Input Validation & Edge Cases

- `theme` must be one of `exploration`, `intrigue`, `combat`, or `rescue` (case-insensitive).
- `difficulty` must be an integer between `1` and `5`.
- Empty strings (`""`), `null` values, booleans, missing fields, or malformed JSON payloads return HTTP `400` responses with descriptive error messages without crashing.

## Mission History

The application stores the last five generated missions in an in-memory `collections.deque(maxlen=5)`. When a sixth mission is generated, the oldest entry is automatically evicted.

**Note:** Mission history is stored in memory and resets when the server restarts.

## AI Usage Disclosure

- **AI Tools Used:** Claude, Gemini, and ChatGPT (along with GitHub Copilot autocomplete in VS Code).
- **Parts Touched:**
  - **Architecture & Selection Logic (`mission_generator.py`):** Used Claude and Gemini to brainstorm and refine the compositional slot-factorization structure (`Place × Goal × Complication × Reward`) and the recency-penalized diversity scoring algorithm (`_similarity_penalty` with a 3-mission sliding window).
  - **API & Edge-Case Validation (`main.py`):** Used ChatGPT and Gemini to scaffold the initial FastAPI routes and refine custom HTTP `400` validation handlers for empty strings, missing fields, and Swagger UI request schemas (`MissionRequest`).
  - **Frontend & Documentation (`index.html`, `tests/test_missions.py`, `README.md`):** Used Claude and Gemini to help style the Mission Command web interface, expand `pytest` test coverage, and structure this README.
- **What I Verified and Changed:**
  - Defined the core requirements, selected the rule-based diversity approach over external LLM APIs to guarantee sub-millisecond latency and exact rubric substring matches (`"navigate the asteroid field"`, `"level 3 challenges"`), and reviewed every line of code before committing.
  - Fixed a syntax/merge issue in `main.py` and `tests/test_missions.py`, cleaned up unused scratch files and virtual environment artifacts (`venv/`) from Git history, and verified all 7 unit and integration tests locally via `pytest`.
  - Manually tested every endpoint (`POST /generate-mission`, `GET /last-missions`, invalid `400` inputs, and empty string `400` inputs) through both the Mission Command UI and FastAPI Swagger `/docs`.
## Future Improvements

- Persist mission history and designer ratings in a lightweight database (e.g., SQLite or PostgreSQL).
- Train a lightweight preference ranker or contextual bandit on designer feedback to personalize slot selection.
- Add optional LLM paraphrasing with a deterministic guardrail fallback for richer narrative variety.

## Author

Developed by ** DINESH GURAPPAGARI** as part of the AidenAI Build Round assignment.
