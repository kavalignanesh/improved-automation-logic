"""Fetch a small GitHub profile summary and save it as JSON."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from urllib.parse import quote

import requests


def fetch_profile(username: str, *, timeout: float = 10.0) -> dict[str, object]:
    """Return the public profile fields used by this example."""
    username = username.strip()
    if not username or any(character.isspace() for character in username) or "/" in username:
        raise ValueError("enter one GitHub username without spaces or slashes")
    if not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("timeout must be a finite number greater than zero")

    url = f"https://api.github.com/users/{quote(username, safe='')}"
    response = requests.get(
        url,
        headers={"Accept": "application/vnd.github+json"},
        timeout=timeout,
    )
    response.raise_for_status()

    try:
        data = response.json()
        result = {
            "Username": data["login"],
            "Followers": data["followers"],
            "Public Repos": data["public_repos"],
        }
    except (AttributeError, KeyError, TypeError) as error:
        raise ValueError("GitHub returned an unexpected profile response") from error
    return result


def save_profile(profile: dict[str, object], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(profile, indent=4) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fetch public GitHub profile statistics.")
    parser.add_argument("username", help="GitHub username to look up")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("output.json"),
        help="JSON output file (default: output.json)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=10.0,
        help="request timeout in seconds (default: 10)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        profile = fetch_profile(args.username, timeout=args.timeout)
        save_profile(profile, args.output)
    except (requests.exceptions.RequestException, OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(profile)
    print(f"Saved profile to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
