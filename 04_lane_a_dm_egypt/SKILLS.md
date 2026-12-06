# SKILLS — 04 Lane A (Egyptian COD direct outreach)

**Status:** LIVE. 5 prepared, 0 sent.
**Rule:** a skill counts only if there is a **test** that can fail.
**Run the testable gates:** `python check_skills.py --lane 04` — PASS / FAIL / BLOCKED / MANUAL per gate; MANUAL ones need you, and BLOCKED only counts when `GATE_BLOCKERS.md` names the evidence.

---

## 0. The one sentence

> The skill here is **getting a busy order-taker to pass one line up to the owner** — because the person reading the inbox is not the person who owns the problem.

---

## 1. Required skills

| # | Skill | Why it matters *here* | Proof you have it | Failure if you don't |
|---|---|---|---|---|
| 1 | **Moderator-first writing** | The inbox is staffed by someone taking orders all day. A long message stops with them | Message is ≤4 lines after the greeting, askable in one word, no authority needed to answer | Your message dies at the gatekeeper |
| 2 | **Egyptian Arabic DM register** | Formal MSA reads like a bank; heavy slang reads like a scam | ≤4 lines after the greeting · no link · no phone number or amount · no price · no "بوت" | Instant block or instant ignore |
| 3 | **COD returns arithmetic** | You must compute their loss in EGP on the spot: returns × (shipping both ways + repackaging + frozen stock) | You can price a store's monthly return loss from 3 numbers | You are guessing, and an owner hears it |
| 4 | **Meta risk management** | `#10` is a permission error, not a block; a *messaging block* is different again | You can tell the three states apart and act correctly on each | You retry during a block and turn 24 h into a week |
| 5 | **Reply triage** | Most "replies" are auto-responders that say أهلاً بحضرتك | Classify real / auto / negative in under 60 seconds | You count an auto-reply as a conversation and learn nothing |
| 6 | **Discovery without pitching** | Message #2 asks for **three numbers + the courier**. Nothing else | You can ask for numbers without sounding like an audit | They feel examined and stop replying |
| 7 | **Fast delivery of the free report** | The report *is* the pitch. A 3-day wait kills it | Their export in → filled report out inside 24 h (`products/cod_returns_pack/make_free_report.py report`, minutes; gate `check_skills.py` **04.3**) | The free report becomes the reason they lost interest |
| 8 | **Tracker discipline** | `SENT` on an unsent row is the one unrecoverable error in this lane | Every row's status matches reality, checked before closing the file | The whole funnel becomes fiction |

---

## 2. Minimum skill gate — before send #1

1. Message is ≤4 lines after the greeting with **no** link, attachment, phone number, amount, price or bot/AI/subscription word. *(Tested: `check_skills.py` 04.1. A count like "٣ محافظات" is allowed; a phone number is not.)*
2. You can state their monthly loss in EGP from three numbers, out loud.
3. You know the difference between `#10`, a messaging block, and an account restriction.
4. You have the tracker open and you know that nothing is `SENT` yet.
5. The second admin exists on both Pages and the ad account. **Currently not done.** *(`README.md` rule 5 says Pages only — confirm whether the ad account is also required, then make the two agree.)*

6. One real EGP transfer has landed in the rail you quote (gate `04.M4`). **Rail, 2026-12-06:** Vodafone Cash is working today — that is the rail for the 1,500 EGP retainer. InstaPay (from your bank account) is the professional upgrade, not a requirement. PayPal / Payoneer are the wrong rail for Egyptian buyers — do not quote them. A test transfer from another number is the proof; until it lands, the rail is "working wallet, untested receive".

**Item 5 is the only one blocking today.** Item 6 does not block sending — no money is due until message #4 (≥300 parcels/month) — but it must pass before the retainer is ever quoted.

---

## 3. What only the operator can do

- Send, from the 8-year account, by hand.
- Mark `SENT` — never the agent.
- Decide whether a reply is worth a second message.
- Deliver the free report and quote the 1,500 EGP retainer.
- Prove the payment rail with one real test transfer before quoting it in message #4.
- Stop at the first block.

## 4. What the agent can do

- Keep the five messages linted and current.
- Compute the return loss from numbers the operator reports.
- Run the COD pack on a merchant's export and produce the filled report (`products/cod_returns_pack/make_free_report.py`).
- Draft message #2/#3/#4 for the operator to send.
- Keep the tracker honest — and flag any row that claims `SENT` without confirmation.

---

## 5. Anti-skills — each one was a real draft that failed

| Anti-skill | Why it is a trap |
|---|---|
| **Asking for their return rate in message 1 (v2)** | The moderator does not know it. Best case "مش عارف", worst case they feel tested. |
| **Asking for a dashboard export in message 1 (v1)** | You are asking a stranger to hand over company data before giving them a reason. |
| **Telling them their returns are high** | A stranger making a claim about their business reads as an insult, and gets you blocked. |
| **Leading with "أنا بشتغل على المرتجعات"** | Anyone can type that. It is not a credential; the artefact is. |
| **Attaching the report before they reply** | Links and attachments from a stranger in message 1 are the fastest route to a spam flag. |
| **Sending more when blocked** | A block is a signal to be quiet, not a reason to reroute to another account. |
| **Chasing volume to "prove" the channel** | 25 personalized sends beat 200 copies. The account is the asset. |

---

## 6. Learning order

1. **Day 1** — Send 5. Log 5. Nothing else.
2. **Day 1–5** — Triage replies daily. Auto-responders count as zero.
3. **At 25 sends** — Judge: not-seen → channel; seen-no-reply → artefact; any reply → conversation.
4. **On first reply** — message #2 (three numbers + courier), then the free report in 24 h.
5. **Only at ≥300 parcels/month** — the 1,500 EGP retainer. Never earlier.

---

**Canonical sources:** `SENDS_TODAY.md` · `README.md` (block protocol, 25-send rule) · `../../output/LANE_A_2026-12-02/PITCH_SCRIPTS.md` · `../../products/cod_returns_pack/`
