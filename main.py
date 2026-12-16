from collections import deque
from pathlib import Path
from typing import Any, Deque, Dict

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from mission_generator import (
    MAX_DIFFICULTY,
    MIN_DIFFICULTY,
    VALID_THEMES,
    generate_mission,
)

app = FastAPI(title="StarSprout Quest Generator", version="1.0.0")
recent_missions: Deque[str] = deque(maxlen=5)


class MissionRequest(BaseModel):
    theme: Any = "exploration"
    difficulty: Any = 3


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=400,
        content={"error": "Invalid or malformed JSON request body."},
    )


@app.get("/", response_class=HTMLResponse)
async def serve_ui() -> HTMLResponse:
    html_path = Path(__file__).parent / "index.html"
    return HTMLResponse(content=html_path.read_text(encoding="utf-8"))


@app.get("/health")
async def health_check() -> JSONResponse:
    return JSONResponse(
        status_code=200,
        content={"status": "online", "themes": list(VALID_THEMES)},
    )


@app.post("/generate-mission")
async def create_mission(payload: MissionRequest) -> JSONResponse:
    raw_theme = payload.theme
    raw_diff = payload.difficulty

    theme_missing = raw_theme is None or (
        isinstance(raw_theme, str) and raw_theme.strip() == ""
    )
    diff_missing = raw_diff is None or (
        isinstance(raw_diff, str) and raw_diff.strip() == ""
    )

    if theme_missing and diff_missing:
        return JSONResponse(
            status_code=400,
            content={"error": "Both 'theme' and 'difficulty' fields are required."},
        )
    if theme_missing:
        return JSONResponse(
            status_code=400,
            content={"error": "The 'theme' field is required."},
        )
    if diff_missing:
        return JSONResponse(
            status_code=400,
            content={"error": "The 'difficulty' field is required."},
        )

    errors = []
    clean_theme = raw_theme.strip().lower() if isinstance(raw_theme, str) else ""
    if clean_theme not in VALID_THEMES:
        errors.append(
            f"Invalid theme '{raw_theme}'. Allowed themes: {', '.join(VALID_THEMES)}."
        )

    difficulty_val = None
    if isinstance(raw_diff, bool):
        errors.append("Invalid difficulty. Must be an integer between 1 and 5.")
    else:
        try:
            difficulty_val = int(raw_diff)
            if not (MIN_DIFFICULTY <= difficulty_val <= MAX_DIFFICULTY):
                errors.append(
                    f"Invalid difficulty '{raw_diff}'. Must be between 1 and 5."
                )
        except (TypeError, ValueError):
            errors.append(
                f"Invalid difficulty '{raw_diff}'. Must be an integer between 1 and 5."
            )

    if errors:
        return JSONResponse(status_code=400, content={"error": " ".join(errors)})

    mission_text = generate_mission(clean_theme, difficulty_val)  # type: ignore[arg-type]
    recent_missions.append(mission_text)

    return JSONResponse(
        status_code=200,
        content={
            "theme": clean_theme,
            "difficulty": difficulty_val,
            "mission": mission_text,
        },
    )


@app.get("/last-missions")
async def get_last_missions() -> JSONResponse:
    missions = list(recent_missions)
    return JSONResponse(
        status_code=200,
        content={"count": len(missions), "missions": missions},
    )