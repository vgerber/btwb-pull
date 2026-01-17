# BTWB Pull

Pull workout sessions from Beyond the Whiteboard and parse them into structured JSON.

## Installation

```bash
uv pip install -e .
```

## Usage

```bash
# Pull workout data from BTWB
uv run main.py pull

# Parse workout descriptions into structured format
uv run main.py transform

# Re-process all sessions
uv run main.py transform --no-skip
```

Sessions are saved to `data/sessions/` as `<session_id>_<date>.json`.

## Supported Workout Types

AMRAP, EMOM, FOR_TIME, SETS, TABATA, MAX_EFFORT, REMREPS

## Testing

```bash
uv run pytest tests/
```
