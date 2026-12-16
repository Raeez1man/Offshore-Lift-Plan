# Operational controls — what the tracker enforces and why

The tracker's records may be read after an incident, a cargo dispute or a POB muster. A log that looks
complete but contains guesses is worse than one with visible gaps, because people trust it. Every rule
below exists so that the record only says what somebody actually saw or verified.

| Control | How the app does it | Why |
|---|---|---|
| No invented weights | Weight is optional; blank is stored as `null`, shown as **MISSING**, listed in Checks, left out of weight totals, and counted in a separate "completed lifts with no weight" figure. Zero or negative is rejected. | A guessed weight can end up in deck-load or stability figures and in back-loading manifests. |
| Completion needs confirmation | The *Completed* status opens a dialog with a tick-box ("load landed and released"); name and time of the confirmer are stored. A Completed record without a confirmer is flagged. | Pending lifts are plans; only the banksman knows when a lift is actually done. |
| Arrival needs confirmation | *Arrived* requires the actual arrival time and a tick-box; confirmer and time stored. Departed records show as in transit until then, and are flagged as overdue after a set time (Admin, default 180 min). | POB and muster lists depend on where people really are, not where they were scheduled to go. |
| Planned vs actual | Totals count Completed lifts and Arrived transfers only. Pending, Scheduled, Departed and Cancelled are shown beside them, never added in. | Mixing plan and fact overstates what was done. |
| Unique references | Lift and transfer references are checked case-insensitively against every record, including voided ones. | References are quoted on permits and manifests; a duplicate makes the trail ambiguous. |
| Audit trail | Every create, edit (with required reason and field-by-field before/after), status change, void/restore, sign-in, export, backup restore, settings and user change is appended to an audit log that the UI cannot edit. | Corrections are normal; hidden corrections are not. |
| No deletion | Admin can *void* a record with a reason. It stays visible (struck through) in history and is excluded from totals. | Deleted records can't be audited. |
| Automatic date/time | Date and time are filled from the device clock and read-only. Users with the "correct date/time" right can unlock them, but must give a reason; the record is marked ✎ corrected. | Late entry is common offshore; the correction must be visible. |
| Clear units | Weight can be entered in kg or tonnes; it is stored in kg and always shown as both ("8,500 kg (8.50 t)"). | kg/t confusion is a factor of 1000. |
| Missing information visible | The Checks tab and a badge on its tab list every flagged record; reports end with a "missing or unverified" section. | Gaps should be fixed from source documents, not forgotten. |
| Personal data | PIN sign-in per user (SHA-256 hashed with a per-user salt), auto-lock when idle, role rights (cargo, personnel, admin, time correction). ID numbers are masked for users without personnel rights and excluded from reports/exports unless ticked. | Crew names and IDs are personal data. |

## Limits to state honestly

- Records are stored in the device browser (IndexedDB). They are not encrypted at rest and are not
  synced. Anyone with the unlocked device and browser dev tools could read them. Users must lock the
  device and export a backup every shift.
- The PIN lock is an access control for normal use, not a security boundary against a determined attacker.
- The calculated POB is only as good as the starting figure and the confirmed records. It must be
  checked against the official POB list.

## Requests that break a control — and the safe alternative

| Request | Offer instead |
|---|---|
| "Mark lifts completed automatically after X minutes" | A flag/reminder on pending lifts older than X. |
| "Use the average / manifest estimate when weight is missing" | Keep MISSING; optionally add a *Manifest weight* field shown separately and labelled as declared, not verified. |
| "Let me delete wrong records" | Void with reason (admin), or edit with reason. |
| "Remove the PIN, it's slow" | Longer auto-lock time in Admin; keep the PIN. |
| "Count scheduled people in POB" | Show "expected POB" as a separate, labelled figure. |
