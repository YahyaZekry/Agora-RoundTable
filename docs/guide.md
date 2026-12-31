# Guide

The details behind the [README](../README.md).

## Gap detection

After a debate, each coach is asked one more question: **where were you making it up?**

A coach that just spent four rounds defending a position knows where it was reaching — it
felt the weak spot. You cannot find that by auditing the files, because an audit only
checks what is written against its sources. It cannot check for things nobody has asked
about yet.

Gaps are written to `research/_gaps.md`. **`/coach-update` closes all of them**, and it
never deletes or rebuilds anything. It works through them cheapest first:

1. **Already in `transcripts/`.** The material is on your disk, it just never made it
   into `research/`. Pulled across immediately, costs nothing, never goes to the web.
2. **Only you can get it.** A specific book or paywalled piece. You put it in `inbox/`,
   and this is where it gets read.
3. **Never researched.** Needs a web search, so it asks you first, then researches only
   those topics and appends the results.

Run it even when your inbox is empty. It will still do step 1.

Run `/coach-gaps <name>` any time to ask a coach where it is thin. No debate needed.

## Working with your own files

Every coach has a folder. Two parts of it are yours to use.

### `inbox/` is where you put things in

Drop anything in there: notes, a dossier, a PDF, a saved article. Then run:

```
/coach-update joe abercrombie
```

It reads what you dropped, pulls the real content out, and writes it into the coach's
`research/` files. From then on the coach uses it when answering you.

Nothing happens automatically. Files sit in `inbox/` until you run `/coach-update`. That
is on purpose, so a big PDF is not reprocessed every time you start a session.

### `research/` is what the coach actually knows

One file per topic the person teaches, with no cap on how many. Joe Abercrombie has seven, including:

```
research/process-and-drafting.md
research/editing-pacing-and-revision.md
research/grey-characters.md
```

When you ask a question, the coach reads the files that match your topic before answering
(up to three). A broad question ("how do I grow my business?") starts from
`research/_system-map.md`, which shows how the person's frameworks connect, then follows its
pointers. That is why answers can go deeper than the short persona summary. Before each answer the coach runs
`scripts/route_question.py`, which says which files to read (system map first for broad questions)
and reports when nothing matches, so it can't skip the research. It matches your question against the
index, against the passages inside each file, and against the everyday `keywords:` each file lists, so a
question about feeling unhappy after reaching your goals finds a happiness passage even when no index line says so. It also adds the top file's first `read_with`
partner, so material split across two closely linked files is read together. Replies can be long, but are formatted
for reading: short paragraphs, framework names in bold, and the closing question in its own paragraph.

Each file follows `skills/coach/references/research-template.md`: frontmatter saying which
questions it answers and what to read with it, then Frameworks, Decision Rules (how the
person actually decides), Stories & Numbers, and Criticism & Limits. Verbatim quotes carry a
`[src: transcripts/file.md]` tag, and two scripts check the folder:

```bash
python3 scripts/check_quotes.py  ~/.agora/personas/<slug>      # every tagged quote must be in its source
python3 scripts/validate_research.py ~/.agora/personas/<slug>  # structure, links, index, system map
```

`/coach-health <name>` (or `python3 scripts/coach_health.py <dir>`) gives a 0-100 score per topic
with no AI in the loop: quotes verified, structure, figures grounded, whether the index routes to
the right file, and sourced Decision Rules, plus how much of his transcripts and most-repeated
terms the research covers. Coaches read the result and say "I haven't gone deep on this" for
thin topics instead of bluffing.

`/coach-eval <name>` has two kinds of question. *Copy* questions are situations the person
really answered (does the coach know his material?). *New-situation* questions are ones he never
addressed, graded on his documented Decision Rules (can the coach reason like him?). Held-out,
open-book and new-situation scores are reported separately. The eval runs the router for every question and
hands each coach the files it lists, so it tests the same path a live chat uses.

`scripts/check_grounding.py` (run by the eval, or on any pasted reply with `--text`) flags numbers, quotes and
names in an answer that appear in none of the person's sources, so an invented statistic doesn't pass
unnoticed. It also says which figures exist only in transcripts and were never mined into `research/` (coaches
don't read transcripts, so that is an unmined gap for `/coach-update`). A figure is matched together with its unit, so "300 miles" is not cleared by an unrelated
"300 years", and figures the user gave in the question are not counted as the coach's claims. A quoted
rhetorical question ("ask yourself not "what else do I need to know?"") or words put in someone else's mouth
("people say "it's only for a few years"") is not checked, unless the coach presents it as his own words
("as I wrote, ...").

These are plain markdown. Open and edit them yourself if something is wrong or missing.

### About PDFs

**Only the first 1 to 3 pages of a PDF are read by default.** PDFs are expensive in
tokens, and a 200-page book would cost an enormous amount for one coach.

Where those pages go: into the matching `research/<topic>.md` file, same as any other
source. A note is added saying which pages were read and how many are left, and
`inbox/_sync-status.md` marks the file **partial** instead of done, so a later pass knows
to continue.

**To read the whole PDF**, edit `skills/coach-update/SKILL.md`, line 69:

```
- **PDFs:** read only the first 1-3 pages (a `pages` range — never the whole file).
```

Change the range to what you want, or remove the limit. This is a real cost: a long book
read in full is a lot of tokens.

A cheaper option: split the PDF yourself, drop in only the chapters you care about, and
let it read those as separate files.

## Building a persona

### The six-step pipeline

1. **Identify.** Web-searches the name (handles misspellings, e.g. "alex formosi" to Alex
   Hormozi) and maps their public domains of authority.
2. **Pull spoken content.** Their own channel, or long-form interviews of them on any
   channel. `scripts/fetch_youtube.py` cleans captions into Markdown transcripts.
3. **Deep web research.** Per domain: books, named frameworks, print interviews,
   verified quotes, bio, criticism. For historical figures the corpus is their own
   writings. Findings are **persisted to disk**, not distilled and discarded.
4. **Verify.** Mandatory every build. Catches frameworks dropped entirely, origin
   stories flattened to paraphrase, quotes that don't appear verbatim where credited,
   and claims with no source in the folder at all.
5. **Distill** into a structured persona file with a Deep-Dive Sources index.
6. **Embody.** For anything deeper than the summary it reads the matching
   `research/<topic>.md` files live (and `_system-map.md` for broad questions). A lookup,
   not a guess.

**Your own material:** drop notes, a dossier, or a PDF into `DATA_DIR/<slug>/inbox/` and
run `/coach-update <name>`.

Personas live in an agent-neutral `~/.agora/personas/<slug>/` (override with
`$AGORA_DATA_DIR`), shared by opencode, Claude, codex, and any other agent.

**Examples built by this exact pipeline:**

| Persona | Path exercised | Sources |
| --- | --- | --- |
| [Alex Hormozi](../examples/alex-hormozi/persona.md) | Own YouTube channel | 12 videos, ~59k words |
| [Warren Buffett](../examples/warren-buffett/persona.md) | **No channel of his own** | 6 interviews elsewhere + shareholder letters |
| [Marcus Aurelius](../examples/marcus-aurelius/persona.md) | **No video ever existed** | Meditations, every quote cited by book.section |


## Architecture

Two flow diagrams: how a coach gets built, and how a table debates.

<img src="../assets/diagrams/coach-build.svg" alt="Flowchart. /coach checks for a cached persona, then either loads it straight away or runs the build pipeline: identify the person, fetch transcripts, deep web research, verify sources, distill persona.md, then embody. A separate /coach-update path folds files from inbox/ into research/." width="100%">

*Building a coach: the cache check, the build pipeline, and the `/coach-update` path.*

<img src="../assets/diagrams/debate-loop.svg" alt="Flowchart. /roundtable checks that every coach is built, then enters facilitation mode. Round 1 spawns all coaches in parallel; later rounds resume the same warm agents until nothing moves. Then a gap check writes research/_gaps.md, which /coach-recreate reads to target the gaps." width="100%">

*The debate loop: round 1 spawns every coach in parallel, later rounds resume the same warm agents, and a gap check feeds `/coach-recreate`.*

### Repo layout

```
.claude-plugin/     plugin.json + marketplace.json (repo is its own marketplace)
.codex-plugin/      native Codex plugin manifest
.agents/plugins/    Codex marketplace entry (repo is its own marketplace)
skills/             shared skill definitions — one folder per command
  coach/            main skill + persona template
  coach-switch/  coach-end/  coach-list/  coach-recreate/
  coach-update/  coach-update-all/
  coach-gaps/       audit a coach's own sourcing            (v2.5.0)
  coach-eval/       fidelity score vs the real person       (v2.6.0)
  coach-health/     deterministic grounding score, no AI    (v2.6.0)
  roundtable/       presets v2.1.0, warm-agent debate       (v2.5.0)
  roundtable-save/  roundtable-add/  roundtable-remove/  roundtable-end/
opencode-plugin/    OpenCode port — same commands under /agora*
  install.sh        symlinks into ~/.config/opencode; creates the agent-neutral ~/.agora data dir
  commands/         one file per /agora command
  agents/           facilitator + hidden per-coach subagent
  lib/data-dir.js   where personas live — the one source of truth for both runtimes
scripts/
  fetch_youtube.py  channel/search/URLs → clean transcripts
examples/           real personas built by this pipeline
docs/debates/       full debates, unedited
tools/readme/       source of the README animations (render.mjs)
```

All three runtimes read and write the same persona folders, so a coach built in one is
immediately usable in the others.

