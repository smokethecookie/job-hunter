import json
import os
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"
APPLICATIONS_FILE = DATA_DIR / "applications.json"
DAYS_THRESHOLD = 7

# The dialog text and buttons are passed to AppleScript as arguments, never
# pasted into the script source, so quotes or code in a company name are
# shown as plain text instead of being run.
DIALOG_SCRIPT = """
on run argv
    set theMessage to item 1 of argv
    set theTitle to item 2 of argv
    set theButtons to items 3 thru -1 of argv
    display dialog theMessage with title theTitle buttons theButtons default button (count of theButtons)
    return button returned of result
end run
"""


def get_stale_applications():
    """Find applications marked "applied" at least DAYS_THRESHOLD days ago."""
    if not APPLICATIONS_FILE.exists():
        return []

    applications = json.loads(APPLICATIONS_FILE.read_text())
    stale = []

    now = datetime.now()
    for app in applications:
        if app["status"] != "applied":
            continue

        # Older entries have no applied_at, so fall back to when they were added.
        applied_date = datetime.fromisoformat(app.get("applied_at") or app["created_at"])
        days_since = (now - applied_date).days

        if days_since >= DAYS_THRESHOLD:
            app["days_since"] = days_since
            stale.append(app)

    return stale


def send_notification(title: str, message: str, actions: list[str]) -> str:
    """Show a macOS dialog and return the button that was clicked ("" if it failed or was closed)."""
    result = subprocess.run(
        ["osascript", "-e", DIALOG_SCRIPT, message, title, *actions],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"Dialog failed: {result.stderr.strip()}")
        return ""
    return result.stdout.strip()


def update_application(app_id: int, new_status: str):
    """Update application status."""
    applications = json.loads(APPLICATIONS_FILE.read_text())

    for app in applications:
        if app["id"] == app_id:
            app["status"] = new_status
            app["updated_at"] = datetime.now().isoformat()
            break

    fd, tmp = tempfile.mkstemp(dir=APPLICATIONS_FILE.parent, suffix=".tmp")
    with os.fdopen(fd, "w") as f:
        json.dump(applications, f, indent=2)
    os.replace(tmp, APPLICATIONS_FILE)


def main():
    stale = get_stale_applications()

    if not stale:
        print("No applications need follow-up.")
        return

    for app in stale:
        message = f"You applied to {app['company']} ({app['role']}) {app['days_since']} days ago. Any update?"

        response = send_notification(
            title="Job Hunter Reminder",
            message=message,
            actions=["Rejected", "Interviewing", "Snooze"]
        )

        if response == "Rejected":
            update_application(app["id"], "rejected")
            print(f"Marked {app['company']} as rejected")

        elif response == "Interviewing":
            update_application(app["id"], "interviewing")
            print(f"Marked {app['company']} as interviewing")

        elif response == "Snooze":
            print(f"Snoozed {app['company']}")

        else:
            print(f"No answer for {app['company']}, will ask again next run")


if __name__ == "__main__":
    main()
