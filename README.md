# Offshore Lift Plan

Three tools for offshore lifting operations. They work on a phone or a computer.

## Lift plan (`index.html`)
- All lift plan sections (1.0 Details to 13.0 Sign-off) as a fill-in form
- Automatic calculations: max lift weight with contingency, crane utilisation and safety margin, sling leg tension from angle or sling length/height, pass/fail against sling, lug and equipment SWL
- Colour code (Yellow, Blue, Green, White, Purple) that changes all equipment at once
- Sketches: insert a photo, convert it to a pencil sketch or line drawing, draw and write on it with your finger, add notes/steps
- Risk assessment rating fills in from severity and likelihood
- Print / save as PDF in a layout like the paper form
- Work saves on your device as you type; Save file / Open file to keep each lift plan

## Crane lift sketch (`sketch.html`)
- Elevation drawing of a work barge with an offshore pedestal lattice-boom crane lifting onto a platform, drawn from the numbers you type
- Crane controls: hold Boom ▲▼, Hoist ▲▼ and Slew ⟲⟳ to move the crane, or use the sliders
- Load moment indicator: radius, boom angle, slew, load, rated capacity, utilisation, hook height, line pull per fall, sling tension
- Load charts for aux and main block (radius → capacity), plan view with slew angle, wind and sea-state limits
- Aux block (default SWL 10 t) and main block (default SWL 80 t); every crane value is editable
- Save a crane profile for each vessel and pick it next time
- Set the boom by radius or boom angle, or drag the load to change the radius
- Load picture as original, line drawing or pencil sketch; drag labels; lifting gear labels with arrows
- Live checks: crane utilisation, sling angle, tension per leg, sling SWL, two-blocking
- Save PNG, or Add to lift plan (goes into section 9 Sketches)

## Ops tracker (`tracker.html`)
Daily log for the Competent Banksman and Personnel Transfer Assistant.
- **Cargo lifting register**: every lift onboard (↓ inbound) and offboard (↑ outbound) with lift ref, lift number for the day, category, weight in kg or tonnes, crane, sling ref, banksman and crane operator
- **Personnel transfer register**: name, ID, company, position, onboard/offboard, boat and registration, field, installation, departure and arrival times
- **Dashboard**: lifts and weight in/out today, cargo by category, personnel by boat and by field, in transit, transfer status, calculated POB
- **Reports**: daily, weekly and monthly, export to Excel (.xlsx) or print / save as PDF
- **Records**: search by date, lift ref, cargo, name or ID, boat, field; filter in/out; edit with a reason
- **Controls**: weights are never guessed (blank = flagged MISSING), a lift is only Completed and a person only Arrived after you confirm it, totals count only actual movements, duplicate references blocked, every change kept in an audit trail, records voided not deleted
- Users sign in with a PIN; rights for cargo, personnel, admin and date/time correction; ID numbers hidden from users without personnel rights; locks when idle
- Records stay on the device; export a backup file every shift

It is a recordkeeping tool. It does not replace the lift plan, permits, cargo or personnel manifests, stability controls, the official POB list or transfer procedures.

## Open it
Turn on GitHub Pages (Settings → Pages → Deploy from a branch → main / root), then open
https://hafizibrahim11.github.io/offshore-lift-plan/

## Android app (APK)
Every update builds an APK automatically (GitHub Actions). Download the latest from
**Releases**: https://github.com/HafizIbrahim11/offshore-lift-plan/releases/latest

Installing it adds three apps to the phone: **Lift Plan**, **Crane Sketch** and **Ops Tracker**. They work offline and share saved data.
On first install, Android asks to allow installing from this source (Chrome / Files) — allow it once.

The APK is signed with a private key kept in the repository secrets `ANDROID_KEYSTORE_BASE64` and `ANDROID_KEYSTORE_PASSWORD` (never in the code).
