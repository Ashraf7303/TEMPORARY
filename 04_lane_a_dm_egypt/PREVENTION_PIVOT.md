# PREVENTION PIVOT — Lane A v4 (operator decision, 2026-12-07)

**Decision (operator, 2026-12-07): Lane A sells ORDER CONFIRMATION (prevention), not the returns report.**
The report is demoted to a support tool. `SENDS_TODAY.md` (v3, report-led) is **superseded by the v4 messages in §4 below** — the v3 freeze rule in `SCOREBOARD.md` no longer applies, because the offer itself changed; a test of a dead offer measures nothing.

---

## 1. Why the pivot (the operator's argument, recorded)

1. The report sells a number. The target stores — picked for heavy advertising (150+ ads, 43 ads) — are the sector most likely to **already know** their return rate. A pitch built for "you don't know" was being sent to the "knowers."
2. A 25-send test on that sample cannot separate channel failure from sector mismatch. If it failed, it would teach nothing.
3. A calculation can be done in Excel in 5 minutes. Nobody pays monthly for arithmetic.
4. **Prevention survives a smart customer.** A store that knows its rate is 18% can price a drop to 14% exactly — and that saving is worth more than the fee. Knowledge stops being the obstacle and becomes the qualification.

## 2. The offer now

> **We confirm every COD order with the customer before it ships** — right address, real intent, answered fast — so the return never happens. Monthly, done for the store.

- **Product:** BrandsShipping — multi-tenant system that confirms COD orders in DMs and pushes confirmed orders to Sonic (`../METADATA.md` §2).
- **Price:** unchanged — **1,500 EGP/month**, stores shipping ~300+ parcels/month (`../PRICE_POLICY.md`). Never quoted in message #1.
- **The math to say out loud (message #3/#4, never #1):** at 1,000 orders/month and a 65 EGP return cost, every 1 point off the return rate ≈ 650 EGP/month saved. A 3-point drop ≈ 1,950 EGP/month — more than the fee.
- **The report's new role:** diagnostic only. If a reply asks "how bad is it for me?", run `quick` / the free report to size the loss, then return to the confirmation offer. The report is evidence, not the product.

## 3. Honest delivery limits — read before sending anything

These are measured facts from the pack, not fine print:

| Fact | Source | What it means for the pitch |
|---|---|---|
| System is **pilot-stage (~84% maturity)**, Brand 2 live | `../METADATA.md` §2 | Sell a **pilot**, not a finished platform. First stores are pilot stores, onboarded by hand. |
| **Real shipping still gated** | `../METADATA.md` §2 | Do not promise the full shipping push until that gate clears for the new store. |
| Messenger automation to strangers is **blocked (#10)** until Meta review passes | `../META_STATE.md` | Do **not** promise automated Messenger replies to a new store today. |
| Orders **did** land via Page-inbox replies and the **WhatsApp** side (12 orders in the 7 days before 2026-12-02) | `../META_STATE.md` §2 | The working path today is **WhatsApp + Page inbox**. Onboard new stores on that path. |
| Gate clock: SAP document ~2026-12-10, pilot renewal 2026-12-20 | `../TODAY.md` | The Messenger automation unlock is a dated roadmap item, not a today's-feature. Say "pilot" and mean it. |

**Pitch rule that follows:** message #1 promises a *look* ("تحب أوريك بيشتغل إزاي؟"), never a result, a percentage, or live automation. Every stronger claim waits for the conversation.

## 4. The v4 messages — same 5 targets, same order, same channels as v3

Rules unchanged: no links · no attachments · **no price** · one channel per brand · 3 Messenger max, 60 min apart · greeting by time of day. Linted with the pack's own `lint_message` (≤4 lines after the greeting; no link, phone number, amount, or bot/AI/subscription word) — see the verification line at the bottom of this file.

### 1. By Asala — whatsapp — `201111706664`
```
صباح الخير By Asala 👋
شفت إعلان «فيت مريح على واسع».
الأوردر اللي بيطلع من غير تأكيد بيرجع كتير — العميل بيغيّر رأيه، أو العنوان بيطلع غلط.
أنا عندي نظام بيأكّد الأوردر مع العميل قبل الشحن، فالمرتجع بيقل قبل ما الأوردر يطلع أصلًا.
تحب أوريك بيشتغل إزاي؟
```

### 2. زوووم — whatsapp — Page WhatsApp button (wa.me)
```
صباح الخير زوووم 👋
شفت إعلان «كوتشي أديداس راننج – إصدار ذا روك».
الأوردر اللي بيطلع من غير تأكيد بيرجع كتير — العميل بيغيّر رأيه، أو العنوان بيطلع غلط.
أنا عندي نظام بيأكّد الأوردر مع العميل قبل الشحن، فالمرتجع بيقل قبل ما الأوردر يطلع أصلًا.
تحب أوريك بيشتغل إزاي؟
```

### 3. Lady Store — messenger — Page → Message
```
مساء الخير 👋
الأوردر اللي بيطلع من غير تأكيد بيرجع كتير — العميل بيغيّر رأيه، أو العنوان بيطلع غلط.
أنا عندي نظام بيأكّد الأوردر مع العميل قبل الشحن، فالمرتجع بيقل قبل ما الأوردر يطلع أصلًا.
تحب أوريك بيشتغل إزاي؟
```

### 4. بسعر المصنع — messenger — Page → Message (+60 min)
```
مساء الخير 👋
شفت إعلان «دريس الاميرات».
الأوردر اللي بيطلع من غير تأكيد بيرجع كتير — العميل بيغيّر رأيه، أو العنوان بيطلع غلط.
أنا عندي نظام بيأكّد الأوردر مع العميل قبل الشحن، فالمرتجع بيقل قبل ما الأوردر يطلع أصلًا.
تحب أوريك بيشتغل إزاي؟
```

### 5. Style Plus — messenger — Page → Message (+120 min)
```
مساء الخير 👋
شفت إعلان «روزالين Wide Leg».
الأوردر اللي بيطلع من غير تأكيد بيرجع كتير — العميل بيغيّر رأيه، أو العنوان بيطلع غلط.
أنا عندي نظام بيأكّد الأوردر مع العميل قبل الشحن، فالمرتجع بيقل قبل ما الأوردر يطلع أصلًا.
تحب أوريك بيشتغل إزاي؟
```

## 5. When a reply lands (v4 funnel)

1. **Do not pitch the report.** Ask two things only: how many orders go out per day, and **who confirms them with customers today, and how**.
2. Their answer *is* the qualification: a human confirming by hand all day = the pain is time + misses. "بنأكد كل أوردر" with a team = ask what it costs them in hours.
3. Offer the look: a short walkthrough of the confirmation flow (the pilot brand's flow, **no client data** — the 451-order proof stays consent-gated, `../METADATA.md` §10).
4. If they ship ~300+/month and the walkthrough lands → **pilot offer** (operator's words, in conversation — never in a cold message): a short pilot on their real orders over WhatsApp/Page inbox, return rate compared before vs during, then 1,500 EGP/month if the drop is real. Payment rail: Vodafone Cash (gate 04.M4 test transfer first).
5. If they only want to know their loss number → run the free report as a one-off favour, then close back to the confirmation offer. Do not let the favour become the product.

## 6. What did NOT change

- Targets, order, channels, caps, block protocol, tracker discipline: as in `README.md` / `SENDS_TODAY.md`.
- The second admin (04.M1) is still the gate before send #1.
- The 25-send count still applies — but it now tests the **prevention** offer, and the reply classification gains one row: **"بنأكد بنفسنا" ("we confirm ourselves") counts as a real reply** — it names their current cost, and the follow-up is about hours, not knowledge.
- Prices: `../PRICE_POLICY.md` still wins. The report tiers ($15/$35) belong to the closed marketplace lane and are not quoted here.

---
*Verification: v4 messages linted with `check_skills.py`'s own `lint_message` — result recorded in the delivery note, 2026-12-07.*
