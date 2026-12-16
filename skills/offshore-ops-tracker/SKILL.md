---
name: offshore-ops-tracker
description: Build, hand over, customise or report from an offshore vessel Cargo Lifting & Personnel Transfer tracker — the daily log kept by a Competent Banksman and a Personnel Transfer Assistant. Use this skill whenever someone on an offshore vessel, supply boat, rig or platform wants to record or count crane lifts (inbound/outbound cargo, weights, lift references, slings, crane operators) or personnel movements (crew boat transfers, onboard/offboard, POB, destination fields, arrival confirmations); wants a lifting register, cargo log, POB or crew-change tracker, or daily/weekly/monthly ops reports in Excel or PDF; or shares an Ops Tracker backup .json and asks for totals — even if they only say "a spreadsheet for my lifts" or "track who goes on the crew boat".
---

# Offshore Ops Tracker

A ready-built, offline, single-file web app (`assets/tracker.html`) that keeps the two daily
registers an offshore vessel needs — **cargo lifts** and **personnel transfers** — with a dashboard,
Excel/PDF reports, search, audit trail and PIN access. It is a recordkeeping tool. It never replaces
the approved lift plan, lift permits, cargo or personnel manifests, stability controls, the official
POB list or transfer procedures, and it says so in the app and its reports.

The person using it is usually on deck or at the transfer point, busy, often on a phone, sometimes
with gloves on. Speak in plain operational language (lift, landed, POB, crew boat), not software jargon.

## Pick the job

| The user wants… | Do this |
|---|---|
| "Build me a tracker / lifting register / POB log" | **Hand over the app** (below). Do not rebuild it from scratch: the bundled app already meets the full brief and has been tested. |
| A change ("add a Hazardous class field", "our lift refs are LR-0001", "add cargo type Riser") | **Customise** a copy of the app (below). |
| Totals, a report or a check from their data (backup `.json`) | **Report from data** (below). |
| Only a spreadsheet, no app | Build an .xlsx with the same columns as the app's export (see `references/data-model.md`) and the same control rules. Use the xlsx skill if it is available. |

## Hand over the app

1. Copy `assets/tracker.html` to where the user can open it (their project folder or outputs). Keep it one file:
   no CDN scripts or web fonts, because vessels are often offline or on slow VSAT.
2. If they named the vessel, you may leave it — the first-run screen asks for the vessel name, the
   administrator's name and a PIN. Do not hard-code people's names or PINs.
3. Tell them, briefly, how a shift goes:
   - **Cargo Lifts**: fill the form, press *Save & next lift* (crane, crew and locations carry over). Leave
     weight blank if unknown — it is flagged *MISSING*, never guessed. Press **✓ Completed** only when the
     load is landed and released; it asks for confirmation.
   - **Personnel**: one record per person (or a group with *Number of personnel*); *Save & add next person*
     keeps the boat and times. Mark *Departed*, then **✓ Confirm arrival** with the actual time.
   - **Dashboard** shows today's actuals; **Checks** lists every missing or unverified item; **Reports**
     gives daily/weekly/monthly Excel and Print → Save as PDF; **Records** searches history and edits with a reason.
   - **Admin**: set the starting POB from the official POB list, add users with their rights, and
     **export a backup every shift** — records live only on that device.
4. If the repository has an Android wrapper (a WebView `MainActivity` that loads assets), the app can be
   added as another launcher; it already uses `window.Android.saveFile(name, base64)` and
   `window.Android.print()` when they exist and falls back to normal browser download/print.

## Customise

Work on a copy of `assets/tracker.html`. Its structure, so you can change it quickly and safely:

- `CF` / `PF` arrays near the top define every cargo / personnel form field (key, label, input type,
  `need` = counted for completeness, `dl` = autocomplete list). Add a field there **and** to `CKEYS`/`PKEYS`
  (audit + save) **and** to `sheetCargo`/`sheetPax` (Excel columns). Missing one of the three means the
  field silently isn't saved, audited or exported.
- `CATS`, `CSTAT`, `PSTAT` hold cargo categories and statuses. Keep `Completed` and `Arrived` — the
  confirmation logic hangs on them.
- `nextRef()` makes references (`L` / `T` + yymmdd + `-NN`); change the format there. Uniqueness is
  checked in `validate()` across all records, including voided ones.
- `cargoStats`, `paxStats`, `pob` are the only places totals are calculated; dashboard, registers,
  reports and Excel all use them, so a rule change there applies everywhere.
- Theme colours are CSS variables in `:root` (navy chrome, white surfaces, green ↓ IN, amber ↑ OUT).

After any change, open the file in a headless browser (Playwright is usually available), complete the
first-run setup, save one lift and one transfer, confirm them, and check the dashboard numbers and an
Excel export. Watch the console for errors. Then check a 390 px wide phone view.

Before changing behaviour, read `references/controls.md`. Some requests sound reasonable but break a
control (e.g. "auto-complete lifts after 10 minutes", "fill missing weights with the average",
"let anyone delete records"). Explain the risk and offer the safe version instead (a reminder flag,
a MISSING marker, void-with-reason).

## Report from data

When the user gives an Ops Tracker backup (`OpsTracker_backup_*.json`):

```bash
python scripts/summarize_backup.py backup.json --period daily   --date YYYY-MM-DD
python scripts/summarize_backup.py backup.json --period weekly  --date YYYY-MM-DD   # Mon–Sun week
python scripts/summarize_backup.py backup.json --period monthly --date YYYY-MM-DD
```

Add `--json` for numbers you will put into a document or spreadsheet. The script uses the same rules as
the app. Always report alongside the totals: how many completed lifts had no weight (and their refs),
how many lifts are still pending, and how many people are in transit without confirmed arrival. A
total that silently leaves those out looks more certain than it is. Treat names and ID numbers as
personal data: don't include ID numbers in summaries unless asked.

For data in another shape (a CSV or a pasted manifest), map it to the fields in
`references/data-model.md` first and apply the same rules — never fill a gap with an assumption.

## The rules that matter most (details and reasons in `references/controls.md`)

- Never invent, estimate or default a cargo weight. Blank stays blank and is flagged.
- A lift is *Completed* and a person *Arrived* only after an explicit human confirmation, recorded with name and time.
- Totals count actual movements only; planned (Pending/Scheduled) and in-transit are shown separately.
- Show kg and tonnes with units, every time.
- References are unique; records are voided with a reason, never deleted; every edit needs a reason and goes in the audit trail.
- Personal data is behind sign-in; ID numbers are hidden from users without personnel rights and left out of reports by default.
