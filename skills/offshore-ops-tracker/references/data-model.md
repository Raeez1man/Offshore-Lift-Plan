# Data model (backup .json and Excel export)

Backup file = the whole app state: `{ v, vessel, users[], cargo[], pax[], audit[], pobBase, settings }`.
`users[].pin` is a salted hash — never print it.

## cargo[] — one object per lift
| key | meaning | notes |
|---|---|---|
| id | internal id | |
| ref | Lift reference no. | unique, default `L<yymmdd>-NN` |
| date, time | Date (YYYY-MM-DD), time of lift (HH:MM) | auto, correctable with reason |
| dayNo | Lift number for the day | assigned on save |
| desc | Cargo description | |
| cat | Category | Container, Basket, Pallet, Chemical, Equipment, Pipe, Tubular, Waste, Food Supply, General Cargo, Other |
| qty | Quantity | integer ≥ 1 |
| dir | `IN` = inbound (lifted onto this vessel), `OUT` = outbound (off this vessel) | |
| wKg | Weight in kg, or `null` if not known | never estimated |
| wUnit | unit the user typed (`kg`/`t`) | display only |
| pickup, dest | Pickup / destination location | |
| supplier, receiver | Supplying / receiving vessel or installation | |
| crane, gear | Crane id, lifting equipment / sling ref | |
| banksman, operator | Banksman, crane operator | |
| status | `Pending` / `Completed` / `Cancelled` | |
| confirmedBy, confirmedAt | who confirmed completion, when | required for Completed |
| remarks | | |
| void, voidReason | voided records are excluded from all totals | |
| createdBy, createdAt, updatedBy, updatedAt, timeCorrected | | |

## pax[] — one object per person (or group)
| key | meaning |
|---|---|
| ref | Transfer reference (unique, default `T<yymmdd>-NN`) |
| date | Date |
| name, pid, company, position | Personnel name, ID (personal data), company, job title |
| count | Number of personnel (integer ≥ 1) |
| dir | `ON` = onboard (arriving on this vessel), `OFF` = offboard (leaving) |
| depLoc, arrLoc | Departure / arrival location |
| field, install | Destination field, offshore installation / platform |
| boat, boatReg | Boat name, boat ID / registration |
| depTime, arrTime | HH:MM |
| status | `Scheduled` / `Departed` / `Arrived` / `Cancelled` |
| arrConfirmedBy, arrConfirmedAt | required for Arrived |
| remarks, void, voidReason, createdBy, createdAt | |

## Measurements
Cargo `dims = {l, w, h, u}` with `u` one of `m | cm | ft` (no square or cubic units); `dim` is the same as
text ("2.42 × 1.30 × 1.78 m") for the audit trail and exports.

## manifests[]
`{id, opId, areaId, dir: IN|OUT, no, trip, date, from, to, photo (image id in the signature store),
ocr: bool, items: [{qty, desc, unit, serial, cat, dims, wKg, liftId}], createdBy, createdAt, void, voidReason}`.
An item is received/sent when `liftId` points to a non-void lift; that lift carries `mfId`, `mfNo`, and
`wSrc: 'manifest'` when its weight was kept from the manifest. OCR output is only a draft: the user must
check and save it, and each lift is still confirmed one by one.

## Calculations
- Lifts (actual) = non-void cargo with status Completed. Inbound/outbound lifts split by `dir`.
- Inbound / outbound / total weight = sum of `wKg` over completed lifts that have a weight. Completed
  lifts with `wKg = null` are counted separately and named.
- Personnel transferred = sum of `count` over non-void Arrived transfers; split onboard/offboard by `dir`.
- By boat / by field = Departed + Arrived transfers. In transit = Departed (any date).
- Boats utilised = distinct boat names among Departed/Arrived transfers.
- Calculated POB = `pobBase.count` + arrived ON − arrived OFF with arrival (`date arrTime`) at or after `pobBase.at`.
- Week = Monday–Sunday containing the chosen date; month = calendar month.

## audit[]
`{at, user, kind: cargo|pax|lift|manifest|system, ref, action, reason, changes: [[field, from, to], …]}` — append-only.
