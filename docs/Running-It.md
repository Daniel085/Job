# Running it week to week

A job search is mostly recurring work: sweep, score, follow up, and once a month step back. This repository keeps that schedule for you. You do not need to remember any of it; you need to know what happens on its own, what Claude will remind you about, and what always waits for you.

## What happens on its own

**Every Claude session starts by checking what is due.** `.claude/settings.json` runs `scripts/due.py --hook` when a session starts. It reads the schedule in `cadence.json`, looks at the files each task leaves behind (snapshots, dated tracker sections, the outreach log), and tells Claude what is due or late. Claude mentions it once at the start of its first reply and does not start any of it until you ask. A session you keep open for days hears it too: a second hook checks with your first message of each day and says something only when a task is due.

A task you have never run counts from the day you set the repository up, so the first session after setup is not a list of monthly tasks marked late.

There is nothing to keep up: a task counts as done when its output exists. The follow-up review is the exception, since one sent message is not a review; Claude records it each time with `python3 -I scripts/due.py --done follow-ups`.

**The board sweep can run without you.** It looks for the titles in `jobs/target-roles.json` and only reads public job boards, so it is the one task that is safe to run unattended. Install it once:

```bash
python3 -I scripts/schedule.py install board-sweep
```

On a Mac that adds a LaunchAgent that runs `scripts/weekly-sweep.sh` every Monday at 7:00 (a Mac asleep at 7 runs it when it wakes). It writes the postings to `jobs/sweep-latest.json`, a dated snapshot to `jobs/snapshots/`, the week's hiring signals to `jobs/hiring-signals-latest.md`, anything new on your watched careers pages to `jobs/watchlist-latest.json`, the postings your tracker does not have yet to `jobs/untracked-latest.txt`, and a line for each step to `jobs/logs/weekly-sweep.log`. With no `jobs/target-roles.json` it stops and logs a failure instead of searching for the wrong job, and the session reminder says the file is missing. On Linux the same command prints a crontab line to add. `python3 -I scripts/schedule.py remove board-sweep` takes it out. Keep the repository outside Documents, Desktop, and Downloads, or macOS will block the job from reading it.

If more than half of the boards cannot be reached, usually because the computer has just woken and is not online yet, the sweep tries again twice, five minutes apart. If that fails too it logs a failure and writes no snapshot, so the sweep stays on the list as overdue instead of passing for a week with no postings.

Without it, the sweep is simply one more item the session reminder lists on Mondays.

## The schedule

| Task | How often | You say or run | Needs |
|---|---|---|---|
| Board sweep | Weekly, Monday | runs on its own once installed; otherwise `scripts/weekly-sweep.sh` | nothing |
| Weekly round: score and record new postings | Weekly, Monday | "Run this week's round" | any Claude Code session |
| Follow-up review | Weekly, Wednesday | "Review email and LinkedIn for follow-ups" | desktop app (browser), email connector |
| LinkedIn tracker and standing searches | Every two weeks, Tuesday | "Check LinkedIn" | desktop app's browser, signed in to LinkedIn |
| Discovery re-run from the seed patterns | Every three weeks, Thursday | "Run the discovery search again" | any session |
| Funnel review | Monthly | `python3 -I scripts/funnel.py --html jobs/funnel.html` | `jobs/pipeline.csv` |
| Gap study | Monthly | "Run the gap study" | a tracker with fit analyses |
| Resume interview | Monthly | "Interview me about [role]" | any session |
| LinkedIn profile check | Quarterly, and after a role ends | "Check my LinkedIn profile" | desktop app's browser |

To see the whole table with last-run and due dates at any time:

```bash
python3 -I scripts/due.py
```

The weekly round starts from `scripts/untracked.py` (every posting the sources found that the tracker does not have yet, with no date window) and covers the sweep's finds (`jobs/sweep-latest.json`), the watched careers pages (`scripts/careers-watch.py`), the hiring signals, and any LinkedIn results, scored against `Profile.md` and recorded in the tracker under a heading such as `## Weekly round, December 13, 2026`. The words "Weekly round" and the date are what tell `due.py` the round ran; a role added on its own under another heading does not count.

The work is spread over the week on purpose. With every task on one day, missing that day makes the whole week late.

## What always waits for you

The schedule never sends, applies, posts, or spends anything. These stay yours however much else is automated:

- Every message, connection request, or InMail: Claude drafts, you approve the exact text.
- Every application: Claude fills the form up to Submit; you upload files, answer disclosures, and submit.
- Every claim in a resume or letter: approved in the claims review before a PDF is rendered.
- Every change to `Profile.md`: shown to you first.
- Anything with a cost, such as a LinkedIn InMail credit.

## Changing the schedule

Do not edit `cadence.json` for personal changes; it is the shared default and later template updates may change it. Put yours in `cadence.local.json` at the repository root instead. An entry with an existing id changes that task; an entry with a new id adds one:

```json
{
  "tasks": [
    {"id": "board-sweep", "weekday": "Friday"},
    {"id": "linkedin-search", "every": 7},
    {"id": "profile-check", "enabled": false},
    {
      "id": "friend-sweep",
      "title": "Role sweep for a friend",
      "every": 7,
      "weekday": "Friday",
      "ask": "Run the sweep for my friend",
      "evidence": [{"next_due": "network/friend-sweep.md"}]
    }
  ]
}
```

Fields: `every` (days), `weekday` (the task falls on that day), `where` (`anywhere` or `desktop`), `ask` (what to say to Claude) or `run` (a command), `headless` (a command `schedule.py` may run unattended; keep it to work that only reads public data), `enabled`, and `evidence`. Evidence tells `due.py` when the task last ran:

| Evidence | Last run is |
|---|---|
| `{"files": "jobs/profile-check-*.md"}` | the newest YYYY-MM-DD date in a matching file name |
| `{"headings": "jobs/Similar-Job-Postings.md", "match": "linkedin"}` | the newest full date in that file's `## ` headings that match |
| `{"committed": "jobs/gap-study.md"}` | the date the file was last committed or changed |
| `{"csv": "jobs/outreach.csv", "column": "sent_date"}` | the newest date in that column |
| `{"next_due": "file.md", "pattern": "Next due:?\\**\\s*(.+)"}` | not a last run: a due date written in the file, used as is |

A date recorded with `due.py --done` counts too. If you move the board sweep's weekday, run `schedule.py install board-sweep` again so the job follows.

## Turning it off

- The reminder: remove the `SessionStart` entry (start of a session) or the `UserPromptSubmit` entry (first message of the day) from `.claude/settings.json`.
- The unattended sweep: `python3 -I scripts/schedule.py remove board-sweep`.
- One task: `{"id": "...", "enabled": false}` in `cadence.local.json`.
