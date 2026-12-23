#!/usr/bin/env python3
"""What recurring work is due, worked out from the files each task leaves behind.

  python3 -I scripts/due.py                 every task: last run, next due, how to run it
  python3 -I scripts/due.py --hook          short form for the start of a Claude session: only
                                            what is due now or within two days
  python3 -I scripts/due.py --hook --daily  the same, but once per session per day and only when something
                                            is due; for the hook that runs on every message, so a session
                                            kept open for days still hears about it
  python3 -I scripts/due.py --done ID       record that a task ran today (for work that leaves
                                            no file, such as a follow-up review with nothing to send)
  python3 -I scripts/due.py --json          the same table as JSON

The schedule is cadence.json at the repository root. A cadence.local.json next to it, if present,
is merged on top: an entry with an existing id changes that task's fields ("enabled": true turns an
optional task on); an entry with a new id adds a private task. docs/Running-It.md explains them.

How "last run" is found, per evidence entry (the latest date across all of them wins):
  {"files": "glob"}                      a YYYY-MM-DD date in a matching file's name
  {"headings": "file.md", "match": "re"}  the newest full date in that file's "## " headings,
                                          only headings matching the regex if one is given
  {"committed": "path"}                  the date the file was last committed (or last changed,
                                          if it has changes not yet committed)
  {"csv": "file.csv", "column": "name"}  the newest date in that column
  {"next_due": "file.md", "pattern": "re"}  a due date written in a file (the regex's first group);
                                          used as the due date directly
plus any date recorded with --done, kept in jobs/cadence-log.json.

Due date: last run + "every" days. With "weekday", the task falls on that day: the first such day
after the last run, pushed out by (every - 7) days for tasks that run less often than weekly.
A task never run counts from the day the repository was set up (Profile.md's first commit, or
its file date), so a new user is not told on day one that every monthly task is late. Standard library only; nothing here touches the network.
"""
import argparse
import csv
import datetime as dt
import glob
import json
import os
import re
import select
import subprocess
import sys

DEFAULT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
MONTHS = {m: i for i, m in enumerate(
    "january february march april may june july august september october november december".split(), 1)}
MONTHS.update({m[:3]: i for m, i in list(MONTHS.items())})
ISO = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
LONG = re.compile(r"\b([A-Za-z]{3,9})\.?\s+(\d{1,2}),\s*(\d{4})\b")
SHORT = re.compile(r"\b([A-Za-z]{3,9})\.?\s+(\d{1,2})\b")
SOON_DAYS = 2


def dates_in(text, default_year=None):
    out = []
    for m in ISO.finditer(text):
        try:
            out.append(dt.date(*map(int, m.groups())))
        except ValueError:
            pass
    for m in LONG.finditer(text):
        mon = MONTHS.get(m.group(1).lower())
        if mon:
            try:
                out.append(dt.date(int(m.group(3)), mon, int(m.group(2))))
            except ValueError:
                pass
    if not out and default_year:
        for m in SHORT.finditer(text):
            mon = MONTHS.get(m.group(1).lower())
            if mon:
                try:
                    out.append(dt.date(default_year, mon, int(m.group(2))))
                except ValueError:
                    pass
    return out


def load_schedule(root):
    with open(os.path.join(root, "cadence.json")) as f:
        tasks = json.load(f)["tasks"]
    local = os.path.join(root, "cadence.local.json")
    if os.path.exists(local):
        with open(local) as f:
            extra = json.load(f).get("tasks", [])
        by_id = {t["id"]: t for t in tasks}
        for t in extra:
            if t["id"] in by_id:
                by_id[t["id"]].update(t)
            else:
                tasks.append(t)
    return [t for t in tasks if t.get("enabled", True)]


def load_log(root):
    p = os.path.join(root, "jobs", "cadence-log.json")
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return {}


def git_date(root, rel):
    try:
        dirty = subprocess.run(["git", "status", "--porcelain", "--", rel], cwd=root,
                               capture_output=True, text=True, timeout=10).stdout.strip()
        if not dirty:
            out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", rel], cwd=root,
                                 capture_output=True, text=True, timeout=10).stdout.strip()
            if out:
                return dt.date.fromisoformat(out)
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    p = os.path.join(root, rel)
    return dt.date.fromtimestamp(os.path.getmtime(p)) if os.path.exists(p) else None


def evidence_date(root, ev, today):
    """Return ("last", date) or ("due", date) or None."""
    if "files" in ev:
        found = []
        for p in glob.glob(os.path.join(root, ev["files"])):
            found += dates_in(os.path.basename(p))
        return ("last", max(found)) if found else None
    if "headings" in ev:
        p = os.path.join(root, ev["headings"])
        if not os.path.exists(p):
            return None
        rx = re.compile(ev["match"], re.I) if ev.get("match") else None
        found = []
        with open(p, encoding="utf-8") as f:
            for line in f:
                if line.startswith("## ") and (rx is None or rx.search(line)):
                    found += dates_in(line)
        found = [d for d in found if d <= today]
        return ("last", max(found)) if found else None
    if "committed" in ev:
        d = git_date(root, ev["committed"])
        return ("last", d) if d else None
    if "csv" in ev:
        p = os.path.join(root, ev["csv"])
        if not os.path.exists(p):
            return None
        found = []
        with open(p, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                found += dates_in(row.get(ev["column"]) or "")
        found = [d for d in found if d <= today]
        return ("last", max(found)) if found else None
    if "next_due" in ev:
        p = os.path.join(root, ev["next_due"])
        if not os.path.exists(p):
            return None
        with open(p, encoding="utf-8") as f:
            m = re.search(ev.get("pattern", r"Next due:?\**\s*(.+)"), f.read(), re.I)
        found = dates_in(m.group(1), today.year) if m else []
        return ("due", min(found)) if found else None
    raise ValueError(f"unknown evidence entry: {ev}")


def setup_date(root):
    try:
        out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%cs", "--", "Profile.md"], cwd=root,
                             capture_output=True, text=True, timeout=10).stdout.split()
        if out:
            return dt.date.fromisoformat(out[-1])
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    p = os.path.join(root, "Profile.md")
    return dt.date.fromtimestamp(os.path.getmtime(p)) if os.path.exists(p) else None


def due_after(last, every, weekday):
    if last is None:
        return None
    if not weekday:
        return last + dt.timedelta(days=every)
    target = WEEKDAYS.index(weekday.lower())
    start = last + dt.timedelta(days=max(every - 7, 0) + 1)
    return start + dt.timedelta(days=(target - start.weekday()) % 7)


def status(root, today):
    log = load_log(root)
    start = setup_date(root)
    rows = []
    for t in load_schedule(root):
        last, fixed_due = None, None
        for ev in t.get("evidence", []):
            r = evidence_date(root, ev, today)
            if r and r[0] == "last":
                last = max(last, r[1]) if last else r[1]
            elif r:
                fixed_due = r[1]
        if t["id"] in log:
            d = dt.date.fromisoformat(log[t["id"]])
            last = max(last, d) if last else d
        due = fixed_due or due_after(last or start, t.get("every", 7), t.get("weekday"))
        # A recorded run on or after a fixed due date means that round is done.
        if fixed_due and last and last >= fixed_due:
            due = due_after(last, t.get("every", 7), t.get("weekday"))
        if due is None:
            due = today
        days = (due - today).days
        state = "overdue" if days < 0 else "due today" if days == 0 else "due soon" if days <= SOON_DAYS else "ok"
        if last is None and fixed_due is None and state in ("overdue", "due today"):
            state = "never run"
        rows.append({"id": t["id"], "title": t["title"], "last": last.isoformat() if last else None,
                     "due": due.isoformat(), "days": days, "state": state,
                     "where": t.get("where", "anywhere"), "how": how(t), "why": t.get("why", "")})
    return rows


def how(t):
    if t.get("ask"):
        return f'say "{t["ask"]}"'
    if t.get("run"):
        return f"run `{t['run']}`"
    return ""


def hook_text(root, today):
    if not os.path.exists(os.path.join(root, "Profile.md")):
        return ("Recurring work: none yet. Profile.md does not exist, so this repository is not set up; "
                "say \"Help me set up this job search repository\" to start.")
    rows = status(root, today)
    now = sorted((r for r in rows if r["state"] in ("overdue", "due today", "never run")), key=lambda r: r["due"])
    soon = [r for r in rows if r["state"] == "due soon"]
    lines = [f"Recurring work (scripts/due.py, {today.isoformat()}):"]
    if not os.path.exists(os.path.join(root, "jobs", "target-roles.json")):
        lines.append("- SET UP: jobs/target-roles.json is missing, so the board sweep and the other searches have no "
                     "titles to look for and will stop. To do it, say \"Set my target roles\".")
    if not now and not soon:
        nxt = min(rows, key=lambda r: r["due"]) if rows else None
        lines.append(f"- Nothing due. Next: {nxt['title']} on {nxt['due']}." if nxt else "- No tasks scheduled.")
    for r in now[:5]:
        when = "never run" if r["state"] == "never run" else (
            f"due {r['due']}, {-r['days']} day{'s' if r['days'] < -1 else ''} late" if r["days"] < 0 else "due today")
        place = " (desktop app browser)" if r["where"] == "desktop" else ""
        lines.append(f"- DUE: {r['title']}: {when}. To do it, {r['how']}{place}.")
    if len(now) > 5:
        lines.append(f"- Also due: {'; '.join(r['title'] for r in now[5:])}. Run python3 -I scripts/due.py for the table.")
    for r in soon:
        lines.append(f"- Soon: {r['title']} on {r['due']}.")
    lines.append("Mention what is due at the start of your next reply, once. Do not start any of it unasked. "
                 "After a task that leaves no file is done, run: python3 -I scripts/due.py --done <id>")
    return "\n".join(lines)


def hook_session():
    """The session id Claude Code passes to a hook as JSON on standard input, or "" if there is none."""
    try:
        if sys.stdin is None or sys.stdin.isatty() or not select.select([sys.stdin], [], [], 2)[0]:
            return ""
        return str(json.loads(sys.stdin.read()).get("session_id") or "")
    except (OSError, ValueError, AttributeError):
        return ""


def first_today(root, session, today):
    """True the first time a session asks on a given day; remembers it in jobs/logs/reminder-shown.json."""
    p = os.path.join(root, "jobs", "logs", "reminder-shown.json")
    try:
        with open(p) as f:
            shown = json.load(f)
        shown = shown if isinstance(shown, dict) else {}
    except (OSError, ValueError):
        shown = {}
    day = today.isoformat()
    if shown.get(session) == day:
        return False
    shown = {k: v for k, v in shown.items() if v == day}
    shown[session] = day
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        json.dump(shown, f, indent=1)
    return True


def daily_text(root, session, today):
    """The reminder for a session's first message of the day, or "" when it was shown or nothing is due."""
    if not first_today(root, session, today) or not os.path.exists(os.path.join(root, "Profile.md")):
        return ""
    if not any(r["state"] in ("overdue", "due today", "never run") for r in status(root, today)):
        return ""
    return hook_text(root, today)


def table(rows):
    w = max(len(r["title"]) for r in rows) if rows else 10
    out = [f"{'Task':{w}}  {'Last run':10}  {'Next due':10}  Status      How"]
    for r in sorted(rows, key=lambda r: r["due"]):
        out.append(f"{r['title']:{w}}  {r['last'] or '-':10}  {r['due']:10}  {r['state']:10}  {r['how']}")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Show recurring work that is due.")
    ap.add_argument("--hook", action="store_true", help="short form for a session-start hook")
    ap.add_argument("--daily", action="store_true", help="with --hook: once per session per day, only if something is due")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("--done", metavar="ID", help="record that task ID ran (today, or --date)")
    ap.add_argument("--date", help="date for --done (YYYY-MM-DD)")
    ap.add_argument("--today", help=argparse.SUPPRESS)
    ap.add_argument("--root", default=DEFAULT_ROOT, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()

    if a.hook:
        try:
            session = hook_session()
            if a.daily:
                text = daily_text(a.root, session, today)
                if text:
                    print(text)
            else:
                print(hook_text(a.root, today))
                first_today(a.root, session, today)  # the first message need not repeat it
        except Exception as e:  # a broken schedule must never block a session from starting
            print(f"Recurring work: scripts/due.py could not read the schedule ({e}).")
        return 0

    if a.done:
        ids = {t["id"] for t in load_schedule(a.root)}
        if a.done not in ids:
            print(f"No task '{a.done}'. Tasks: {', '.join(sorted(ids))}", file=sys.stderr)
            return 2
        log = load_log(a.root)
        log[a.done] = (dt.date.fromisoformat(a.date) if a.date else today).isoformat()
        p = os.path.join(a.root, "jobs", "cadence-log.json")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            json.dump(dict(sorted(log.items())), f, indent=1)
            f.write("\n")
        print(f"Recorded {a.done} as run on {log[a.done]}.")
        return 0

    if not os.path.exists(os.path.join(a.root, "cadence.json")):
        print(f"No cadence.json in {a.root}.", file=sys.stderr)
        return 1
    rows = status(a.root, today)
    print(json.dumps(rows, indent=1) if a.json else table(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
