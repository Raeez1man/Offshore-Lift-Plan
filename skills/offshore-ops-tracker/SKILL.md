---
name: offshore-ops-tracker
description: Build, hand over, customise or report from an offshore vessel Lifting Operations tracker — the daily lifting log kept by a Competent Banksman. Use this skill whenever someone on an offshore vessel, supply boat, rig or platform wants to record or count crane lifts (inbound/outbound cargo, container or basket, size, CCU number, weights, lifting areas), fill pre-lift paperwork digitally (10 Questions for a Safe Lift, Banksman checklist, Pre-Drops inspection, toolbox attendance with signatures), wants a one-page daily lifting summary as PNG/PDF, a lifting register or cargo log, daily/weekly/monthly lifting reports in Excel or PDF, or shares a lifting tracker backup .json and asks for totals — even if they only say "a spreadsheet for my lifts".
---

# Offshore Lifting Operations Tracker

A ready-built, offline, single-file web app (`assets/tracker.html`) for a vessel's **lifting
operations**: pre-lift forms with finger signatures, a Pre-Drops checklist per lifting area, a quick
IN/OUT record of every lift, a one-page daily summary (PNG / PDF), Excel reports, search, audit trail and
username + password sign-in. It is a recordkeeping tool. It never replaces the approved lift plan, lift
permits, cargo manifests or stability controls, and it says so in the app and its reports.

The person using it is usually on deck, busy, on a phone, sometimes with gloves on. Speak in plain
operational language (lift, landed, banksman, CCU), not software jargon.

## Pick the job

| The user wants… | Do this |
|---|---|
| "Build me a lifting tracker / register / log" | **Hand over the app** (below). Do not rebuild it from scratch: the bundled app already meets the brief and has been tested. |
| A change ("add a Hazardous class field", "our lift refs are LR-0001", "add a checklist question") | **Customise** a copy of the app (below). |
| Totals, a report or a check from their data (backup `.json`) | **Report from data** (below). |
| Only a spreadsheet, no app | Build an .xlsx with the same columns as the app's export (see `references/data-model.md`) and the same control rules. Use the xlsx skill if it is available. |

## Hand over the app

1. Copy `assets/tracker.html` to where the user can open it. Keep it one file: no CDN scripts or web
   fonts, because vessels are often offline or on slow VSAT. The only extra is the optional `ocr/`
   folder (offline Tesseract text reader, ~13 MB) placed next to it; without it, manifests are typed in.
2. The first-run screen asks for the vessel name, the administrator's name, a **username** and a
   **password** — or offers **Restore from backup** for someone moving from another device. Do not
   hard-code people's names or passwords.
3. Tell them, briefly, how a shift goes (tab **Lifting**):
   1. Start the operation (location, crane, operator, banksman, PIC, gear).
   2. **10 Questions** — Yes/No each, PIC signs. Any "No" stops the job.
   3. **Banksman checklist** — riggers certified, wind and swell (typed), barricade, authorised persons,
      deck wet/dry, fit, briefed, equipment (remarks), radios, PPE. Banksman signs. Any "No" stops the job.
   4. **Toolbox attendance** — each person's name, role and signature.
   5. **Lifting areas** — a new **Pre-Drops checklist** for every supply boat or platform area; a ✗ blocks lifting there.
   6. Optional **Shipping manifest** in the area: photo it (camera or gallery), tap *Read it & fill in* —
      the app reads the table offline and fills one card per cargo line (description, CCU/unit no., serial,
      qty, L×W×H, weight). The user checks/edits every line against the paper and saves; then taps
      **↓ Landed / ↑ Lifted** on each line as it moves, which opens the lift pre-filled for confirmation.
   7. Tap **↓ IN** / **↑ OUT** per lift: type (container, basket, skip…), size, measurement L×W×H in
      **m, cm or ft** only, CCU number, qty, weight (kg or t, blank if unknown — flagged, never guessed).
   8. **Finish** — banksman (and PIC) sign; the one-page summary appears.
   - **Records** → pick a day, a range, or "Last 3 days" → Download PNG / PDF (to send on WhatsApp) or Excel.
   - **Checks** lists every missing item; **Reports** gives daily/weekly/monthly Excel and Print → PDF.
   - **Admin**: users and rights, and **export a backup every shift**. To move to a new phone, tablet or
     laptop: export the backup, copy it over, tap *Restore from backup* on the new device's first screen,
     sign in with the same username and password. (There is no cloud sync — data stays on the device.)
4. With an Android WebView wrapper, the app uses `window.Android.saveFile(name, base64)` (save + share
   sheet), `window.Android.saveQuiet(name, base64)` (several files straight to Downloads) and
   `window.Android.print()` when they exist, and falls back to normal browser download/print.

## Customise

Work on a copy of `assets/tracker.html`. Its structure:

- `CF` defines every lift field (key, label, input type, `need`, `dl` = autocomplete list). Add a field
  there **and** to `CKEYS` (audit + save) **and** to `sheetCargo` (Excel). Missing one of the three means
  the field silently isn't saved, audited or exported.
- The lifting module (second `<script>`): `Q10` (10 questions), `BK` (Banksman checklist; `fields` =
  required typed answers, `rem` = remarks box, `choice` = e.g. Dry/Wet), `PD` (Pre-Drops checks),
  `SIZES`, `AREA_TYPES`. `renderDay()` draws the daily summary.
- `nextRef()` makes references (`L` + yymmdd + `-NN`). Uniqueness is checked across all records, voided included.
- `cargoStats` / `cnt` are the only places totals are calculated.
- Theme colours are CSS variables in `:root` (navy chrome, white surfaces, green ↓ IN, amber ↑ OUT).
- The personnel-transfer code is dormant (no tab) — kept only so older backups still load.

After any change, open the file in a headless browser (Playwright), complete first-run setup, run one
operation end to end (forms, signatures, two areas, a lift with no weight), download the day's PNG/PDF/
Excel, and watch the console for errors. Check a 390 px wide phone view.

Before changing behaviour, read `references/controls.md`. Some requests sound reasonable but break a
control (e.g. "auto-complete lifts", "fill missing weights with the average", "let anyone delete
records", "skip the checklist if in a hurry"). Explain the risk and offer the safe version.

## Report from data

When the user gives a backup (`LiftingBackup_*.json` or older `OpsTracker_backup_*.json`):

```bash
python scripts/summarize_backup.py backup.json --period daily   --date YYYY-MM-DD
python scripts/summarize_backup.py backup.json --period weekly  --date YYYY-MM-DD   # Mon–Sun week
python scripts/summarize_backup.py backup.json --period monthly --date YYYY-MM-DD
```

Add `--json` for numbers you will put into a document. Always report alongside the totals how many
completed lifts had no weight (and their refs) and how many are still pending. For data in another shape,
map it to `references/data-model.md` first and apply the same rules — never fill a gap with an assumption.

## The rules that matter most (details in `references/controls.md`)

- Never invent, estimate or default a cargo weight. Blank stays blank and is flagged.
- A lift counts as done only when a signed-in person records or confirms it; planned (Pending) lifts are shown separately.
- No lifting in an area until its Pre-Drops checklist is complete with no ✗; any "No" on the 10 Questions or Banksman checklist stops the job.
- Show kg and tonnes with units, every time.
- References are unique; records are voided with a reason, never deleted; every edit needs a reason and goes in the audit trail.
- Signatures and names are personal data: behind sign-in, shared only as the user chooses.
