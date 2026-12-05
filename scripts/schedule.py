#!/usr/bin/env python3
"""Install, show, or remove the weekly jobs that need no Claude session.

  python3 -I scripts/schedule.py               list what can run unattended, and whether it is installed
  python3 -I scripts/schedule.py show ID       print the job file or crontab line, change nothing
  python3 -I scripts/schedule.py install ID    install it (macOS: a LaunchAgent; Linux: prints the
                                               crontab line for you to add with `crontab -e`)
  python3 -I scripts/schedule.py remove ID     uninstall it (macOS)

Only tasks in cadence.json with a "headless" command qualify; today that is the board sweep, which
reads public job boards and writes files in jobs/. Everything that scores, writes to people, or
needs a signed-in browser stays with you and Claude; scripts/due.py reminds you when it is due.

The job runs at --hour (default 7) on the task's weekday. A Mac that is asleep then runs it when it
wakes. On macOS, a repository inside Documents, Desktop, or Downloads cannot be read by a
LaunchAgent without Full Disk Access; keep the repository elsewhere (for example ~/GitHub).
"""
import argparse
import json
import os
import platform
import plistlib
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WEEKDAYS = ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]  # launchd and cron: 0 = Sunday


def tasks():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import due  # noqa: E402
    return {t["id"]: t for t in due.load_schedule(ROOT) if t.get("headless")}


def label(tid):
    repo = re.sub(r"[^a-z0-9]+", "-", os.path.basename(ROOT).lower()).strip("-")
    return f"local.jobsearch.{repo}.{tid}"


def plist_path(tid):
    return os.path.expanduser(f"~/Library/LaunchAgents/{label(tid)}.plist")


def python():
    # The stable system path survives Xcode or Homebrew moving; fall back to whatever runs this script.
    return "/usr/bin/python3" if os.path.exists("/usr/bin/python3") else sys.executable


def command(t):
    return os.path.join(ROOT, t["headless"])


def plist(t, hour):
    return {
        "Label": label(t["id"]),
        "ProgramArguments": ["/bin/sh", command(t)],
        "WorkingDirectory": ROOT,
        "EnvironmentVariables": {"PYTHON": python(), "PATH": "/usr/bin:/bin:/usr/sbin:/sbin:/usr/local/bin:/opt/homebrew/bin"},
        "StartCalendarInterval": {"Weekday": WEEKDAYS.index(t.get("weekday", "monday").lower()), "Hour": hour, "Minute": 0},
        "StandardOutPath": os.path.join(ROOT, "jobs", "logs", f"{t['id']}.out"),
        "StandardErrorPath": os.path.join(ROOT, "jobs", "logs", f"{t['id']}.err"),
    }


def cron_line(t, hour):
    day = WEEKDAYS.index(t.get("weekday", "monday").lower())
    return f"0 {hour} * * {day} PYTHON={python()} /bin/sh '{command(t)}' >/dev/null 2>&1"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Schedule the jobs that run without Claude.")
    ap.add_argument("action", nargs="?", choices=["list", "show", "install", "remove"], default="list")
    ap.add_argument("id", nargs="?")
    ap.add_argument("--hour", type=int, default=7, help="hour of day to run (default 7)")
    a = ap.parse_args(argv)
    ts = tasks()
    mac = platform.system() == "Darwin"

    if a.action == "list":
        if not ts:
            print("No task in cadence.json has a \"headless\" command.")
        for tid, t in ts.items():
            installed = os.path.exists(plist_path(tid)) if mac else None
            state = "installed" if installed else "not installed" if installed is False else "check `crontab -l`"
            print(f"{tid:14} {t['title']} - {t.get('weekday', 'Monday')}s at {a.hour}:00 - {state}")
        return 0

    if a.id not in ts:
        print(f"Unknown or not schedulable: {a.id}. Choices: {', '.join(ts) or 'none'}", file=sys.stderr)
        return 2
    t = ts[a.id]
    os.makedirs(os.path.join(ROOT, "jobs", "logs"), exist_ok=True)

    if not mac:
        if a.action == "remove":
            print("Remove the line from your crontab with `crontab -e`.")
        else:
            print("Add this line with `crontab -e`:\n")
            print(cron_line(t, a.hour))
        return 0

    p = plist_path(a.id)
    body = plistlib.dumps(plist(t, a.hour)).decode()
    if a.action == "show":
        print(f"{p}\n\n{body}")
        return 0
    domain = f"gui/{os.getuid()}"
    if a.action == "install":
        if re.search(r"/(Documents|Desktop|Downloads)(/|$)", ROOT):
            print("Warning: this repository is under Documents, Desktop, or Downloads; macOS will block the job "
                  "from reading it unless Python has Full Disk Access.", file=sys.stderr)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        subprocess.run(["launchctl", "bootout", domain, p], capture_output=True)
        with open(p, "w") as f:
            f.write(body)
        r = subprocess.run(["launchctl", "bootstrap", domain, p], capture_output=True, text=True)
        if r.returncode != 0:
            print(f"Wrote {p} but launchctl refused it: {r.stderr.strip()}", file=sys.stderr)
            return 1
        print(f"Installed: {t['title']} runs {t.get('weekday', 'Monday')}s at {a.hour}:00.\n"
              f"Job file: {p}\nLog: jobs/logs/weekly-sweep.log\nRun it now: launchctl kickstart {domain}/{label(a.id)}")
        return 0
    if a.action == "remove":
        subprocess.run(["launchctl", "bootout", domain, p], capture_output=True)
        if os.path.exists(p):
            os.remove(p)
        print(f"Removed {label(a.id)}.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
