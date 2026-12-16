# StarSprout – Space Mission Generator

## Project Overview

StarSprout is a lightweight Python application that generates space-game missions based on a selected theme and difficulty level.

Users can choose from four mission themes:
- Exploration
- Intrigue
- Combat
- Rescue

The difficulty level ranges from 1 to 5.

The application provides a REST API built using FastAPI.

## Features

- Generate unique space mission descriptions.
- Support four different mission themes.
- Support difficulty levels from 1 to 5.
- Validate invalid themes and difficulty values.
- Return user-friendly error messages.
- Store the last five generated missions in memory.
- Retrieve mission history through a GET endpoint.

## Technologies Used

- Python
- FastAPI
- Uvicorn
- Pydantic

## Project Structure

```text
StarSprout/
│
├── main.py
├── mission_generator.py
├── test_generator.py
├── README.md
└── venv/
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd StarSprout
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

For Windows Command Prompt:

```bash
venv\Scripts\activate.bat
```

### 4. Install dependencies

```bash
pip install fastapi uvicorn
```

## Running the Application

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

Open the following URL in your browser:

```text
http://127.0.0.1:8000/docs
```

This opens the interactive Swagger API documentation.

## API Endpoints

### 1. Generate Mission

**Method:** POST

**Endpoint:**

```text
/generate-mission
```

Example request:

```json
{
  "theme": "exploration",
  "difficulty": 3
}
```

Example response:

```json
{
  "theme": "exploration",
  "difficulty": 3,
  "mission": "Navigate the asteroid field and discover a hidden space station. Complete level 3 challenges.",
  "message": "Mission generated successfully!"
}
```

### 2. Retrieve Last Five Missions

**Method:** GET

**Endpoint:**

```text
/last-missions
```

Returns the latest five generated missions.

### 3. Home Endpoint

**Method:** GET

**Endpoint:**

```text
/
```

Returns a welcome message.

## Input Validation

The application checks:
- Theme must be exploration, intrigue, combat, or rescue.
- Difficulty must be a number between 1 and 5.
- Both theme and difficulty are required.

Invalid inputs return HTTP 400 responses with descriptive error messages.

## Mission History

The application stores the last five generated missions in an in-memory list. When a sixth mission is generated, the oldest mission is removed.

**Note:** Mission history is temporary and resets when the application restarts.

## AI Usage Disclosure

ChatGPT was used as an AI-assisted development tool for guidance, code structure, debugging, and documentation. The implementation was tested locally, and the generated code was reviewed during development.

## Future Improvements

- Add a graphical user interface.
- Store mission history in a database.
- Add more mission themes and templates.
- Improve mission generation with more variations.

## Author

Developed as part of the AidenAI Launchbae Build Round assignment.
