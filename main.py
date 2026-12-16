
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from mission_generator import generate_mission
from fastapi.responses import FileResponse

# Create FastAPI application
app = FastAPI(
    title="StarSprout Mission Generator",
    description="Generate space-game missions based on theme and difficulty.",
    version="1.0.0"
)


# Define the request format
class MissionRequest(BaseModel):
    theme: str | None = None
    difficulty: int | str | None = None


# Store generated missions
mission_history = []


# API endpoint to generate missions

@app.post("/generate-mission")
def create_mission(request: MissionRequest):

    if (
        request.theme is None
        or not request.theme.strip()
        or request.difficulty is None
        or request.difficulty == ""
    ):
        raise HTTPException(
            status_code=400,
            detail="Both theme and difficulty are required."
        )

    try:
        difficulty = int(request.difficulty)
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=400,
            detail="Difficulty must be a number between 1 and 5."
        )

    try:
        mission = generate_mission(request.theme, difficulty)

        mission_history.append(mission)

        if len(mission_history) > 5:
            mission_history.pop(0)

        return {
            "theme": request.theme,
            "difficulty": difficulty,
            "mission": mission,
            "message": "Mission generated successfully!"
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# API endpoint to retrieve last 5 missions
@app.get("/last-missions")
def get_last_missions():

    return {
        "total": len(mission_history),
        "missions": mission_history
    }


# Home endpoint
@app.get("/")
def home():
    return FileResponse("index.html")
