"""Create environment settings for an isolated local demo."""
import argparse
import os
from pathlib import Path
import secrets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", default=".env", type=Path)
    parser.add_argument("--port", type=int, default=8000)
    options = parser.parse_args()
    if not 1 <= options.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    try:
        with open(options.output, "x", encoding="utf-8", newline="\n",
                  opener=lambda path, flags: os.open(path, flags, 0o600)) as env_file:
            for name in ("URS_SECRET_KEY", "URS_OWNER_PASSWORD", "URS_APP_PASSWORD", "URS_DEMO_PASSWORD"):
                env_file.write(f"{name}={secrets.token_urlsafe(36)}\n")
            env_file.write(f"URS_PORT={options.port}\n")
    except FileExistsError:
        parser.error(f"{options.output} already exists. The existing file was kept.")
    print(f"Created {options.output}.")


if __name__ == "__main__":
    main()
