#!/usr/bin/env python3
"""Summarise an Ops Tracker backup (.json) for a day, week or month.

Uses the same rules as the app (assets/tracker.html):
  - voided records are ignored
  - cargo totals count Completed lifts only; Pending = planned; Cancelled listed apart
  - a Completed lift with no weight is counted as a lift but NOT in weight totals,
    and is reported as missing — weights are never estimated
  - personnel totals count Arrived transfers only (arrival confirmed);
    Departed = in transit; Scheduled = planned
  - weights are stored in kg (wKg); tonnes = kg / 1000

Usage:
  python summarize_backup.py backup.json --period daily   --date 2026-12-16
  python summarize_backup.py backup.json --period weekly  --date 2026-12-16   # Mon-Sun week containing date
  python summarize_backup.py backup.json --period monthly --date 2026-12-01
  add --json to get machine-readable output instead of Markdown.
"""
import argparse, calendar, datetime as dt, json, sys
from collections import defaultdict

def period(kind, d):
    day = dt.date.fromisoformat(d)
    if kind == "daily":
        return day, day
    if kind == "weekly":
        a = day - dt.timedelta(days=day.weekday())
        return a, a + dt.timedelta(days=6)
    a = day.replace(day=1)
    return a, a.replace(day=calendar.monthrange(a.year, a.month)[1])

def cargo_stats(rows):
    s = dict(lifts=0, in_lifts=0, out_lifts=0, in_kg=0.0, out_kg=0.0, no_weight=[], pending=0, cancelled=0)
    cats = defaultdict(lambda: dict(lifts=0, in_lifts=0, out_lifts=0, kg=0.0, no_weight=0))
    for r in rows:
        st = r.get("status")
        if st == "Pending": s["pending"] += 1; continue
        if st == "Cancelled": s["cancelled"] += 1; continue
        if st != "Completed": continue
        s["lifts"] += 1
        c = cats[r.get("cat") or "Unspecified"]; c["lifts"] += 1
        d = r.get("dir")
        if d == "IN": s["in_lifts"] += 1; c["in_lifts"] += 1
        elif d == "OUT": s["out_lifts"] += 1; c["out_lifts"] += 1
        w = r.get("wKg")
        if w is None or w == "":
            s["no_weight"].append(r.get("ref")); c["no_weight"] += 1
        else:
            w = float(w); c["kg"] += w
            if d == "IN": s["in_kg"] += w
            elif d == "OUT": s["out_kg"] += w
    s["total_kg"] = s["in_kg"] + s["out_kg"]
    s["by_category"] = dict(cats)
    return s

def pax_stats(rows):
    s = dict(arrived=0, onboard=0, offboard=0, scheduled=0, in_transit=0, cancelled=0)
    boats = defaultdict(lambda: dict(onboard=0, offboard=0, total=0))
    fields = defaultdict(lambda: dict(onboard=0, offboard=0, total=0))
    for r in rows:
        n = int(r.get("count") or 0); st = r.get("status"); on = r.get("dir") == "ON"
        if st == "Scheduled": s["scheduled"] += n
        elif st == "Departed": s["in_transit"] += n
        elif st == "Cancelled": s["cancelled"] += n
        elif st == "Arrived":
            s["arrived"] += n; s["onboard" if on else "offboard"] += n
        if st in ("Departed", "Arrived"):
            for grp, key in ((boats, r.get("boat") or "Unspecified"), (fields, r.get("field") or "Unspecified")):
                g = grp[key]; g["total"] += n; g["onboard" if on else "offboard"] += n
    s["by_boat"] = dict(boats); s["by_field"] = dict(fields)
    return s

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("backup"); ap.add_argument("--period", choices=["daily", "weekly", "monthly"], default="daily")
    ap.add_argument("--date", default=dt.date.today().isoformat()); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    data = json.load(open(a.backup, encoding="utf-8"))
    if not isinstance(data.get("cargo"), list) or not isinstance(data.get("pax"), list):
        sys.exit("Not an Ops Tracker backup: expected 'cargo' and 'pax' lists.")
    lo, hi = period(a.period, a.date)
    inr = lambda r: not r.get("void") and lo.isoformat() <= (r.get("date") or "") <= hi.isoformat()
    C = [r for r in data["cargo"] if inr(r)]; P = [r for r in data["pax"] if inr(r)]
    cs, ps = cargo_stats(C), pax_stats(P)
    out = dict(vessel=data.get("vessel", ""), period=a.period, from_=lo.isoformat(), to=hi.isoformat(), cargo=cs, personnel=ps)
    if a.json:
        print(json.dumps(out, indent=2)); return
    t = lambda kg: f"{kg:,.0f} kg ({kg/1000:,.2f} t)"
    print(f"# {out['vessel'] or 'Vessel'} — {a.period} summary {lo} to {hi}\n")
    print("Actual = Completed lifts and confirmed arrivals only.\n")
    print("## Cargo\n")
    print(f"- Lifts completed: {cs['lifts']} (↓ in {cs['in_lifts']}, ↑ out {cs['out_lifts']})")
    print(f"- Inbound weight: {t(cs['in_kg'])}\n- Outbound weight: {t(cs['out_kg'])}\n- Total handled: {t(cs['total_kg'])}")
    print(f"- Pending (planned): {cs['pending']} · Cancelled: {cs['cancelled']}")
    if cs["no_weight"]:
        print(f"- **Completed lifts with NO recorded weight (not in totals): {', '.join(map(str, cs['no_weight']))}**")
    if cs["by_category"]:
        print("\n| Category | Lifts | In | Out | Weight kg |\n|---|---:|---:|---:|---:|")
        for k, v in sorted(cs["by_category"].items(), key=lambda x: -x[1]["lifts"]):
            print(f"| {k} | {v['lifts']} | {v['in_lifts']} | {v['out_lifts']} | {v['kg']:,.0f}{' (+'+str(v['no_weight'])+' unweighed)' if v['no_weight'] else ''} |")
    print("\n## Personnel\n")
    print(f"- Transferred (arrived): {ps['arrived']} (↓ onboard {ps['onboard']}, ↑ offboard {ps['offboard']})")
    print(f"- Scheduled: {ps['scheduled']} · In transit (arrival not confirmed): {ps['in_transit']} · Cancelled: {ps['cancelled']}")
    for title, grp in (("Boat", ps["by_boat"]), ("Field", ps["by_field"])):
        if grp:
            print(f"\n| {title} | Onboard | Offboard | Total |\n|---|---:|---:|---:|")
            for k, v in sorted(grp.items(), key=lambda x: -x[1]["total"]):
                print(f"| {k} | {v['onboard']} | {v['offboard']} | {v['total']} |")

if __name__ == "__main__":
    main()
