# 04 — Lane A: Egyptian COD direct outreach

**Updated:** 2026-12-05
**Status: 5 messages prepared, 0 sent, 0 replies.**
**This is the only lane that can produce a customer this month.**
**Skills gate:** `SKILLS.md` · `python check_skills.py --lane 04` — **2 PASS** (5/5 messages, tracker consistent) · **3 MANUAL**. The MANUALs are the only thing standing between you and send #1.
**Agent surface:** `../AGENT_BRIDGE.md` — a free model may run `today_drive.py --json`, `lane_a_tracker.py status` and the lint. It must never run `lane_a_tracker.py sent` or `mark`: **logging a send is yours.**

---

## 0. Where the truth lives — read this first

| | Path |
|---|---|
| **Canonical data** | `..\..\output\LANE_A_2026-12-02\` — 187-row pool, outbox, scoring, binding `AGENTS.md` |
| **This folder** | The working surface: the messages you paste today, and the counts you record |

The canonical folder is **frozen** by the machine-wide router (`~/.config/opencode/AGENTS.md` → Lane A reference). Nothing here replaces it.

> **If this folder and the canonical folder disagree, the canonical folder wins.**

**Never run `python lane_a_score.py seed`** — its `TODAY` constant is hard-coded to `2026-12-03` and it overwrites the 187-row CSV with 27 rows.

---

## 1. Today's five

See **`SENDS_TODAY.md`** — messages, targets, page URLs and evidence.

| # | Brand | Surface |
|---|---|---|
| 1 | By Asala | WhatsApp `201111706664` |
| 2 | زوووم | WhatsApp button on Page |
| 3 | Lady Store | Messenger |
| 4 | بسعر المصنع | Messenger |
| 5 | Style Plus | Messenger |

**Message version in use:** v3 — *fact → artifact → yes/no*. Linted 2026-12-05: **5/5 PASS, exit 0**.
v1 (asks for a dashboard export) and v2 (asks a stranger for their return rate) are **rejected** and kept only in `..\..\output\LANE_A_2026-12-02\DISPATCH_2026-12-04.md` as history.

---

## 2. Rules for the send

1. **No links. No attachments. No price.** Message one asks for nothing but a yes/no.
2. **One channel per brand.** If you message on Messenger, do not also send WhatsApp.
3. **Messenger: 3 maximum, 60 minutes apart.** WhatsApp is a separate surface — send freely.
4. **Greeting:** صباح الخير before 12:00, مساء الخير after.
5. **Send from the 8-year account only**, and only after the second admin exists on both Pages. **No second account, ever** — a second account on the same phone is what gets both chain-blocked.

### 2.1 Brand claimed by this lane: DONGA SHOES

`DONGA SHOES` appears in two places on disk:

- here — `..\..\CHANNELS\FACEBOOK\TRACK_L_WAVE1_2026-11-29\01_dongashoes_messenger.txt`, status `STAGED`;
- the Egyptian hosting/TTFB lane — `..\..\egyptian stores\data\DONGA_ABA_CART_RECHECK_2026-11-27.csv` and `..\..\results\EGYPT\DONGA_ABA_CART_RECHECK_2026-11-27.csv`.

**Nothing was ever sent on either lane**, so no rule is broken yet. The tie-break is the one-channel rule: **DONGA SHOES belongs to lane 04** (an outbound message is already drafted). Do not contact them through the hosting/TTFB lane — that lane's files are measurement data, not an outreach list. If the DM is declined, the brand is closed; it does not move to another lane.

---

## 3. The block protocol — stop, do not reroute

| What you see | What it is | Action |
|---|---|---|
| One grey tick, no error | Not delivered yet | Keep going. Not a block. |
| **"You're temporarily blocked from sending messages"** | Messaging block | **Screenshot, close Messenger, 72 h off.** No retries. |
| **"We've restricted your account"** / asks for ID | Account-level | Stop everything, tell me, upload nothing yet |

**Retrying during a block is what turns 24 h into a week.** After 72 h: resume at **2/day → 3/day → 5/day**.

---

## 4. What counts as a reply — count strictly

| Signal | Counts? |
|---|---|
| "مش عارف" / "مش متأكد" | **Yes** — best possible answer, it proves nobody measures it |
| A number, "كام؟", "مين حضرتك؟" | **Yes** |
| Order-taking auto-reply ("أهلاً بحضرتك، تحت أمرك") | **No — zero** |
| "ابعت" / "تحب" | **Yes** |

---

## 5. The decision rule: 25, not 5

**5 per day × 5 days = 25 sends. Judge at 25.**

| Result at 25 | Reading | Change |
|---|---|---|
| Mostly **not seen** | channel/timing problem (message request, buried inbox) | the channel, not the copy |
| **Seen, no reply** | the offer is not wanted | the artifact, not the wording |
| **Any real reply** | conversation | stop selling, answer as a human |

0/5 tells you nothing. That is why the number is 25.

---

## 6. Tracker rows

Append only **after** a message has actually gone out, to
`..\..\results\TRACK_L\DM_TRACKER_2026-11-29.csv`
(columns: `date,brand,page_url,ad_url,product_seen,channel,status,replied_at,next_step`).

`TRACKER_ROWS.csv` in this folder holds the five rows with status **`NOT_SENT`**. Change a row to `SENT` and set `date` to the real send date only when that message is out. If you skip a brand, delete its row.

**A row saying `SENT` that was not sent is the one error this lane cannot recover from.**

`lane_a_tracker.py` does this safely: `python lane_a_tracker.py sent "Lady Store"` after the message is out; `... mark "Lady Store" REPLY_REAL|REPLY_AUTO|SEEN|DECLINED|BLOCKED` for outcomes; `... status` for the 25-send count and the per-channel split; `... due` for follow-ups and close-outs owed today; `... followup "<brand>"` / `... close "<brand>"` to log those; `... export` prints the rows to paste into the canonical tracker. It enforces the Messenger cap (3/day, 60 minutes apart), the 72 h lockout, and counts an auto-reply as zero. `due` is the command to start the day with — it answers "who is owed a message today" without you counting rows by hand.

**Never run `sent`, `followup`, `mark` or `close` for a message that is not actually out.** The script cannot tell, and it will write the row. (Verified 2026-12-06: a mistyped `sent` does write `SENT` with a timestamp; restore with `git restore -- NEW_VISION/04_lane_a_dm_egypt/TRACKER_ROWS.csv` from the `Z.AI` repo root.)

---

## 7. When someone replies

1. **Do not repeat the pitch.** Message #2 (`..\..\output\LANE_A_2026-12-02\PITCH_SCRIPTS.md` §2) asks for three numbers + the courier.
2. Numbers in → message #3, the free report (`python products/cod_returns_pack/make_free_report.py report <their-export.xlsx> --fee <EGP> --store "<brand>"` — see that folder's `README.md` §3). **When asking for the export, tell them to delete the customer-names and phone-numbers columns first** — the tool reads status + governorate only and never reads, prints or writes names/phones (verified 2026-12-06: a stripped 2-column status+area file produces the full report). Paste-ready line in `SENDS_TODAY.md` ("When a reply lands", step 2).
3. Only at **≥300 parcels/month** → message #4, the 1,500 EGP retainer.
4. Set `replied_at` the same day. No reply in 4 days → one follow-up (§5), then that channel is closed forever.

---

## 8. Next action

**Send the five. That is the whole task.**

1. Confirm the second admin is on both Pages.
2. Open `SENDS_TODAY.md`, paste 1–5 in order.
3. Log each send with `python lane_a_tracker.py sent "<brand>"` (status `SENT`, real date), then `export` into the canonical tracker.
4. Report one line: **sent / blocked / replied**.

---

**Related:** 01 → `../01_marketplaces_khamsat_upwork/` (closed) · 02 → `../02_gulf_tier1/` (study only) · 03 → `../03_etsy/` (blocked)
