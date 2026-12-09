"""Plain-language and coverage checks over the copy deck.
Usage: python -I check_copy.py DECK.md [JOURNEY.md] [src/rag.py] [src/app.py]
src/app.py defaults to the file next to src/rag.py."""
import re, sys
rows = []
for line in open(sys.argv[1], encoding="utf-8"):
    m = re.match(r"\| ([a-z0-9_]+) \| (.+) \|$", line.rstrip("\n"))
    if m and m.group(1) not in ("key",):
        rows.append((m.group(1), m.group(2)))
BANNED = ["oops", "sorry", "whoops", "profile", "utilize", "leverage", "please note", "unfortunately", "just", "passages?", "citations?"]
def syll(w):
    w = w.lower(); n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and n > 1: n -= 1
    return max(n, 1)
bad = 0; allwords = 0; allsyl = 0; allsent = 0
for k, t in rows:
    if k.endswith("_join"): continue
    text = re.sub(r"\{[^}]*\}", "x", t)
    probs = []
    if "!" in text: probs.append("exclamation")
    if re.search(r"[\U0001F300-\U0001FAFF☀-➿]", text): probs.append("emoji")
    for b in BANNED:
        if re.search(r"\b" + b + r"\b", text, re.I): probs.append("banned:" + b)
    for s in [s for s in re.split(r"(?<=[.?:])\s+", text) if s.strip()]:
        ws = re.findall(r"[A-Za-z']+", s)
        if len(ws) > 20: probs.append(f"long sentence ({len(ws)}): {s[:40]}")
        allsent += 1
    ws = re.findall(r"[A-Za-z']+", text); allwords += len(ws); allsyl += sum(syll(w) for w in ws)
    if probs: bad += 1; print("FAIL", k, probs)
print(f"strings checked: {len(rows)}; failing: {bad}")
fk = 0.39 * allwords / max(allsent, 1) + 11.8 * allsyl / max(allwords, 1) - 15.59
print(f"words {allwords}, sentences {allsent}, Flesch-Kincaid grade ~ {fk:.1f}")

# --- coverage checks against src/rag.py and the deck ---
deck = dict(rows)
full = open(sys.argv[1], encoding="utf-8").read()
rag = open(sys.argv[3], encoding="utf-8").read() if len(sys.argv) > 3 else ""
extra = []
if rag:
    body = rag[rag.index("def study_label"):rag.index("def evidence_line")]
    labels = set(re.findall(r'return "([^"]+)"', body))
    # each technical label needs its own gloss row (gloss_<label>) that starts "A <label> ...",
    # because the evidence line is where the label first appears
    for lab in sorted(labels - {"study"}):
        key = "gloss_" + re.sub(r"[- ]", "_", lab)
        g = deck.get(key, "")
        if not re.match(r"An? " + re.escape(lab) + r"\b", g): extra.append(f"study label has no gloss row {key}: {lab}")
    if "sources_gloss" in deck: extra.append("sources_gloss still present: gloss belongs under the evidence line")
    print("study labels from rag.py:", ", ".join(sorted(labels)))
    steps = set(re.findall(r'report\(\s*f?"([^"]+)"', rag))
    for st in sorted(steps):
        norm = re.sub(r"\{[^}]*\}", "{}", st)
        head = norm.split("{}")[0].strip()
        if re.search(r"\bpassages?\b", st, re.I):
            # jargon in the code: the deck must list it as a BUILD ITEM and carry a replacement row
            listed = any("BUILD ITEM" in l and head in re.sub(r"\{[^}]*\}", "{}", l) for l in full.splitlines())
            if not listed: extra.append(f"rag.py step with jargon not listed as BUILD ITEM: {st}")
            print("pending build item (code string still has jargon):", st)
        elif head and head not in re.sub(r"\{[^}]*\}", "{}", full):
            extra.append(f"rag.py progress step not in deck: {st}")
    for key in ("step_search", "step_found", "step_check", "prog_checked"):
        if key not in dict(rows): extra.append(f"replacement row missing: {key}")
    print("progress steps from rag.py:", len(steps))
for k in ("limit_session", "limit_daily", "ask_cut_note"):
    t = deck.get(k, "")
    if not (re.search(r"\d", t) or re.search(r"\{(max|limit)\}", t)): extra.append(f"{k}: no number")
    if not re.search(r"\b(because|keeps|to keep)\b", t, re.I): extra.append(f"{k}: no reason word")
    # limit_session is exempt from the next-step rule (Phase 6 revision 1): its only next step is the refresh workaround, which JOURNEY Screen 2 forbids it to describe
    if k != "limit_session" and not re.search(r"come back|shorten|try again|start a new session", t, re.I): extra.append(f"{k}: no next step")
forms = {t for k, t in rows if k == "nopapers_message"}
if len(forms) != 1: extra.append(f"nopapers_message forms: {len(forms)}")
if forms:
    msg = next(iter(forms))
    n = sum(open(f, encoding="utf-8").read().count(msg) for f in sys.argv[2:3])
    print(f"nopapers string occurrences in JOURNEY.md: {n}")
    if len(sys.argv) > 2 and n != 1: extra.append(f"nopapers string in JOURNEY.md {n} times, expected 1")
    if "No papers matched" in full or (len(sys.argv) > 2 and "No papers matched" in open(sys.argv[2], encoding="utf-8").read()):
        extra.append("old no-papers string still present")
for l in full.splitlines():
    if "BUILD ITEM" in l or l.startswith("4. Same word"): continue
    if re.match(r"\| [a-z0-9_]+ \|", l): continue
    if re.search(r"\b(passages?|citations?)\b", l, re.I): extra.append("jargon in deck prose: " + l[:60])
# new conditional-copy checks
for k in ("onb_reason_first_blocked", "onb_reason_edit_blocked", "md_note_blocked", "md_confirm_blocked", "footer_saved_blocked"):
    if k not in deck: extra.append(f"missing blocked variant: {k}")
    elif "saved in this browser" in deck[k].lower() or "removes them from this browser" in deck[k].lower(): extra.append(f"{k} still claims browser storage")
if "drugs" not in deck.get("nopapers_pro", ""): extra.append("nopapers_pro does not name drugs")
if "training or food" not in deck.get("nopapers_next", ""): extra.append("nopapers_next not conditional")
if re.search(r"per visit|per-visit", deck.get("limit_session", ""), re.I) or "session" not in deck.get("limit_session", ""): extra.append("limit_session must say session")
if "Might not fit you" not in full.split("## Global")[0]: extra.append("Might not fit you: not in lead-in rule")
if full.count("BUILD ITEM") < 6: extra.append("expected at least 6 BUILD ITEM lines in deck")
if len(sys.argv) > 2:
    j = open(sys.argv[2], encoding="utf-8").read()
    if "BUILD ITEM" not in j: extra.append("JOURNEY.md has no BUILD ITEMs")
    if re.search(r"per visit|per-visit|limit_visit|Visit limit", j): extra.append("JOURNEY.md still says per visit / visit limit")
    if "one-line gloss" in j: extra.append("JOURNEY.md says one-line gloss")
# --- reader-facing strings in src/app.py must not use banned words unless listed as a BUILD ITEM ---
import io, os, tokenize
app_path = sys.argv[4] if len(sys.argv) > 4 else (os.path.join(os.path.dirname(os.path.abspath(sys.argv[3])), "app.py") if len(sys.argv) > 3 else "")
if app_path and os.path.exists(app_path):
    src = open(app_path, encoding="utf-8").read()
    hits = 0
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type != tokenize.STRING or tok.string.lstrip("rbfuRBFU").startswith(('"""', "'''")): continue
        txt = tok.string
        if re.search(r"\b(passages?|citations?)\b", txt, re.I):
            hits += 1
            body = txt.lstrip("rbfuRBFU")[1:-1]
            listed = any(l.startswith("- BUILD ITEM") and body in l for l in full.splitlines())
            print(f"app.py line {tok.start[0]} banned word in reader-facing string: {body}" + (" (listed as BUILD ITEM)" if listed else ""))
            if not listed: extra.append(f"src/app.py:{tok.start[0]} banned word in a reader-facing string, not a BUILD ITEM: {body}")
    print("app.py reader-facing strings with banned words:", hits)
# --- header string count ---
mh = re.search(r"\((\d+) strings\)", full)
if not mh or int(mh.group(1)) != len(rows): extra.append(f"deck header string count {mh.group(1) if mh else None} != {len(rows)}")
# --- BUILD ITEM lists in deck and JOURNEY must match ---
if len(sys.argv) > 2:
    j = open(sys.argv[2], encoding="utf-8").read()
    bi = lambda t: [l for l in t.splitlines() if l.startswith("- BUILD ITEM:")]
    db, jb = bi(full), bi(j)
    print(f"BUILD ITEM lines: deck {len(db)}, JOURNEY {len(jb)}")
    if db != jb: extra.append("BUILD ITEM lists differ between deck and JOURNEY.md: " + "; ".join(x[:50] for x in set(db) ^ set(jb)))
    if "visit count" in j: extra.append("JOURNEY.md says visit count")
# --- phase 5 final-pass content checks ---
for k in ("footer_saved_blocked", "md_note_blocked"):
    if "reloaded or closed" not in deck.get(k, ""): extra.append(f"{k}: must say reloaded or closed")
if re.search(r"until you close this page", full + (open(sys.argv[2], encoding="utf-8").read() if len(sys.argv) > 2 else "")): extra.append("old 'until you close this page' wording present")
for k in ("nopapers_pro", "footer_medical_2"):
    if "extreme dieting" not in deck.get(k, ""): extra.append(f"{k} does not name extreme dieting")
nn = deck.get("nopapers_next", "")
if not re.match(r"Questions about pain, injury", nn) or "however they are worded" not in nn: extra.append("nopapers_next must state the medical branch first")
if "UTC" in deck.get("limit_daily", ""): extra.append("limit_daily states UTC before the timezone build item is resolved")
if not any("BUILD ITEM" in l and "AT TIME ZONE" in l for l in full.splitlines()): extra.append("daily reset timezone BUILD ITEM missing")
fl = deck.get("footer_logged", "")
if "question" not in fl or "search terms" not in fl or "answers" not in fl or "logged" not in fl: extra.append("footer_logged incomplete")
if "so all of it is sent" not in deck.get("ask_cut_note", ""): extra.append("ask_cut_note: end-kept wording")
for k in ("step_search", "step_found"):
    if "from the papers" not in deck.get(k, ""): extra.append(f"{k}: missing 'from the papers'")
for e in extra: print("FAIL", e)
print(f"coverage checks failing: {len(extra)}")
sys.exit(1 if bad or extra else 0)
