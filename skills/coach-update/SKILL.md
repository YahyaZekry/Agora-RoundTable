---
name: coach-update
description: Process any new files dropped into a coach's inbox/ folder and merge them into their research files. Does not rebuild the persona — use /coach-recreate for that.
argument-hint: [person's name]
disable-model-invocation: false
---

# /coach-update — sync inbox into research

The user wants to process new material in a coach's `inbox/` folder.

## Step 0 — Resolve DATA_DIR

Same as /coach Step 0:
1. `$AGORA_DATA_DIR/personas` if set (explicit override)
2. Otherwise `$HOME/.agora/personas` — the neutral default

## Step 1 — Identify the coach

If `$ARGUMENTS` is provided, slugify it (same rule as /coach Step 1) and use that slug.
If `$ARGUMENTS` is empty, check `DATA_DIR/roundtable-session.json` for an active
roundtable, or a single-coach active session — if one is found, ask whether they mean
the current coach(es) or a different one. If nothing is active and no argument was
given, ask who to update.

Confirm `DATA_DIR/<slug>/persona.md` exists. If it doesn't, tell the user the coach
hasn't been built yet and to run `/coach <name>` first.

**Never read `DATA_DIR/<slug>/holdout/`.** It holds the interview(s) `/coach-eval` uses as an
exam: the coach is tested on material it has never seen. Mining it would make the eval score
meaningless. This applies to every step below, including a gap that names a holdout file as
its source.

## Step 2 — Process inbox/

`DATA_DIR/<slug>/inbox/` is where the user drops their own files (notes, a dossier,
a PDF) to fold into this persona's research. Ensure the folder exists (create it,
empty, if missing).

**This folder is the user's. Read from it, never write into it** — the sole exception is
`_sync-status.md`, the manifest. Do not create notes there, do not delete a file after
extracting it, do not tidy it. Extraction is a read.

**Some files there are questions, not sources.** A file asking the user to decide
something (which translation to use, whether to trust a disputed document) has no content
to mine. Do not extract it and do not invent an answer. Log it in the manifest as a
pending decision, surface the question in your report, and move on. Once the user answers,
record the answer — usually as an embodiment rule in `persona.md` — and only then log it
complete.

Read `inbox/_sync-status.md` if it exists — a manifest table: file, last-synced date,
**coverage**, which `research/<domain-slug>.md` it was extracted into (PDFs can't hold
YAML frontmatter, so this manifest is the tracking mechanism). Treat any file with no
entry, modified after its logged date, **or logged as partial**, as needing extraction.
If `inbox/` is empty, say so in one line but **do not stop** — skip to Step 2.5, which
can still close `unmined` gaps from `transcripts/` without needing anything new.

For each file needing extraction:
- Check `persona.md`'s Deep-Dive Sources and `research/_system-map.md` for which topics
  already exist. Merge by topic, not by source, and tag every verbatim quote you add with
  `[src: inbox/<file>]` so `scripts/check_quotes.py` can verify it.
- **Text files:** read in full — don't delegate to a subagent and merge in its report;
  that's summary-of-a-summary loss. Extract real content — mechanisms, named
  frameworks, verbatim quotes, stories — and merge into the matching
  `research/<domain>.md`, genuinely integrated into its existing structure, not pasted
  as a raw dump. If nothing existing fits, create `research/<new-topic-slug>.md` from
  `skills/coach/references/research-template.md` and add it to `persona.md`'s Deep-Dive
  Sources and to `_system-map.md`.
- **PDFs:** read only the first 1-3 pages (a `pages` range — never the whole file).
  Extract what those pages show into the matching `research/<domain>.md`, labeled with
  the source and how many pages remain unread, so a later pass can continue with a
  `pages` range if needed.
- **Light touch only on `persona.md` itself:** pull at most a couple of the most
  distinctive new elements (a quote, a genuinely new framework name) into its
  compressed sections. The real depth belongs in `research/`, not duplicated into
  the summary.
- Update `inbox/_sync-status.md`: filename, today's date, coverage, which `research/`
  file(s) it went into. Create the manifest if this is its first entry.
- After merging, run `scripts/check_quotes.py` and `scripts/validate_research.py` on the
  persona folder (`--legacy` for research written before the template) and fix any
  `NOT_FOUND` quote or broken link before reporting.

**Coverage is a claim you have to be able to defend.** Before logging a file as
complete, walk its actual structure — headings, sections, chapters — and confirm each
one has a counterpart in `research/`. Anything you skipped, sampled, or read only part
of (every PDF, by definition) is logged as **partial**, naming what's left: "pages 1-3
of ~10 read," "concepts I, III-VI extracted; II and VII-XIII not yet." A partial
extraction logged as complete is worse than no entry at all.

## Step 2.5 — Close the gaps

Start from the score, not from guesses: run `scripts/coach_health.py` on the persona folder
and work its "Fix next" list from the lowest-scoring topic up. Run it again at the end and
report the before and after scores.

**Read `DATA_DIR/<slug>/research/_gaps.md` before doing anything else in this step.** If
the file does not exist, there are no known gaps — skip to Step 2.6.

**The file may be in either of two shapes. Handle both.**

- **Structured:** `## Gap: <label>` blocks each carrying `- **Class:**` and
  `- **Status:**`. Collect the ones that are not `closed`.
- **Sectioned:** free-form prose under `### Unmined` / `### Unresearched` / `### User-only`
  headings, with gaps as bullets and no Status markers at all. This is what `/coach-gaps`
  and post-debate audits actually produce today. Treat **every bullet as open** unless it
  is explicitly marked done.

Do not report "all gaps filled" just because no `Status:` marker was found. An audit
written as prose is still a list of real gaps. If you cannot tell which shape you are
looking at, read the whole file and work from what it plainly says.

These are thin spots found during actual use, by `/discuss` or `/coach-gaps`. **This
command closes all three kinds**, and never rebuilds anything to do it. Work through them
cheapest first.

**a) `unmined` gaps — the material is already on disk somewhere.**

This is the free fix and it is the reason this step exists. Nothing is fetched, nothing is
searched, nothing is asked of the user. **Unmined covers two cases, and historical figures
only ever have the second:**

1. **Content in `transcripts/` that never reached `research/`.** Read the relevant parts
   of the transcript and write them into the matching `research/<domain>.md`.
2. **Content in `research/` that never reached `persona.md`.** A figure with no video has
   no transcripts at all, so for them every unmined gap is this kind — a framework or
   passage sitting in a research file that the persona never surfaces. Pull it up into
   `persona.md`, keeping that file's compressed style: a rule, a named framework, a short
   quote. Do not paste a research section into it wholesale.

Check which case applies before deciding a gap cannot be closed. A coach with an empty
`transcripts/` folder is not a coach with no unmined gaps.

**A gap whose only source is in `holdout/` is not unmined.** Treat it as `unresearched` and
close it under (c): find the same idea in his *other* interviews, talks or books (he likely
said it more than once), fetch those, and mine them. Never open the holdout file to do it.

Same rule as Step 2 either way — whoever reads the source writes the destination file; do
not summarize a summary.

Do this even when `inbox/` is empty. An empty inbox is not a reason to skip the step,
and if you stop early here the user has no command that closes these at all short of a
full `/coach-recreate`, which is far more expensive and rebuilds things that were fine.

**b) `user-only` gaps — the user just supplied the missing source.**

These are closed precisely by a file landing in `inbox/`, which is what Step 2 just
processed. For each open entry, check whether the extracted material actually fills it.

**c) `unresearched` gaps — offer to research them, additively.**

These need a web search. Do not send the user to `/coach-recreate` for them: that command
rebuilds the whole cache to fix what is often one missing topic, and it throws away
transcripts and research that were perfectly good.

Instead, after (a) and (b), re-read `_gaps.md` and collect every entry still `open` (an
entry with no Status marker counts as open).

- **If none remain**, report "all gaps filled" and continue to Step 2.6.
- **If any remain**, stop and ask the user: *"N gaps are still open after the sync.
  Research them now?"* — and list them.
  - **If yes**, run the same research the original build used (`/coach` Steps 3, 4 and 4.5:
    fetch more of his interviews where he has video, then web research per gap, verified
    against sources), scoped to those gaps only. Skip any video already in `holdout/`
    (match its id in the file name) so the exam stays unseen. Write
    results into the matching `research/<domain>.md`, creating a new domain file if
    genuinely needed. Then mark what you filled.
  - **If no**, leave them open and name them in the report.

**This research pass is strictly additive.** Never delete or rebuild anything —
`persona.md`, `videos.json`, `transcripts/` and existing `research/` content are all
untouched. You are appending, not recreating.

**Marking:** set `Status: closed` with today's date only after confirming the content is
now present in `research/`. Never close a gap on the assumption that a file *probably*
covered it.

**d) Tidy the file when you are done.**

Recount the entries after all the marking is finished.

- **If nothing is open any more**, delete `research/_gaps.md` entirely. An empty gaps
  file is clutter, and a coach with no known gaps should not carry a file implying it
  has some. Say one line: *"All gaps closed — removed `_gaps.md`."*
- **If some are still open**, keep the file and put a status line at the very top so the
  state is readable at a glance without scrolling:

  ```markdown
  <!-- N open, M closed — last checked YYYY-MM-DD -->
  ```

  One line, at the very top, starting with the counts. Update it in place; never add a
  second one. Anything more than the counts and the date belongs in the entries.

Mention every closed gap in the Step 3 report.

## Step 2.6 — Backfill routing keywords

`scripts/route_question.py` matches the user's words against each research file's
`keywords:` frontmatter. Coaches built before v2.7 have none, so a question in everyday words
("I hit my goals and feel empty") can miss the file that answers it. For every
`research/<topic>.md` (not `_`-prefixed files) whose frontmatter has no `keywords:` line, read
the file and add one: 8-15 everyday words and phrases a user would type about this topic (buy,
lonely, my boss, stuck), including words the person never used. Put it after `answers:`, as in
`skills/coach/references/research-template.md`. Change nothing else in the file. A file with
no frontmatter at all is reported by `validate_research.py`; leave it for `/coach-recreate`
rather than writing frontmatter by guesswork. Report how many files got keywords.

## Step 3 — Report and resume

When done, report what was synced: how many files, which `research/` files were
updated, any new domains created, and any `_gaps.md` entries this closed. If nothing
needed extraction, say so plainly ("inbox is clean — nothing new to sync").

If the updated coach is currently active in a session (check `roundtable-session.json`
or the coach context), tell the user the research files are updated and their next
question will draw on the new material automatically.
