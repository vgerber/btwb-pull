import json
from pathlib import Path
from typing import Dict, Any
from .workout_parser import WorkoutDescriptionParser
from .result_parser import ResultParser


def transform_session(
    session_data: Dict[str, Any],
    parser: WorkoutDescriptionParser,
    result_parser: ResultParser,
) -> Dict[str, Any]:
    """Transform a single session by parsing its workout description."""
    # Remove old "movements" key if present
    if "movements" in session_data:
        del session_data["movements"]

    description = session_data.get("description", "")
    title = session_data.get("workout_title", "")
    result = session_data.get("result", "")

    if description:
        structured_workout = parser.parse(description, title, result)
        session_data["structured_workout"] = {
            "workout_type": structured_workout.workout_type,
            "duration": structured_workout.duration,
            "interval": structured_workout.interval,
            "movements": [
                {
                    "name": m.name,
                    "repetitions": m.repetitions,
                    "weight": m.weight,
                    "distance": m.distance,
                    "time": m.time,
                }
                for m in structured_workout.movements
            ],
        }

    # Parse result
    if result:
        structured_result = result_parser.parse(result)
        if structured_result:
            session_data["structured_result"] = structured_result

    return session_data


def run_transform(args):
    """Run the transform command to parse workout descriptions."""
    skip_processed = not args.no_skip
    data_dir = Path("data/sessions")

    if not data_dir.exists():
        print("No sessions directory found. Run 'pull' first.")
        return

    parser = WorkoutDescriptionParser()
    result_parser = ResultParser()
    processed = 0
    skipped = 0

    # Get all JSON files
    session_files = list(data_dir.glob("*.json"))

    for session_file in session_files:
        try:
            with open(session_file, "r", encoding="utf-8") as f:
                session_data = json.load(f)

            # Skip if already transformed (check for both old and new format)
            if skip_processed and (
                "structured_workout" in session_data or "movements" in session_data
            ):
                skipped += 1
                continue

            # Transform the session
            session_data = transform_session(session_data, parser, result_parser)

            # Save back to file
            with open(session_file, "w", encoding="utf-8") as f:
                json.dump(session_data, f, indent=2, ensure_ascii=False)

            processed += 1

            if processed % 10 == 0:
                print(f"Processed {processed} sessions...")

        except Exception as e:
            import traceback

            print(f"Error processing {session_file.name}: {e}")
            traceback.print_exc()

    print(f"\nTransform complete!")
    print(f"Processed: {processed}")
    print(f"Skipped: {skipped}")
    print(f"Total: {len(session_files)}")
