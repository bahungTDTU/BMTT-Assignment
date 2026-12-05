"""Start, stop or inspect the local URS demo as one Compose project."""

import argparse
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("start", "stop", "status"))
    parser.add_argument("--project", help="Select a Compose project by name.")
    parser.add_argument("--env-file", type=Path, help="Use an existing demo environment file.")
    options = parser.parse_args()

    compose = ["docker", "compose", "-f", "compose.yaml"]
    if options.project:
        compose.extend(("--project-name", options.project))
    if options.env_file:
        compose.extend(("--env-file", str(options.env_file.resolve())))

    actions = {
        "start": (
            ("build", "setup", "web"),
            ("up", "-d", "--wait", "db"),
            ("run", "--rm", "--no-deps", "-T", "setup"),
            ("up", "-d", "--no-deps", "--wait", "web"),
            ("ps", "db", "web"),
        ),
        "stop": (("stop", "web", "db"),),
        "status": (("ps", "--all"),),
    }
    try:
        for action in actions[options.action]:
            subprocess.run([*compose, *action], cwd=ROOT, check=True)
    except FileNotFoundError:
        raise SystemExit("Install Docker with the Compose v2 plugin to run the demo.") from None
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.returncode) from None


if __name__ == "__main__":
    main()
