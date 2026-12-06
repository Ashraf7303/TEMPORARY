#!/usr/bin/env python3
"""check_skills.py - run the testable gates stated in each lane's SKILLS.md.

SKILLS.md says "a skill counts only if there is a test that can fail". This runs
the ones a script can run against the files in this pack and marks the rest MANUAL.

  python check_skills.py              # all lanes + the shared agent-bridge gates
  python check_skills.py --lane 04    # one lane (01, 02, 03, 04, 05)
  python check_skills.py --strict     # exit 1 on any FAIL that is not a declared block

Result per gate: PASS / FAIL / BLOCKED / MANUAL (a human must confirm; never auto-passed).
BLOCKED is not a softer FAIL: it applies only to a gate listed in GATE_BLOCKERS.md whose named
blocker file still exists. Delete that file and the gate FAILs again.
Exit codes: 0 no FAIL in the live lane (04), 1 FAIL in the live lane (or any FAIL that is not
declared blocked, with --strict), 2 a required file is missing.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "04_lane_a_dm_egypt"))

LANES = {"01": "01_marketplaces_khamsat_upwork", "02": "02_gulf_tier1", "03": "03_etsy", "04": "04_lane_a_dm_egypt",
         "05": "05_egypt_hosting_speed"}
LANE_STATE = {"01": "CLOSED", "02": "STUDY ONLY", "03": "BLOCKED", "04": "LIVE", "05": "BLOCKED"}

DIALECT = ["مش", "عايز", "عاوز", "بتاع", "خلي", "بيرجع", "كده", "دلوقتي", "إزاي", "ازاي", "عشان", "دي", "ده"]
AR = "\u0600-\u06FF"
PROHIBITION = ("ممنوع", "never", "do not", "don't", "no ")
KHAMSAT_L1_CAP = 50
MAX_BODY_LINES = 4  # lines after the greeting
FORBIDDEN_WORDS = [r"بوت", r"ذكاء اصطناعي", r"اشتراك", r"\bbot\b", r"\bAI\b", r"subscription"]
MANUAL_GATES = {
    "04": [("04.M1", "Second admin exists on both Pages (SKILLS.md also says 'and the ad account'; README.md says Pages only - confirm which)"),
           ("04.M2", "You can state a store's monthly return loss in EGP from three numbers, out loud"),
           ("04.M3", "You can tell #10, a messaging block and an account restriction apart"),
           ("04.M4", "One real EGP transfer has landed in the rail you quote (Vodafone Cash, working since 2026-12-06; InstaPay once set up from your bank account)")],
    "01": [("01.M1", "ID decision recorded in writing (currently: declined)"),
           ("01.M2", "You can find 3 posted buyer requests in 10 minutes")],
    "02": [("02.M1", "One real audit exists on a real site: 10 findings, each with a screenshot"),
           ("02.M2", "$1 PayPal receive-and-withdraw test run (still UNTESTED)")],
    "03": [("03.M1", "A payout account has actually received money"),
           ("03.M2", "Product opens on a phone and an old desktop; thumbnail legible at 300 px")],
    "05": [("05.M1", "A store was confirmed CONFIRMED_SLOW by an independent two-window run that passed verify_egypt_confirmed.py (0 today)"),
           ("05.M2", "D2 answered: the EGP founding price, from three comparable local quotes (open since 2026-11-14)"),
           ("05.M3", "D7 answered: is direct DM outreach governed campaign policy, or is this lane inbound-only?")],
}

EGYPT = ROOT.parent / "results" / "EGYPT"
QUEUE_CSV = EGYPT / "VERIFIED_EGYPT_QUEUE_2026-11-27.csv"
RULES_MD = ROOT.parent / "Deepseek_control" / "RULES.md"

BRIDGE = ROOT / "agent_bridge"
BRIDGE_DOC = ROOT / "AGENT_BRIDGE.md"
BRIDGE_MAX_CHARS = 6000
META_PLAN_XLSX = ROOT / "META_PLAN.xlsx"
META_OFFERS_SHEET = "04_OFFERS"
BLOCKERS_DOC = ROOT / "GATE_BLOCKERS.md"
BRIDGE_REQUIRED = (
    "Never send, post, DM",
    "Never write to a tracker",
    "Never mark anything `SENT`",
    "Never `git push`",
    "Never log in to",
    "Never edit `Deepseek_control\\RULES.md`",
    "Never invent state",
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


# ---------- pure helpers (unit-tested) ----------
def parse_sends(text: str) -> list[tuple[str, str, str]]:
    return re.findall(r"## (\d)\. (.+?) — score.*?```\n(.*?)```", text, re.S)


def lint_message(body: str) -> list[str]:
    lines = [l for l in body.strip().split("\n") if l.strip()]
    problems = []
    greeting = bool(lines) and re.match(r"\s*(صباح|مساء)\s+الخير", lines[0]) is not None
    body_lines = lines[1:] if greeting else lines
    if len(body_lines) > MAX_BODY_LINES:
        problems.append(f"{len(body_lines)} body lines (max {MAX_BODY_LINES})")
    if re.search(r"https?://|www\.|wa\.me|\.com\b", body):
        problems.append("contains a link")
    if re.search(r"[0-9\u0660-\u0669]{3,}", body):
        problems.append("contains a phone-like number")
    if re.search(r"[0-9\u0660-\u0669]+\s*(?:جنيه|EGP|دولار|\$)|\$\s?[0-9]", body):
        problems.append("contains a price/amount")
    for w in FORBIDDEN_WORDS:
        if re.search(w, body, re.I):
            problems.append(f"contains forbidden word /{w}/")
    return problems


def section(text: str, start_pat: str, end_pat: str) -> tuple[int, str]:
    """Return (line offset, text) of the part between two heading patterns; whole text if absent."""
    lines = text.splitlines()
    a = next((i for i, l in enumerate(lines) if re.search(start_pat, l)), None)
    b = next((i for i, l in enumerate(lines) if a is not None and i > a and re.search(end_pat, l)), None)
    if a is None:
        return 0, text
    return a + 1, "\n".join(lines[a + 1:b])


def dialect_hits(text: str, offset: int = 0) -> dict[str, list[int]]:
    hits: dict[str, list[int]] = {}
    for n, line in enumerate(text.splitlines(), 1 + offset):
        for d in DIALECT:
            if re.search(rf"(?<![{AR}]){re.escape(d)}(?![{AR}])", line):
                hits.setdefault(d, []).append(n)
    return hits


def prices_over_cap(text: str, cap: int = KHAMSAT_L1_CAP) -> list[tuple[int, int]]:
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        for m in re.finditer(r"(\d[\d,]*)\s*دولار|\$\s?(\d[\d,]*)", line):
            v = int((m.group(1) or m.group(2)).replace(",", ""))
            if v > cap:
                out.append((n, v))
    return out


def policy_premium_violations(text: str) -> list[str]:
    """Rows of the canonical price table that publish a $70 Khamsat Premium without a Level-2 qualifier."""
    return [l for l in text.splitlines()
            if l.startswith("| **") and "Khamsat" in l and "Premium" in l and "$70" in l and "Level 2" not in l]


def offer_row_violations(rows, cap: int = KHAMSAT_L1_CAP) -> list[str]:
    """Offer rows whose TIER NAME is Khamsat and whose price is above the Level-1 cap.

    The tier name (first cell) decides the platform, so a Fiverr row that merely mentions
    'Khamsat caps at $50' is not flagged. This is the workbook half of gate 01.2: PRICE_POLICY.md
    and the gig copy can both be clean while META_PLAN.xlsx still sells a $70 Khamsat tier.
    """
    out = []
    for row in rows:
        cells = ["" if c is None else str(c) for c in row]
        name = cells[0] if cells else ""
        if "khamsat" not in name.lower():
            continue
        amounts = [int(m.group(1).replace(",", ""))
                   for c in cells for m in re.finditer(r"\$\s?(\d[\d,]*)", c)]
        if any(a > cap for a in amounts):
            out.append(" | ".join(c for c in cells if c)[:160])
    return out


def workbook_offer_rows(path: Path = META_PLAN_XLSX) -> list[tuple[str, ...]]:
    """Rows of META_PLAN.xlsx `04_OFFERS`. Local import: only this gate needs openpyxl."""
    from openpyxl import load_workbook

    wb = load_workbook(path, data_only=True, read_only=True)
    try:
        ws = wb[META_OFFERS_SHEET]
        return [tuple("" if v is None else str(v) for v in r) for r in ws.iter_rows(values_only=True)]
    finally:
        wb.close()


def load_blockers(path: Path = None) -> dict[str, tuple[str, str]]:
    """Read GATE_BLOCKERS.md: {gate id: (blocker file, why)}. Missing file means no blocks."""
    path = path or BLOCKERS_DOC
    if not path.exists():
        return {}
    out: dict[str, tuple[str, str]] = {}
    for line in read(path).splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 3 or not re.fullmatch(r"\d{2}\.\d|B\d", cells[0]):
            continue  # header, separator, or prose
        out[cells[0]] = (cells[1].strip("`"), cells[2])
    return out


def apply_blockers(results: list[Result], blockers: dict[str, tuple[str, str]] | None = None,
                   root: Path = None) -> list[Result]:
    """FAIL -> BLOCKED only for a declared gate whose blocker file still exists.

    This is what makes --strict meaningful: a gate that is not declared, or that fails for a
    new reason, keeps FAIL and still exits 1. A declared gate whose evidence file is gone is
    a failure too - a block that cannot point at its reason is not a block.
    """
    blockers = load_blockers() if blockers is None else blockers
    root = root or ROOT
    out: list[Result] = []
    for gid, status, detail in results:
        entry = blockers.get(gid) if status == "FAIL" else None
        if not entry:
            out.append((gid, status, detail))
            continue
        rel, why = entry
        if (root / rel).exists():
            out.append((gid, "BLOCKED", f"{detail}\n        blocked by {rel}: {why}"))
        else:
            out.append((gid, "FAIL", f"{detail}\n        blocker {rel} is gone - the block no longer holds"))
    return out


def free_report_status(pack: Path) -> tuple[bool, str]:
    """Gate 04.3: the Lane A free report (skill 7, "inside 24 h") actually runs.

    SKILLS.md row 7 claims the report goes out in minutes; before this gate nothing
    checked that the tool exists or that its maths still matches the workbook. Runs the
    tool's own `selftest` in a subprocess, so a broken formula or a deleted file FAILs.
    """
    tool, tst = pack / "make_free_report.py", pack / "test_make_free_report.py"
    if not tool.exists():
        return False, f"{tool.name} is missing - skill 7 cannot be delivered"
    if not tst.exists():
        return False, f"{tst.name} is missing - the tool has no test that can fail"
    import subprocess

    p = subprocess.run([sys.executable, str(tool), "selftest"], cwd=str(pack),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (p.stdout or "") + (p.stderr or "")
    m = re.search(r"TOTAL:\s*(\d+)\s*passed,\s*(\d+)\s*failed", out)
    if p.returncode != 0 or not m:
        tail = out.strip().splitlines()[-1] if out.strip() else "no output"
        return False, f"selftest did not report (exit {p.returncode}): {tail}"
    passed, failed = int(m.group(1)), int(m.group(2))
    if failed or not passed:
        return False, f"selftest {passed} passed / {failed} failed"
    return True, f"selftest {passed}/{passed}, {tst.name} present"


def contact_leaks(text: str) -> list[tuple[int, str]]:
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        if any(p in line.lower() for p in PROHIBITION):
            continue  # a rule telling you not to do it is not a leak
        if re.search(r"واتس|تليجرام|@|https?://|wa\.me|\d{7,}", line):
            out.append((n, line.strip()[:100]))
    return out


def fawry_as_gulf_rail(text: str) -> list[tuple[int, str]]:
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        low = line.lower()
        if "fawry" in low and not any(k in low for k in ("egypt", "egyptian", "مصر", "never", "not a gulf")):
            out.append((n, line.strip()[:120]))
    return out


PRICE_RE = re.compile(r"\$\s?\d|\b\d[\d,]*\s*(?:جنيه|دولار|دولارات|EGP|USD)\b", re.I)


def price_claims(text: str) -> list[tuple[int, str]]:
    """Currency amounts outside a negation sentence. Lane 05 must carry no price until D2 is answered."""
    return [(n, line.strip()[:120]) for n, line in enumerate(text.splitlines(), 1)
            if PRICE_RE.search(line) and not any(w in line.lower() for w in PROHIBITION)]


def queue_counts(path: Path) -> tuple[int, int]:
    """(rows, rows whose reconciled_action starts with CONFIRMED) in the verified queue."""
    with path.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    confirmed = sum(1 for r in rows if (r.get("reconciled_action") or "").strip().upper().startswith("CONFIRMED"))
    return len(rows), confirmed


def route_b_value(text: str) -> str:
    m = re.search(r"ROUTE_B_LEGAL_CHECK\s*=\s*(\w+)", text)
    return m.group(1).lower() if m else ""


def preflight_placeholders(text: str) -> list[str]:
    """Keys in RULES.md that still hold a placeholder instead of a real value."""
    out = []
    for key in ("USER_AGENT", "VANTAGE"):
        m = re.search(rf"^{key}\s*=\s*(.*)$", text, re.M)
        val = (m.group(1).split("#")[0].strip() if m else "")
        if not val or re.search(r"PLACEHOLDER|TBD|<[^>]*>|xxx", val, re.I):
            out.append(key)
    return out


def py_paths(text: str) -> list[str]:
    """Every `*.py` path named in a document, normalised to forward slashes."""
    return sorted({m.group(0).replace("\\", "/") for m in re.finditer(r"[A-Za-z0-9_][A-Za-z0-9_./\\-]*\.py\b", text)})


def allowed_roots(text: str) -> list[str]:
    m = re.search(r"allowed_roots\s*=\s*\[(.*?)\]", text, re.S)
    return [a or b for a, b in re.findall(r"'([^']*)'|\"([^\"]*)\"", m.group(1))] if m else []


def token_literals(text: str) -> list[str]:
    """Bearer values that look real. Placeholders are fine; a live token is not."""
    bad = []
    for m in re.finditer(r'"(Bearer\s+[^"]+)"', text):
        v = m.group(1)
        if not re.search(r"\$\{|<[^>]*>|YOUR_|CHANGEME|TOKEN\b", v):
            bad.append(v[:14] + "...")
    return bad




# ---------- gates ----------
Result = tuple[str, str, str]  # id, status, detail


def lane04() -> list[Result]:
    res: list[Result] = []
    sends = ROOT / LANES["04"] / "SENDS_TODAY.md"
    msgs = parse_sends(read(sends))
    bad = [(n, b, lint_message(body)) for n, b, body in msgs if lint_message(body)]
    res.append(("04.1", "PASS" if msgs and not bad else "FAIL",
                f"{len(msgs) - len(bad)}/{len(msgs)} messages meet the gate (<= {MAX_BODY_LINES} lines after the greeting; no link, phone number, amount or bot/AI/subscription word)"
                + "".join(f"\n        #{n} {b}: {', '.join(p)}" for n, b, p in bad)))
    try:
        import lane_a_tracker as t
        rows = t.load()
        today = t.cairo_today().isoformat()
        invalid = [r["brand"] for r in rows if r["status"] not in t.STATUSES]
        future = [r["brand"] for r in rows if r["status"] in t.WENT_OUT and (not r["date"] or r["date"] > today)]
        sent = sum(1 for r in rows if r["status"] in t.WENT_OUT)
        ok = not invalid and not future
        res.append(("04.2", "PASS" if ok else "FAIL",
                    f"tracker consistent: {len(rows)} rows, {sent} logged as sent" + (f"; invalid status: {invalid}" if invalid else "") + (f"; SENT without a valid past/today date: {future}" if future else "")))
    except Exception as e:  # noqa: BLE001
        res.append(("04.2", "FAIL", f"tracker unreadable: {e}"))
    ok, detail = free_report_status(ROOT / "products" / "cod_returns_pack")
    res.append(("04.3", "PASS" if ok else "FAIL",
                f"the 24 h free report (skill 7) runs: {detail}"))
    return res


def lane01() -> list[Result]:
    d = ROOT / LANES["01"]
    gig = read(d / "KHAMSAT_GIG_PACK.txt")
    off, body = section(gig, r"---\s*3\)", r"---\s*4\)")  # the part marked "paste as-is"
    hits = dialect_hits(body, off)
    res: list[Result] = [("01.1", "FAIL" if hits else "PASS",
                          "Khamsat gig description (the paste-as-is section) is Modern Standard Arabic, zero dialect markers"
                          + (": " + ", ".join(f"{k}x{len(v)}" for k, v in hits.items()) + f" (lines {sorted({n for v in hits.values() for n in v})})" if hits else ""))]
    over = prices_over_cap(gig)
    pol = policy_premium_violations(read(ROOT / "PRICE_POLICY.md"))
    try:
        book = offer_row_violations(workbook_offer_rows())
    except (OSError, KeyError, ImportError) as e:  # missing workbook / sheet / openpyxl
        book = [f"META_PLAN.xlsx {META_OFFERS_SHEET} unreadable: {type(e).__name__}: {e}"]
    res.append(("01.2", "FAIL" if over or pol or book else "PASS",
                f"no published Khamsat tier above ${KHAMSAT_L1_CAP} (Level 1 cap)"
                + (f"; gig pack: {sorted({v for _, v in over})} at lines {sorted({n for n, _ in over})}" if over else "")
                + ("; PRICE_POLICY.md still lists $70 for Khamsat without 'Level 2'" if pol else "")
                + (f"; META_PLAN.xlsx {META_OFFERS_SHEET}: {book}" if book else "")))
    leaks = []
    for f in ("KHAMSAT_GIG_PACK.txt", "KHAMSAT_PROPOSAL_TEMPLATE.txt", "KHAMSAT_REPLY_PASTE.txt"):
        leaks += [(f, n, s) for n, s in contact_leaks(read(d / f))]
    res.append(("01.5", "FAIL" if leaks else "PASS",
                "no contact details or off-platform invitations in Khamsat copy" + "".join(f"\n        {f}:{n}: {s}" for f, n, s in leaks)))
    return res


def lane02() -> list[Result]:
    d = ROOT / LANES["02"]
    found = []
    for p in sorted(d.rglob("*.md")):
        if "_superseded" in str(p) or p.name == "SKILLS.md":
            continue
        found += [(p.relative_to(d).as_posix(), n, s) for n, s in fawry_as_gulf_rail(read(p))]
    res: list[Result] = [("02.4", "FAIL" if found else "PASS",
                          "Fawry never quoted as a Gulf payment rail" + "".join(f"\n        {f}:{n}: {s}" for f, n, s in found))]
    csv_path = d / "TIER1_PDF_LANE_2026-12-04" / "PARTNER_TARGETS.csv"
    with csv_path.open(encoding="utf-8", newline="") as fh:
        n = sum(1 for r in csv.DictReader(fh) if (r.get("url") or "").strip())
    res.append(("02.2", "PASS" if n >= 25 else "FAIL", f"{n}/25 verified prospects with a URL in PARTNER_TARGETS.csv"))
    return res


def lane03() -> list[Result]:
    blocked = ROOT / LANES["03"] / "etsy_research_r1_pilot" / "evidence" / "BLOCKED.md"
    return [("03.1", "FAIL" if blocked.exists() else "PASS",
             "real Page-1 data exists for the 3 pilot keywords" + (" - evidence/BLOCKED.md says the pilot was blocked (no live data)" if blocked.exists() else ""))]


def lane05() -> list[Result]:
    d = ROOT / LANES["05"]
    readme = read(d / "README.md")
    rules = read(RULES_MD)
    total, confirmed = queue_counts(QUEUE_CSV)
    stated = f"{confirmed} confirmed" in readme and re.search(rf"\b{total}\b", readme) is not None
    res: list[Result] = [("05.1", "PASS" if stated else "FAIL",
                          f"README states the queue as measured: {total} domains, {confirmed} confirmed"
                          + ("" if stated else " - README does not repeat the queue file's counts"))]
    leaks = []
    for p in sorted(d.glob("*")):
        if p.suffix.lower() in (".md", ".txt"):
            leaks += [(p.name, n, s) for n, s in price_claims(read(p))]
    res.append(("05.2", "FAIL" if leaks else "PASS",
                "no price in this lane's copy until D2 is answered" + "".join(f"\n        {f}:{n}: {s}" for f, n, s in leaks)))
    rb = route_b_value(rules)
    blocked = "direct email" in readme.lower() and "block" in readme.lower()
    res.append(("05.3", "PASS" if rb == "no" and blocked else "FAIL",
                f"direct email stays blocked (RULES.md ROUTE_B_LEGAL_CHECK = {rb or 'missing'}"
                + (", README says so)" if blocked else ", README does not say so)")))
    missing = preflight_placeholders(rules)
    res.append(("05.4", "PASS" if not missing else "FAIL",
                "RULES.md USER_AGENT and VANTAGE hold real values" + (f" - still placeholder: {missing}" if missing else "")))
    return res


GATES = {"01": lane01, "02": lane02, "03": lane03, "04": lane04, "05": lane05}


def bridge() -> list[Result]:
    """The shared agent-bridge surface (MCP SuperAssistant G) — runs once, before the lanes."""
    instr = read(BRIDGE / "instructions.md")
    missing = [t for t in BRIDGE_REQUIRED if t not in instr]
    res: list[Result] = [("B1", "PASS" if not missing and len(instr) <= BRIDGE_MAX_CHARS else "FAIL",
                          f"instructions.md carries all {len(BRIDGE_REQUIRED)} prohibitions within {BRIDGE_MAX_CHARS} chars ({len(instr)})"
                          + (f"; missing: {missing}" if missing else ""))]
    paths = py_paths(read(BRIDGE_DOC))
    gone = [p for p in paths if not (ROOT.parent / p).exists()]
    res.append(("B2", "PASS" if paths and not gone else "FAIL",
                f"all {len(paths)} command paths named in AGENT_BRIDGE.md exist" + (f"; missing: {gone}" if gone else "")))
    pol = read(BRIDGE / "runner.policy.toml")
    roots = allowed_roots(pol)
    scoped = bool(re.search(r"allow_cwd_anywhere\s*=\s*false", pol)) and any(Path(r).is_dir() for r in roots)
    res.append(("B3", "PASS" if scoped else "FAIL",
                "runner policy scoped: allow_cwd_anywhere=false, allowed_roots=" + str(roots or "missing")))
    cfg = read(BRIDGE / "mcp-config.example.json")
    try:
        json.loads(cfg)
        bad = token_literals(cfg)
        err = ""
    except ValueError as e:  # noqa: BLE001
        bad, err = [], f"invalid JSON: {e}"
    res.append(("B4", "PASS" if not bad and not err else "FAIL",
                "mcp-config.example.json is valid JSON with a placeholder token, not a live one"
                + (f"; problem: {err}" if err else "") + (f"; looks like a real token: {bad}" if bad else "")))
    return res



def main(argv: list[str] | None = None) -> int:
    # A Windows console defaults to cp1252 and the Arabic gate details raise UnicodeEncodeError
    # mid-report (exit 1, lanes after 01 never printed). Force UTF-8 with replacement instead.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):  # already UTF-8, or not a TextIOWrapper
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lane", choices=sorted(LANES))
    ap.add_argument("--strict", action="store_true",
                    help="exit 1 on any FAIL that GATE_BLOCKERS.md does not declare blocked")
    args = ap.parse_args(argv)
    counts = {"PASS": 0, "FAIL": 0, "BLOCKED": 0, "MANUAL": 0}
    blockers = load_blockers()
    live_fail = any_fail = False
    if not args.lane:
        print(f"\n== 00  AGENT_BRIDGE  (SHARED) ==")
        for gid, status, detail in apply_blockers(bridge(), blockers):
            print(f"  {status:6s} {gid}  {detail}")
            counts[status] += 1
            if status == "FAIL":
                any_fail = True
    for lane in ([args.lane] if args.lane else ["04", "01", "02", "03", "05"]):
        print(f"\n== {lane}  {LANES[lane]}  ({LANE_STATE[lane]}) ==")
        try:
            results = GATES[lane]()
        except OSError as e:
            print(f"  missing file: {e}")
            return 2
        for gid, status, detail in apply_blockers(results, blockers):
            print(f"  {status:6s} {gid}  {detail}")
            counts[status] += 1
            if status == "FAIL":
                any_fail = True
                live_fail = live_fail or lane == "04"
        for gid, text in MANUAL_GATES.get(lane, []):
            print(f"  MANUAL {gid}  {text}")
            counts["MANUAL"] += 1
    print(f"\n{counts['PASS']} PASS · {counts['FAIL']} FAIL · {counts['BLOCKED']} BLOCKED"
          f" · {counts['MANUAL']} MANUAL"
          + ("  — live lane has a FAIL" if live_fail else "")
          + ("  — declared in GATE_BLOCKERS.md" if counts["BLOCKED"] else ""))
    return 1 if (live_fail or (args.strict and any_fail)) else 0


if __name__ == "__main__":
    sys.exit(main())
