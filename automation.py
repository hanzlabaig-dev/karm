
import json
import webbrowser
import argparse
import os

from pathlib import Path
from urllib.parse import urlparse


# Configuration directory
APPDATA = os.getenv("APPDATA")

if APPDATA:
    DEFAULT_CONFIG = Path(APPDATA) / "KARM" / "config.json"
else:
    DEFAULT_CONFIG = Path.home() / ".config" / "KARM" / "config.json"


# CLI Configuration
parser = argparse.ArgumentParser(
    description="KARM: Set it once. Get to work."
)

parser.add_argument(
    "command",
    nargs="?",
    choices=["open", "setup"],
    default="open",
    help="Command to execute."
)

parser.add_argument(
    "-c", "--config",
    type=str,
    default=None,
    help="Path to a custom configuration file."
)

args = parser.parse_args()


# Resolve configuration path
def get_config_path():
    if args.config:
        return Path(args.config).expanduser()

    return DEFAULT_CONFIG


# Validate URL
def is_valid_url(url):
    try:
        parsed = urlparse(url)

        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.netloc)
        )

    except ValueError:
        return False


# Load configuration
def load_config():
    config_path = get_config_path()

    if not config_path.exists():
        print("\nWelcome to KARM!")
        print("Let's configure your workspace for the first time.\n")
        setup()
        return None

    try:
        with config_path.open("r", encoding="utf-8") as file:
            config = json.load(file)

        if not isinstance(config, dict):
            raise ValueError("Configuration must be a JSON object.")

        websites = config.get("websites")

        if not isinstance(websites, list):
            raise ValueError("'websites' must be a list.")

        for url in websites:
            if not isinstance(url, str) or not is_valid_url(url):
                raise ValueError(f"Invalid website URL: {url}")

        return config

    except (json.JSONDecodeError, OSError, ValueError) as error:
        print(f"Configuration error: {error}")
        return None


# First-time setup / Reconfiguration
def setup():
    websites = []

    print("\nKARM Setup")
    print("Configure your regular work websites.\n")

    while True:
        url = input("Enter website URL (blank to finish): ").strip()

        if not url:
            break

        if not is_valid_url(url):
            print("Please enter a valid HTTP or HTTPS URL.")
            continue

        websites.append(url)

    if not websites:
        print("No websites added. Configuration not saved.")
        return

    config = {"websites": websites}
    config_path = get_config_path()

    try:
        config_path.parent.mkdir(parents=True, exist_ok=True)

        with config_path.open("w", encoding="utf-8") as file:
            json.dump(config, file, indent=4)

        print("\nConfiguration saved successfully!")

    except OSError as error:
        print(f"Could not save configuration: {error}")


# Automation engine
def automate():
    config = load_config()

    if config is None:
        return

    print("\nKARM is starting...\n")

    for url in config["websites"]:
        print(f"Opening: {url}")
        webbrowser.open_new_tab(url)

    print("\nYour workspace is ready!")


# Command execution
if args.command == "setup":
    setup()

elif args.command == "open":
    automate()
