#!/usr/bin/env python3
"""Which research files must a coach read before answering this question? (no AI)

Run it before every reply. It ranks the coach's research files two ways and keeps the better:
  1. the INDEX: the persona.md index lines, the system map rows, and each file's frontmatter
     (title, covers, answers)
  2. the BODY: the passages inside each file. A question about feeling unhappy after reaching
     your goals can then find a Goethe passage on happiness even when no index line mentions it.
     A body match needs two shared word stems, or one stem the passage keeps returning to, so a
     single passing word ("price") cannot pull in an unrelated file.

Output:
  BROAD      3+ files match about equally, or the best match is weak: read research/_system-map.md
             first, then the listed files
  NARROW     one or two files clearly match: read just those
  NO MATCH   nothing in the research matches: the question is probably outside the person's
             documented material. Say so in character; do not fill the gap from general knowledge.

It then adds the top file's first `read_with` partner (the file its author said goes with it),
so material split across two closely linked files is read together even when the question's
wording only matches one of them.

For each listed file it also prints the best-matching passage (read that section first) and
the file's health band from coach-health.json (if present). For a `thin` topic the coach
should say it has not gone deep on it.

Usage:
  python3 route_question.py <persona-dir> "the user's question"
  python3 route_question.py <persona-dir> "the user's question" --json
  python3 route_question.py <persona-dir> "..." --max-files 3

Exit codes: 0 always when it ran, 2 on bad arguments.
"""

import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_quotes as cq  # noqa: E402
import coach_health as ch  # noqa: E402

MIN_SCORE = 0.05        # below this a file does not count as a match
CLOSE_RATIO = 0.6       # a file "matches about equally" if it scores >= 60% of the top file
BROAD_AT = 3            # this many equal matches means a broad question
WEAK_TOP = 0.3          # a weak best match with 2+ close files also counts as broad
VERY_WEAK_TOP = 0.2     # a very weak best match is treated as a broad question
BODY_MIN = 0.12         # a passage must reach this cosine to count
BODY_SHARED = 2         # ... and share at least this many word stems with the question,
BODY_TOPICAL_TF = 2     # ... or share one stem the passage is clearly ABOUT (it uses it this often)
BODY_BOOST = 1.2        # passage scores run lower than index scores; scale them up
EXTRA_READ_WITH = 1     # also read this many of the top file's `read_with` partners
CHUNK_MIN_WORDS = 40    # merge short lines into passages of about this size
CHUNK_MAX_WORDS = 140


# --------------------------------------------------------------------------- text helpers
_SUFFIXES = ("ations", "ation", "ments", "ment", "ness", "ingly", "ing", "edly", "ed", "ly", "ies", "es", "s")


def stem(word):
    for suf in _SUFFIXES:
        if word.endswith(suf) and len(word) - len(suf) >= 3:
            word = word[: -len(suf)]
            break
    if word.endswith("y") and len(word) > 3:
        word = word[:-1] + "i"
    return word


def toks(text):
    out = []
    for w in re.findall(r"[^\W\d_]{3,}", cq.norm(text)):
        if w in ch.STOP:
            continue
        if w.isascii():
            w = stem(w)
        elif w.startswith("\u0627\u0644") and len(w) > 4:  # Arabic "al-" prefix
            w = w[2:]
        out.append(w)
    return out


def chunk_body(body):
    """Split a research file body into passages: (heading, text)."""
    body = re.sub(r"```.*?```", "", body, flags=re.S)
    heading, units, out = "", [], []
    buf, words = [], 0

    def flush():
        nonlocal buf, words
        if buf:
            out.append((heading, " ".join(buf)))
        buf, words = [], 0

    for block in re.split(r"\n\s*\n", body):
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        para = []
        for ln in lines + [""]:
            is_bullet = bool(re.match(r"^([-*]|\d+[.)])\s", ln))
            is_head = ln.startswith("#")
            if para and (is_bullet or is_head or not ln):
                units.append(("p", " ".join(para)))
                para = []
            if is_head:
                units.append(("h", ln.lstrip("# ").strip()))
            elif is_bullet:
                units.append(("p", ln))
            elif ln:
                para.append(ln)
    for kind, text in units:
        if kind == "h":
            flush()
            heading = text[:70]
            continue
        n = len(text.split())
        if buf and words + n > CHUNK_MAX_WORDS:
            flush()
        buf.append(text)
        words += n
        if words >= CHUNK_MIN_WORDS:
            flush()
    flush()
    return out


def cosine_scores(question, docs):
    """TF-IDF cosine of the question against each doc. Returns {key: (score, n_shared, max_tf)}."""
    keys = sorted(docs)
    counts = {k: Counter(toks(docs[k])) for k in keys}
    df = Counter()
    for c in counts.values():
        df.update(c.keys())
    n = len(keys)
    idf = {t: math.log((n + 1) / (df[t] + 1)) + 1 for t in df}

    def vec(counter):
        return {t: (1 + math.log(c)) * idf.get(t, 1.0) for t, c in counter.items()}

    qc = Counter(toks(question))
    qv = vec(qc)
    qn = math.sqrt(sum(v * v for v in qv.values())) or 1.0
    out = {}
    for k in keys:
        dv = vec(counts[k])
        dn = math.sqrt(sum(v * v for v in dv.values())) or 1.0
        shared = [t for t in qv if t in dv]
        dot = sum(qv[t] * dv[t] for t in shared)
        out[k] = (dot / (qn * dn), len(shared), max((counts[k][t] for t in shared), default=0))
    return out


def load_bands(persona_dir):
    path = persona_dir / "coach-health.json"
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return {stem_: t.get("band", "unknown") for stem_, t in data.get("topics", {}).items()}


# --------------------------------------------------------------------------- routing
def route(persona_dir, question, max_files=3, partners=EXTRA_READ_WITH):
    research = persona_dir / "research"
    files = ch.topic_files(research) if research.is_dir() else []
    if not files:
        return {"route": "no_research", "files": [], "question": question}
    stems = [f.stem for f in files]
    index = ch.index_blocks(persona_dir, stems)

    meta_by_stem, index_docs, chunk_docs, chunk_info = {}, {}, {}, {}
    for f in files:
        meta, body = ch.vr.parse_frontmatter(ch.read_raw(f))
        meta = meta or {}
        meta_by_stem[f.stem] = meta
        extra = [str(meta.get("title", "")), str(meta.get("covers", ""))]
        for field in ("answers", "keywords"):  # keywords: everyday words a user would say
            value = meta.get(field)
            if isinstance(value, list):
                extra += value * (2 if field == "keywords" else 1)
        index_docs[f.stem] = index.get(f.stem, "") + " " + " ".join(extra)
        for i, (heading, text) in enumerate(chunk_body(body)):
            key = f"{f.stem}#{i}"
            chunk_docs[key] = heading + " " + text
            chunk_info[key] = (heading, text)

    idx_scores = cosine_scores(question, index_docs)
    body_best = {}  # stem -> (score, heading, text)
    if chunk_docs:
        for key, (score, shared, max_tf) in cosine_scores(question, chunk_docs).items():
            topical = shared >= 1 and max_tf >= BODY_TOPICAL_TF
            if score < BODY_MIN or not (shared >= BODY_SHARED or topical):
                continue
            stem_ = key.split("#", 1)[0]
            if stem_ not in body_best or score > body_best[stem_][0]:
                body_best[stem_] = (score, *chunk_info[key])

    final = {}
    for s in stems:
        i_score = idx_scores[s][0] if idx_scores.get(s, (0, 0, 0))[1] >= 1 else 0.0
        b_score = body_best[s][0] * BODY_BOOST if s in body_best else 0.0
        final[s] = (max(i_score, b_score), "body" if b_score > i_score else "index")
    ranked = sorted(((sc, s, via) for s, (sc, via) in final.items()), key=lambda x: (-x[0], x[1]))
    top = ranked[0][0]
    if top < MIN_SCORE:
        return {"route": "no_match", "files": [], "question": question}

    close = [r for r in ranked if r[0] >= max(MIN_SCORE, CLOSE_RATIO * top)]
    weak = top < WEAK_TOP
    kind = "broad" if (len(close) >= BROAD_AT or (weak and len(close) >= 2) or top < VERY_WEAK_TOP) else "narrow"
    chosen = close[:max_files] if kind == "broad" else [r for r in ranked if r[0] >= max(MIN_SCORE, 0.5 * top)][:2]

    bands = load_bands(persona_dir)
    out = []
    for score, stem_, via in chosen:
        rw = meta_by_stem[stem_].get("read_with", [])
        entry = {"file": str(research / f"{stem_}.md"), "topic": stem_, "match": round(score, 2),
                 "via": via, "band": bands.get(stem_, "unknown"),
                 "read_with": rw if isinstance(rw, list) else []}
        if stem_ in body_best:
            _, heading, text = body_best[stem_]
            entry["best_passage"] = {"section": heading, "starts": " ".join(text.split()[:14])}
        out.append(entry)
    if partners and out:
        have, added = {e["topic"] for e in out}, 0
        for partner in out[0]["read_with"]:
            partner = ch.vr.stem(str(partner))
            if partner in stems and partner not in have:
                prw = meta_by_stem[partner].get("read_with", [])
                out.append({"file": str(research / f"{partner}.md"), "topic": partner, "match": None,
                            "via": "read_with", "partner_of": out[0]["topic"], "band": bands.get(partner, "unknown"),
                            "read_with": prw if isinstance(prw, list) else []})
                have.add(partner)
                added += 1
                if added >= partners:
                    break
    result = {"route": kind, "files": out, "question": question}
    smap = research / "_system-map.md"
    if kind == "broad" and smap.is_file():
        result["read_first"] = str(smap)
    return result


def render(r):
    lines = [f"Question: {r['question']}", ""]
    if r["route"] == "no_research":
        lines.append("ROUTE: NO RESEARCH FOLDER. Answer from persona.md only and say you have not gone deep on this.")
        return "\n".join(lines)
    if r["route"] == "no_match":
        lines += ["ROUTE: NO MATCH",
                  "Nothing in this coach's research matches the question. Check persona.md > Topics They Defer On.",
                  "If it is outside his documented material, say so in character and, at most, reason from his",
                  "principles while marking it as extension. Do not fill the gap from general knowledge."]
        return "\n".join(lines)
    lines.append(f"ROUTE: {r['route'].upper()}")
    if r.get("read_first"):
        lines.append(f"READ FIRST: {r['read_first']}")
    lines.append("READ:")
    for i, f in enumerate(r["files"], 1):
        rw = f" (read with: {', '.join(f['read_with'])})" if f["read_with"] else ""
        if f["via"] == "read_with":
            lines.append(f"  {i}. {f['file']}   also read: first read_with partner of {f['partner_of']}, band {f['band']}")
            continue
        lines.append(f"  {i}. {f['file']}   match {f['match']} via {f['via']}, band {f['band']}{rw}")
        bp = f.get("best_passage")
        if bp:
            sec = f"[{bp['section']}] " if bp["section"] else ""
            lines.append(f"       best passage: {sec}\"{bp['starts']}...\"")
    thin = [f["topic"] for f in r["files"] if f["band"] == "thin"]
    if thin:
        lines.append(f"THIN: {', '.join(thin)}. Say in character that you have not gone deep on this, and stay within the file.")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("persona_dir")
    ap.add_argument("question", nargs="+")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-files", type=int, default=3)
    ap.add_argument("--extra", type=int, default=EXTRA_READ_WITH, help="how many read_with partners to add (0 = none)")
    args = ap.parse_args()
    persona_dir = Path(args.persona_dir).expanduser()
    if not persona_dir.is_dir():
        print(f"ERROR: {persona_dir} is not a directory", file=sys.stderr)
        return 2
    result = route(persona_dir, " ".join(args.question), args.max_files, args.extra)
    print(json.dumps(result, indent=2) if args.json else render(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
