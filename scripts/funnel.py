#!/usr/bin/env python3
"""Career insights: your application funnel and outreach reply rates, by source, referral, and score.

Usage:
  python3 -I scripts/funnel.py                                    # jobs/pipeline.csv and jobs/outreach.csv
  python3 -I scripts/funnel.py --pipeline examples/jobs/pipeline.csv --outreach examples/jobs/outreach.csv
  python3 -I scripts/funnel.py --since 2026-01-01 --html jobs/funnel.html

Prints Markdown tables; --html also writes a self-contained page with bar charts and the same tables.

Inputs (headers in templates/pipeline-template.csv and templates/outreach-template.csv):
  pipeline.csv   one row per role seen. Stages: screened_out, not_pursued, prepared, applied, screen,
                 interview, offer, rejected, closed (the posting closed with no answer;
                 counted as applied only when applied_date is set), withdrawn.
                 Set stage to the furthest point reached and outcome_date to the date of the first
                 answer (screen invitation or rejection). Without outcome_date, days to answer is blank.
  outreach.csv   one row per message: sent_date, contact_type, company, channel, replied (yes/no),
                 reply_date. Names stay in outreach/log.md; this file holds counts only.

An "answer" is a screen, interview, offer, or rejection; a posting that closed with no word is not one.
Small numbers mislead: with fewer than ten applications in a group, read the counts, not the rates.
"""
import argparse
import html
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobdata as jd  # noqa: E402

POSITIVE = {"screen", "interview", "offer", "hired", "accepted"}
ANSWERED = POSITIVE | {"rejected"}
# "closed" is not here: a posting often closes before an application goes in. A closed role that was
# applied to still counts as applied through its applied_date.
APPLIED = ANSWERED | {"applied", "withdrawn"}


def score_band(s):
    try:
        s = int(float(s))
    except (TypeError, ValueError):
        return "unscored"
    for lo, label in [(90, "90+"), (80, "80-89"), (75, "75-79"), (65, "65-74")]:
        if s >= lo:
            return label
    return "under 65"


def pct(n, d):
    return f"{round(100 * n / d)}%" if d else ""


def med_days(pairs):
    days = [(b - a).days for a, b in pairs if a and b and b >= a]
    return round(statistics.median(days)) if days else ""


def applied(r):
    return (r.get("stage") or "").lower() in APPLIED or bool(r.get("applied_date"))


def group_table(rows, keyfn, order):
    groups = {}
    for r in rows:
        if applied(r):
            groups.setdefault(keyfn(r), []).append(r)
    out = []
    for g in [o for o in order if o in groups] + sorted(k for k in groups if k not in order):
        rs = groups[g]
        ans = [r for r in rs if r["stage"] in ANSWERED]
        pos = [r for r in rs if r["stage"] in POSITIVE]
        days = med_days((jd.parse_date(r.get("applied_date")), jd.parse_date(r.get("outcome_date"))) for r in ans)
        out.append([g, len(rs), len(ans), pct(len(ans), len(rs)), len(pos), pct(len(pos), len(rs)), days])
    return out


def outreach_table(rows, keyfn):
    groups = {}
    for r in rows:
        groups.setdefault(keyfn(r), []).append(r)
    out = []
    for g in sorted(groups, key=lambda g: (-len(groups[g]), g)):
        rs = groups[g]
        rep = [r for r in rs if (r.get("replied") or "").lower() in ("yes", "y", "true", "1")]
        days = med_days((jd.parse_date(r.get("sent_date")), jd.parse_date(r.get("reply_date"))) for r in rep)
        out.append([g, len(rs), len(rep), pct(len(rep), len(rs)), days])
    return out


GROUP_HEAD = ["Group", "Applied", "Answered", "Answer rate", "Screen or better", "Screen rate", "Median days to answer"]
OUT_HEAD = ["Group", "Sent", "Replied", "Reply rate", "Median days to reply"]


def build(pipeline, outreach, since):
    if since:
        d = jd.parse_date(since)
        pipeline = [r for r in pipeline if (jd.parse_date(r.get("found_date")) or d) >= d]
        outreach = [r for r in outreach if (jd.parse_date(r.get("sent_date")) or d) >= d]
    for r in pipeline:
        r["stage"] = (r.get("stage") or "").strip().lower()
    stages = [
        ("Roles seen", len(pipeline)),
        ("Scored", sum(1 for r in pipeline if (r.get("score") or "").strip())),
        ("Scored 75 or above", sum(1 for r in pipeline if score_band(r.get("score")) in ("90+", "80-89", "75-79"))),
        ("Package built", sum(1 for r in pipeline if (r.get("package") or "").strip() or r["stage"] in APPLIED | {"prepared"})),
        ("Applied", sum(1 for r in pipeline if applied(r))),
        ("Answered", sum(1 for r in pipeline if r["stage"] in ANSWERED)),
        ("Screen or better", sum(1 for r in pipeline if r["stage"] in POSITIVE)),
        ("Interview or better", sum(1 for r in pipeline if r["stage"] in POSITIVE - {"screen"})),
        ("Offer", sum(1 for r in pipeline if r["stage"] in {"offer", "hired", "accepted"})),
    ]
    sections = [
        ("By source", group_table(pipeline, lambda r: (r.get("source") or "unknown").lower(), [])),
        ("By referral", group_table(pipeline, lambda r: "referred" if (r.get("referral") or "").lower() == "yes" else "not referred",
                                    ["referred", "not referred"])),
        ("By fit score", group_table(pipeline, lambda r: score_band(r.get("score")), ["90+", "80-89", "75-79", "65-74", "under 65", "unscored"])),
        ("By level", group_table(pipeline, lambda r: jd.level(r.get("role")), jd.LEVELS)),
    ]
    out_sections = [
        ("Outreach by contact type", outreach_table(outreach, lambda r: (r.get("contact_type") or "unknown").lower())),
        ("Outreach by channel", outreach_table(outreach, lambda r: (r.get("channel") or "unknown").lower())),
    ] if outreach else []
    return stages, sections, out_sections


def markdown(stages, sections, out_sections):
    out = ["### Funnel", "", jd.md_table(["Stage", "Roles"], stages)]
    for title, rows in sections:
        out += ["", f"**{title}**", "", jd.md_table(GROUP_HEAD, rows) if rows else "No applications yet."]
    for title, rows in out_sections:
        out += ["", f"**{title}**", "", jd.md_table(OUT_HEAD, rows)]
    return "\n".join(out)


def bars(items, value_label, scale_max=None):
    """A single-series horizontal bar chart in SVG. items: [(label, value, shown text)]."""
    if not items:
        return ""
    width, label_w, row_h, bar_h = 640, 190, 34, 18
    top = scale_max or max(v for _, v, _ in items) or 1
    plot = width - label_w - 130
    h = row_h * len(items) + 8
    g = []
    for i, (label, v, shown) in enumerate(items):
        y = 4 + i * row_h
        w = max(2, plot * v / top) if v else 0
        tip = html.escape(f"{label}: {shown} {value_label}")
        g.append(f'<g class="row"><title>{tip}</title>'
                 f'<rect class="hit" x="0" y="{y}" width="{width}" height="{row_h}"/>'
                 f'<text class="lbl" x="{label_w - 10}" y="{y + row_h / 2 + 5}" text-anchor="end">{html.escape(label)}</text>'
                 + (f'<path class="bar" d="M{label_w},{y + 8} h{w - 4} a4,4 0 0 1 4,4 v{bar_h - 8} a4,4 0 0 1 -4,4 h-{w - 4} z"/>' if w >= 6 else
                    f'<rect class="bar" x="{label_w}" y="{y + 8}" width="{w}" height="{bar_h}"/>' if w else "")
                 + f'<text class="val" x="{label_w + w + 8}" y="{y + row_h / 2 + 5}">{html.escape(str(shown))}</text></g>')
    return (f'<svg viewBox="0 0 {width} {h}" role="img" aria-label="{html.escape(value_label)}" '
            f'style="width:100%;max-width:{width}px;height:auto">'
            f'<line class="axis" x1="{label_w}" y1="0" x2="{label_w}" y2="{h}"/>{"".join(g)}</svg>')


def html_table(head, rows):
    th = "".join(f"<th>{html.escape(h)}</th>" for h in head)
    trs = "".join("<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>"


def page(stages, sections, out_sections, since):
    parts = [f"<h2>Funnel</h2>{bars([(s, n, n) for s, n in stages], 'roles')}",
             "<details><summary>Table</summary>" + html_table(["Stage", "Roles"], stages) + "</details>"]
    for title, rows in sections:
        if not rows:
            continue
        chart = bars([(r[0], int(r[3].rstrip('%') or 0) if r[3] else 0, f"{r[3]} ({r[2]} of {r[1]})") for r in rows],
                     "of applications answered", 100)
        parts.append(f"<h2>{html.escape(title)}: answer rate</h2>{chart}{html_table(GROUP_HEAD, rows)}")
    for title, rows in out_sections:
        chart = bars([(r[0], int(r[3].rstrip('%') or 0) if r[3] else 0, f"{r[3]} ({r[2]} of {r[1]})") for r in rows],
                     "of messages replied to", 100)
        parts.append(f"<h2>{html.escape(title)}: reply rate</h2>{chart}{html_table(OUT_HEAD, rows)}")
    note = f" since {html.escape(since)}" if since else ""
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Job search funnel</title>
<style>
.viz-root {{ color-scheme: light; --surface-1: #ffffff; --text-primary: #191919; --text-secondary: #666666;
  --grid: #e3e3e3; --series-1: #257de0; --hover: #f2f2f2; }}
@media (prefers-color-scheme: dark) {{
  :root:where(:not([data-theme="light"])) .viz-root {{ color-scheme: dark; --surface-1: #191919;
    --text-primary: #efefef; --text-secondary: #9c9c9c; --grid: #3a3a3a; --series-1: #338ced; --hover: #262626; }} }}
:root[data-theme="dark"] .viz-root {{ color-scheme: dark; --surface-1: #191919; --text-primary: #efefef;
  --text-secondary: #9c9c9c; --grid: #3a3a3a; --series-1: #338ced; --hover: #262626; }}
body {{ margin: 0; }}
.viz-root {{ background: var(--surface-1); color: var(--text-primary); font: 15px/1.45 system-ui, sans-serif;
  padding: 24px 32px 48px; min-height: 100vh; box-sizing: border-box; }}
h1 {{ font-size: 22px; margin: 0 0 4px; }} h2 {{ font-size: 17px; margin: 32px 0 8px; }}
.sub {{ color: var(--text-secondary); margin: 0 0 8px; }}
svg text {{ fill: var(--text-primary); font-size: 13px; }} svg .val {{ fill: var(--text-secondary); }}
.bar {{ fill: var(--series-1); }} .axis {{ stroke: var(--grid); }} .hit {{ fill: transparent; }}
.row:hover .hit {{ fill: var(--hover); }}
table {{ border-collapse: collapse; margin-top: 8px; font-size: 14px; }}
th, td {{ border-bottom: 1px solid var(--grid); padding: 4px 12px 4px 0; text-align: left; }}
th {{ color: var(--text-secondary); font-weight: 600; }}
summary {{ color: var(--text-secondary); cursor: pointer; }}
</style></head>
<body><div class="viz-root">
<h1>Job search funnel</h1>
<p class="sub">From jobs/pipeline.csv and jobs/outreach.csv{note}. An answer is a screen, interview, offer, or rejection. With fewer than ten applications in a group, read the counts, not the rates.</p>
{''.join(parts)}
</div></body></html>
"""


def main():
    ap = argparse.ArgumentParser(description="Funnel and outreach rates from the pipeline and outreach CSVs.")
    ap.add_argument("--pipeline", default=jd.path("jobs", "pipeline.csv"))
    ap.add_argument("--outreach", default=jd.path("jobs", "outreach.csv"))
    ap.add_argument("--since", help="only roles found, and messages sent, on or after this date (YYYY-MM-DD)")
    ap.add_argument("--html", help="also write a self-contained HTML report to this path")
    a = ap.parse_args()
    pipeline = jd.read_csv(a.pipeline)
    if not pipeline:
        sys.exit(f"No rows in {a.pipeline}. Start one from templates/pipeline-template.csv.")
    stages, sections, out_sections = build(pipeline, jd.read_csv(a.outreach), a.since)
    print(markdown(stages, sections, out_sections))
    if a.html:
        with open(a.html, "w", encoding="utf-8") as f:
            f.write(page(stages, sections, out_sections, a.since))
        print(f"\nHTML report written to {a.html}", file=sys.stderr)


if __name__ == "__main__":
    main()
