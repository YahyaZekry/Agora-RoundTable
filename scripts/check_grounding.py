#!/usr/bin/env python3
"""Do the numbers, quotes and names in a coach's answer appear in ANY of his sources? (no AI)

A coach can sound right while inventing a statistic, a quotation or a book. This script reads an
answer and flags what it cannot find anywhere in the persona folder (persona.md, research/,
transcripts/, inbox/). evals/ is never read.

Checked:
  figures  numbers of 10+, percentages, "30 million", years, and spelled forms such as "thirty
           million" or "fifty or sixty million". Digits and words are compared by value.
  quotes   anything in double quotes of 5+ words (checked word for word, ignoring punctuation).
           Not checked, unless the coach attributes it to himself ("as I wrote, ..."):
           a rhetorical question ("ask yourself not "what else do I need to know?"") and words
           put in someone else's mouth ("people say "it is only for a few years"").
  names    capitalised names and titles in mid-sentence (LOW confidence: shown, not counted)

For each figure it says where it was found:
  research          in persona.md or research/ (the coach could have read it)
  transcripts-only  real, but only in transcripts/ or inbox/, never mined into research/ (an
                    unmined gap: coaches never read transcripts, so /coach-update must add it)
  none              in no file: invented, or from the model's own memory
  context-mismatch  the value exists in the sources but next to a different unit ("300 miles" vs
                    "300 years"): check it means the same thing

Figures the user gave in the question (evals/questions.json) are ignored; they are not the coach's claims.

Usage:
  python3 check_grounding.py <persona-dir> --answers <persona-dir>/evals/answers.json
  python3 check_grounding.py <persona-dir> --text "a reply pasted from a chat"
  python3 check_grounding.py <persona-dir> --file reply.txt

With --answers it writes evals/grounding.json, which eval_fidelity.py score reads.
Add --no-write to skip that, --json to print JSON, --fail-on-ungrounded to exit 1 if anything
is in no source.

Exit codes: 0 normally, 1 with --fail-on-ungrounded and an ungrounded item, 2 bad arguments.
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_quotes as cq  # noqa: E402

TEXT_SUFFIXES = cq.TEXT_SUFFIXES
ONES = {w: i for i, w in enumerate("one two three four five six seven eight nine".split(), 1)}
TEENS = {w: 10 + i for i, w in enumerate(
    "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * i for i, w in enumerate(
    "twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}
MULT = {"hundred": 100, "thousand": 1e3, "million": 1e6, "billion": 1e9, "trillion": 1e12}
_NUM = (r"(?:(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:[- ](?:one|two|three|four|five|six|seven|eight|nine))?"
        r"|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|ten"
        r"|one|two|three|four|five|six|seven|eight|nine)")
SPELLED_RE = re.compile(rf"\b(?P<a>{_NUM})(?:\s*(?:or|to|and)\s*(?P<b>{_NUM}))?\s+"
                        r"(?P<m>hundred|thousand|million|billion|trillion|percent|per cent)"
                        r"(?:\s+(?P<m2>thousand|million|billion|trillion))?\b", re.I)
SKIP_UNITS = set("""and the who that which are were was had have with for from per but not than then also has can will would
they their this these those you your our his her its one two three four five six seven eight nine ten each every
more most over under about around some other only just""".split())
DIGIT_RE = re.compile(r"(?<![\w.,])(?P<n>\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)")
UNIT_SPACED_RE = re.compile(r"^\s*(?P<u>%|(?:percent|per cent|thousand|million|billion|trillion)\b)", re.I)
UNIT_ATTACHED_RE = re.compile(r"^(?P<u>[kKmM]|bn)(?![A-Za-z])")
QUOTE_RE = re.compile(r'(?<!\w)["\u201c\u00ab](?=[\w$\[(])(?P<q>[^"\u201c\u201d\u00ab\u00bb\n]{20,}?)(?<=\S)["\u201d\u00bb]')
NEAR = 0.85
# "as I have put it", "I once wrote", "in my book": the coach presents the quote as his own words
SELF_ATTRIB_RE = re.compile(
    r"(\bas I(?:'ve| have| once| used to)?\s+(?:put it|said|say|wrote|write|written|argued|called it)\b"
    r"|\bI(?:'ve| have| once| used to| always)?\s+(?:said|wrote|written|argued|called it|used to say)\b"
    r"|\bmy (?:words|phrase|book|essay|line)\b|\bin my (?:book|essay|writing|lecture)s?\b)[^.!?\n]{0,40}$", re.I)
# "people say", "they tell you", "the strong man who says": someone else's words, not his claim.
# A second quote after "or"/"and" ("they say "x" or "y"") keeps the same speaker.
OTHER_VOICE_RE = re.compile(
    r"\b(?:people|they|he|she|someone|everyone|everybody|colleagues?|man|woman|who|you)\s+"
    r"(?:say|says|said|ask|asks|asked|tell|tells|told|think|thinks)\b(?:\s+\w+){0,3}[\s,:]*"
    r"(?:[\"\u201c][^\"\u201d\n]*[\"\u201d]\s*(?:,|or|and)\s*)*$", re.I)


def words_to_num(phrase):
    total = 0
    for w in re.split(r"[- ]", phrase.lower()):
        total += ONES.get(w) or TEENS.get(w) or TENS.get(w) or 0
    return total


def next_unit(text, end):
    """The word right after a figure ("300 MILES", "30 million PEOPLE"), lightly normalised, or None."""
    m = re.match(r"\s+(?:of\s+)?([A-Za-z]{3,})", text[end:])
    if not m:
        return None
    w = m.group(1).lower()
    if w in SKIP_UNITS:
        return None
    return w[:-1] if len(w) > 4 and w.endswith("s") else w


def figures(text):
    """Return a list of (display, key, kind, unit_word); key is (unit_class, value)."""
    text = cq.ascii_digits(text)
    out = []
    for m in SPELLED_RE.finditer(text):
        unit = m.group("m").lower().replace("per cent", "percent")
        m2 = (m.group("m2") or "").lower()
        for part in (m.group("a"), m.group("b")):
            if not part:
                continue
            base = words_to_num(part)
            if unit == "percent":
                out.append((m.group(0), ("pct", float(base)), "pct", None))
            else:
                mult = MULT[unit] * (MULT[m2] if m2 else 1)
                out.append((m.group(0), ("num", round(base * mult, 3)), "number", next_unit(text, m.end())))
    for m in DIGIT_RE.finditer(text):
        base = float(m.group("n").replace(",", ""))
        rest = text[m.end():]
        um = UNIT_ATTACHED_RE.match(rest) or UNIT_SPACED_RE.match(rest)
        unit = um.group("u").lower() if um else None
        shown = (m.group(0) + (um.group(0) if um else "")).strip()
        end = m.end() + (len(um.group(0)) if um else 0)
        if unit in ("%", "percent", "per cent"):
            out.append((shown, ("pct", base), "pct", None))
        elif unit:
            mult = {"thousand": 1e3, "k": 1e3, "million": 1e6, "m": 1e6, "billion": 1e9, "bn": 1e9, "trillion": 1e12}[unit]
            out.append((shown, ("num", round(base * mult, 3)), "number", next_unit(text, end)))
        elif base >= 10:
            is_year = base == int(base) and 1000 <= base <= 2100
            out.append((shown, ("num", round(base, 3)), "year" if is_year else "number",
                        None if is_year else next_unit(text, end)))
    return out


def read_texts(persona_dir, subdirs):
    chunks = []
    for sub in subdirs:
        d = persona_dir / sub
        paths = [d] if d.is_file() else sorted(d.rglob("*")) if d.is_dir() else []
        for p in paths:
            if p.is_file() and p.suffix.lower() in TEXT_SUFFIXES and not p.name.startswith("_gaps"):
                chunks.append(p.read_text(encoding="utf-8", errors="replace"))
    return "\n".join(chunks)


def build_corpus(persona_dir):
    research = read_texts(persona_dir, ["persona.md", "research"])
    sources = read_texts(persona_dir, ["transcripts", "inbox"])
    def unit_map(text):
        units = {}
        for _, k, _, u in figures(text):
            units.setdefault(k, set()).add(u)
        return units

    return {
        "research_units": unit_map(research),
        "source_units": unit_map(sources),
        "norm": cq.norm(research + "\n" + sources),
        "raw_lower": (research + "\n" + sources).lower(),
    }


def trigram_set(norm_text):
    return cq.trigrams(norm_text.split())


def quote_status(quote, corpus, tri):
    worst = "OK"
    for frag in cq.ELLIPSIS_RE.split(quote):
        words = cq.norm(frag).split()
        if len(words) < 3:
            continue
        if " ".join(words) in corpus["norm"]:
            continue
        q_tri = cq.trigrams(words)
        overlap = len(q_tri & tri) / len(q_tri) if q_tri else 0.0
        status = "NEAR" if overlap >= NEAR else "NOT_FOUND"
        if status == "NOT_FOUND" or worst == "OK":
            worst = status
        if worst == "NOT_FOUND":
            break
    return worst


def candidate_names(text, skip_words):
    names = []
    for sent in re.split(r"(?<=[.!?])\s+|\n+", text):
        toks = sent.split()
        phrase = []
        for tok in toks[1:] + [""]:
            clean = tok.strip(".,;:!?()\"'\u201c\u201d\u2019*_")
            if re.fullmatch(r"[A-Z][A-Za-z\u2019'-]{2,}", clean) and clean.lower() not in skip_words:
                phrase.append(clean)
            else:
                if phrase:
                    names.append(" ".join(phrase))
                phrase = []
    return list(dict.fromkeys(names))


def _match(key, unit, units_by_key):
    seen = units_by_key.get(key)
    if not seen:
        return None
    return "exact" if (unit is None or None in seen or unit in seen) else "mismatch"


def quote_kind(text, start, quote):
    """'claim' (check it), 'question' (rhetorical, not checked) or 'other-voice' (not checked)."""
    before = text[max(0, start - 80):start]
    if SELF_ATTRIB_RE.search(before):
        return "claim"
    if OTHER_VOICE_RE.search(before):
        return "other-voice"
    if quote.rstrip(" .*_").endswith("?"):
        return "question"
    return "claim"


def check_answer(text, corpus, tri, skip_words, question=""):
    res = {"figures": [], "quotes": [], "names": [], "quotes_skipped": 0}
    asked = {k for _, k, _, _ in figures(question)}  # figures the user themselves gave are not the coach's claims
    grouped = {}  # one entry per figure as written; "fifty or sixty million" holds two values
    for shown, key, kind, unit in figures(text):
        grouped.setdefault((shown, kind), []).append((key, unit))
    rank = {"research": 0, "transcripts-only": 1, "context-mismatch": 2, "none": 3}
    for (shown, kind), pairs in grouped.items():
        if all(k in asked for k, _ in pairs):
            continue
        wheres = []
        for key, unit in pairs:
            r, s = _match(key, unit, corpus["research_units"]), _match(key, unit, corpus["source_units"])
            wheres.append("research" if r == "exact" else "transcripts-only" if s == "exact"
                          else "context-mismatch" if "mismatch" in (r, s) else "none")
        res["figures"].append({"text": shown, "kind": kind, "where": max(wheres, key=rank.get)})
    qn = cq.norm(question)
    for m in QUOTE_RE.finditer(text):
        q = m.group("q")
        if len(q.split()) < 5 or (qn and cq.norm(q) in qn):
            continue
        if quote_kind(text, m.start(), q) != "claim":
            res["quotes_skipped"] += 1
            continue
        res["quotes"].append({"text": q if len(q) < 110 else q[:107] + "...", "status": quote_status(q, corpus, tri)})
    for name in candidate_names(text, skip_words):
        parts = [p.lower() for p in name.split()]
        raw = corpus["raw_lower"]
        # a word counts as present if it is, or shares a 5-letter stem with, a word in the sources
        # (so "Europeans" is found when the sources say "Europe")
        if name.lower() in raw or all(p in raw or (len(p) >= 7 and p[:5] in raw) for p in parts):
            continue
        res["names"].append(name)
    return res


def summarize(results):
    s = {"answers": len(results), "with_ungrounded": 0, "figures_checked": 0, "figures_ungrounded": 0,
         "figures_transcripts_only": 0, "figures_context_mismatch": 0, "quotes_checked": 0, "quotes_ungrounded": 0, "quotes_skipped": 0, "names_unsourced": 0}
    for r in results.values():
        bad = False
        for f in r["figures"]:
            s["figures_checked"] += 1
            if f["where"] == "none":
                s["figures_ungrounded"] += 1
                bad = True
            elif f["where"] == "transcripts-only":
                s["figures_transcripts_only"] += 1
            elif f["where"] == "context-mismatch":
                s["figures_context_mismatch"] += 1
        for q in r["quotes"]:
            s["quotes_checked"] += 1
            if q["status"] == "NOT_FOUND":
                s["quotes_ungrounded"] += 1
                bad = True
        s["names_unsourced"] += len(r["names"])
        s["quotes_skipped"] += r.get("quotes_skipped", 0)
        s["with_ungrounded"] += bad
    return s


def render(results, summary):
    lines = []
    for aid, r in results.items():
        bad_f = [f for f in r["figures"] if f["where"] != "research"]
        bad_q = [q for q in r["quotes"] if q["status"] != "OK"]
        if not (bad_f or bad_q or r["names"]):
            continue
        lines.append(f"\n[{aid}]")
        for f in bad_f:
            tag = {"none": "NOT IN ANY SOURCE",
                   "transcripts-only": "in a transcript only, never mined into research/ (unmined gap)",
                   "context-mismatch": "the value is in the sources, but with a different unit or meaning (check it)"}[f["where"]]
            lines.append(f"  figure  {f['text']}  -> {tag}")
        for q in bad_q:
            lines.append(f"  quote   \"{q['text']}\"  -> {'NOT IN ANY SOURCE' if q['status'] == 'NOT_FOUND' else 'near match only'}")
        if r["names"]:
            lines.append(f"  names   {', '.join(r['names'][:8])}  (low confidence: check by eye)")
    head = (f"Grounding check: {summary['answers']} answer(s). "
            f"{summary['figures_ungrounded']} of {summary['figures_checked']} figures and "
            f"{summary['quotes_ungrounded']} of {summary['quotes_checked']} quotes appear in no source; "
            f"{summary['figures_transcripts_only']} figure(s) exist only in transcripts, not in research/ (unmined); "
            f"{summary['figures_context_mismatch']} figure(s) match a source value but with a different unit; "
            f"{summary['quotes_skipped']} quoted question(s) or other people's words not checked; "
            f"{summary['names_unsourced']} name(s) to eyeball.")
    return head + ("\n" + "\n".join(lines) if lines else "\nNothing to flag.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("persona_dir")
    ap.add_argument("--answers")
    ap.add_argument("--text")
    ap.add_argument("--file")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-write", action="store_true")
    ap.add_argument("--fail-on-ungrounded", action="store_true")
    args = ap.parse_args()
    persona_dir = Path(args.persona_dir).expanduser()
    if not persona_dir.is_dir() or sum(bool(x) for x in (args.answers, args.text, args.file)) != 1:
        print("ERROR: give a persona dir and exactly one of --answers, --text, --file", file=sys.stderr)
        return 2

    questions = {}
    if args.answers:
        try:
            answers = json.loads(Path(args.answers).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"ERROR: cannot read {args.answers}: {exc}", file=sys.stderr)
            return 2
        qpath = persona_dir / "evals" / "questions.json"
        if qpath.is_file():
            try:
                questions = {i["id"]: i.get("question", "") for i in json.loads(qpath.read_text(encoding="utf-8")).get("items", [])}
            except (OSError, json.JSONDecodeError, KeyError):
                questions = {}
    elif args.text:
        answers = {"text": args.text}
    else:
        answers = {Path(args.file).name: Path(args.file).read_text(encoding="utf-8", errors="replace")}

    corpus = build_corpus(persona_dir)
    tri = trigram_set(corpus["norm"])
    skip = {w.lower() for w in re.findall(r"[A-Za-z]{3,}", persona_dir.name)}
    results = {aid: check_answer(txt, corpus, tri, skip, questions.get(aid, "")) for aid, txt in answers.items()}
    summary = summarize(results)

    if args.answers and not args.no_write:
        out = persona_dir / "evals" / "grounding.json"
        out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps({"summary": summary, "answers": results}, indent=2), encoding="utf-8")
    if args.json:
        print(json.dumps({"summary": summary, "answers": results}, indent=2))
    else:
        print(render(results, summary))
    return 1 if args.fail_on_ungrounded and (summary["figures_ungrounded"] or summary["quotes_ungrounded"]) else 0


if __name__ == "__main__":
    sys.exit(main())
