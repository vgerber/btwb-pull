import argparse
from pathlib import Path
from pull import run_pull
from transform import run_transform


def main():
    """Main entry point with action-based CLI."""
    parser = argparse.ArgumentParser(
        description="Beyond the Whiteboard data tools",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "action",
        choices=["pull", "transform"],
        help="Action to perform: 'pull' to fetch data, 'transform' to process data",
    )

    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("data"),
        help="Directory for storing data (default: data)",
    )

    # Pull-specific arguments
    parser.add_argument(
        "--member-id",
        type=str,
        default="",
        help="BTWB member ID (default: 645126)",
    )

    parser.add_argument(
        "--session-cookie",
        type=str,
        help="BTWB session cookie",
    )

    # Transform-specific arguments
    parser.add_argument(
        "--no-skip",
        action="store_true",
        help="Re-transform files that were already processed",
    )

    args = parser.parse_args()

    if args.action == "pull":
        run_pull(args.member_id, args.session_cookie, args.data_dir)
    elif args.action == "transform":
        run_transform(args)


if __name__ == "__main__":
    main()
