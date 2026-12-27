"""Interactive first install or a private, noninteractive preview."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

if sys.version_info < (3, 11):
    sys.exit("Use Python 3.11 or newer.")

import card
import publish

ROOT = Path(__file__).resolve().parent
LABELS = ("Model shares", "Provider shares", "Cached input percentage", "Gold streak star")


def choose(yearly):
    choice = "year" if yearly else input(
        "Layout [Enter = yearly with providers, 90 = simple, c = custom]: "
    ).strip().lower()
    if choice in ("", "year"):
        return dict(window_days=365, show_models=False, show_providers=True,
                    show_cached_input=True, show_streak_star=True)
    if choice == "90":
        return dict(window_days=90, **dict.fromkeys(card.OPTIONS, False))
    if choice != "c":
        raise ValueError("Choose year, 90 or c.")
    days = input("Complete UTC days [90/365]: ").strip()
    if days not in ("90", "365"):
        raise ValueError("Choose 90 or 365 days.")
    for i, label in enumerate(LABELS, 1):
        print(i, label)
    picks = set(input("Extras (e.g. 2,3,4 or Enter for none): ").replace(",", " ").split())
    if not picks <= {"1", "2", "3", "4"}:
        raise ValueError("Choose extras by number from 1 through 4.")
    return dict(window_days=int(days), **{
        key: str(i) in picks for i, key in enumerate(card.OPTIONS, 1)
    })


def github():
    if not all(shutil.which(tool) for tool in ("git", "gh")):
        raise ValueError("Install Git and GitHub CLI, then run gh auth login.")
    def api(path):
        return json.loads(publish.run(ROOT, publish.GH, "api", "--hostname", "github.com", path))
    user = api("user")
    login = user["login"]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}", login) or type(user["id"]) is not int:
        raise ValueError("Unexpected GitHub account.")
    repo = f"{login}/{login}"
    details = api("repos/" + repo)
    if (details["full_name"] != repo or details["visibility"] != "public"
            or details["archived"] or not details["permissions"]["push"]):
        raise ValueError("Expected a writable public profile repository.")
    readme = api(f"repos/{repo}/readme")
    if readme["type"] != "file":
        raise ValueError("Create a profile README first.")
    if api(f"repos/{repo}/git/matching-refs/heads/{publish.BRANCH}"):
        raise ValueError("Activity branch already in use. Check the existing publisher.")
    return login, user["id"]


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--yearly", action="store_true", help="Use the yearly provider design")
    parser.add_argument("--preview-only", action="store_true", help="Skip all GitHub steps")
    args = parser.parse_args()
    config, account = ROOT / "card.toml", ROOT / "account.txt"
    if not args.preview_only and any(p.exists() for p in (config, account, ROOT / "status.json")):
        raise ValueError("Existing setup detected. See INSTALL.md for changes or use --preview-only.")
    options = choose(args.yearly)
    try:
        summary = card.fetch(card.yesterday(), options["window_days"])
        svg = card.render(summary, **options)
        publish.validate(svg)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        raise ValueError("Check T3 CLI access, recorded activity and UTC report compatibility (v6).") from None
    preview = ROOT / "preview.svg"
    preview.write_bytes(svg)
    print(f"Open your private preview: {preview.as_uri()}")
    if args.preview_only or input("Check GitHub for a first install? [y/N] ").strip().lower() != "y":
        return
    login, number = github()
    repo = f"{login}/{login}"
    print(f"Public destination: https://github.com/{repo} on branch {publish.BRANCH}")
    print("Past images remain public in Git history. Check for existing schedules first.")
    if input(f"After reviewing the preview, type {repo} to publish it: ").strip() != repo:
        print("Skipped publication.")
        return
    with config.open("x", encoding="utf-8") as f:
        for key, value in options.items():
            print(f"{key} = {str(value).lower()}", file=f)
    with account.open("x", encoding="utf-8") as f:
        print(login, number, file=f)
    subprocess.run([sys.executable, "-EsB", "publish.py", "--initial"], cwd=ROOT, check=True)
    print("Add this link to your profile README:")
    print(f"[![T3 Code activity over {options['window_days']} complete UTC days]"
          f"(https://raw.githubusercontent.com/{repo}/{publish.BRANCH}/{publish.FILE})]"
          "(https://github.com/mettavector/t3-token-activity-card)")
    print("For a morning T3 automation, follow INSTALL.md step 4. Daily command:")
    print(f'"{sys.executable}" -EsB "{ROOT / "publish.py"}" --daily')


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        sys.exit("Setup interrupted.")
    except (OSError, subprocess.SubprocessError, ValueError, KeyError) as error:
        sys.exit(str(error) if type(error) is ValueError else
                 "Setup stopped. Check file permissions, gh auth status and the profile README. "
                 "If settings were saved, follow INSTALL.md before retrying.")
