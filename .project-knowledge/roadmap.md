# Roadmap

> Part of agora-roundtable/.project-knowledge/ | Last updated: 2026-10-18

## Current Goal

The opencode port is **back on OpenCode v2** as of 2026-10-10: `plugin/plugin.js` was
ported to the v2 shape, `install.sh` now writes a loadable shim, and the three tools
(`agora_data_dir`, `agora_slugify`, `agora_session`) are verified working in a live session
(`agora-roundtable` is `active`). The port TODO below is closed. What remains is the broader
v2.5.1 validation: prove the warm-agent debate at scale (3+ coaches, the `wantsToPress` 1v1
narrowing, the 5-round cap, and gaps actually closing on a later recreate) on all three runtimes,
then rebuild the novel-coaching stubs (Harris / Navarro / Flynn / Lehane) that gate that test.

Separately, the persona data dir was moved to an agent-neutral `~/.agora` on 2026-10-10
(see the closed TODO below) — completed, not pending.

---

## Known Bugs

*(none identified)*

---

## Active TODOs

- [x] ~~**Move the persona data dir to agent-neutral `~/.agora`**~~ — **DONE 2026-10-10.**
      `lib/data-dir.js` and every `skills/*` Step 0 now resolve `$AGORA_DATA_DIR` → `~/.agora`
      (identical on Linux/macOS/Windows), so no single tool owns the data. The old locations
      (`$CLAUDE_PLUGIN_DATA`, `~/.claude/agora-roundtable`, `~/.config/opencode/agora`) are
      read-only legacy locations; `install.sh` migrates them once. Live data migrated and the
      installer re-run to verify. *(added: 2026-10-10; done: 2026-10-10)*
- [x] ~~**Port `plugin/plugin.js` to the OpenCode v2 plugin API**~~ — **DONE 2026-10-10.**
      The plugin now default-exports a raw v2 definition `{ id: "agora-roundtable", async
      setup(ctx) {...} }` and registers all three tools via
      `ctx.tool.transform(editor => editor.add({ name, description, input, execute }))`,
      with JSON-Schema inputs and `{ content }` returns. Two deviations from the plan
      originally written here, both deliberate (see history.md):
      (a) **No SDK import** — `import { Plugin } from "@opencode/plugin"` did not resolve in
      opencode's own module loader (it produced the same "missing default" error), so the
      plugin uses the loader-provided `ctx` directly with a plain object default export.
      (b) **No dependency at all** — instead of swapping to `@opencode/plugin`, the unused
      `@opencode-ai/plugin` dep was removed; `package.json` now declares no dependencies.
      Separately, `install.sh` can no longer symlink the plugin entry: opencode's loader
      fails to load a plugin whose entry point is a symlink pointing outside the config dir
      (verified by bisection — a byte-identical copy loaded, the symlink failed). It now
      writes a real one-line shim (`export { default } from "file://…"`) so the repo stays
      the single source of truth. Verified live: `agora-roundtable` active, all 3 tools
      execute, `install.sh` idempotent. *(added: 2026-10-03; done: 2026-10-10)*
- [ ] **Smoke-test the opencode port** — install + plugin load + the 3 tools are verified
      working as of 2026-10-10 (see above). Still unverified: a full end-to-end
      `/agora coach` / `/agora discuss` run through the port (the declarative command/agent/
      skill layer is unchanged, so this is a behavioural check, not a loadability one).
      *(added: 2026-08-29; updated: 2026-10-10)*
- [ ] **Smoke-test the Codex plugin** — marketplace discovery, manifest validation, and
      installation are verified; start a fresh Codex task and run a full `coach` / `roundtable`
      flow to confirm the host's skill invocation and multi-agent behavior. *(added: 2026-10-18)*
- [ ] **v2.6.0 validation: run it on a real coach.** Rebuild or migrate Alex Hormozi to the new
      research template (frontmatter, Decision Rules, `[src:]` quote tags, `_system-map.md`),
      run `check_quotes.py` + `validate_research.py` + `coach_health.py`, build a 10-20 question `/coach-eval` set
      with at least a few held-out transcripts, and record the baseline score. Target: 60%+
      held-out. *(added: 2026-10-29)*
- [ ] **v2.7.0: rerun the Bauman eval.** Baseline from the first run: copy held-out 28%, copy open-book 54%
      (19 items). Router now matches passage text and keywords, the eval passes router file lists to
      each coach and runs `check_grounding.py`. Target: 80%+ copy held-out. *(added: 2026-11-15)*
      **Rerun 2026-11-30:** overall 66%, copy held-out 31%, open-book 75%, new 85% — flat. The
      held-out misses are ideas found only in the exam interview, so the next step is
      `/coach-update zygmunt-bauman` (which now never reads `holdout/`) to fetch his other
      interviews, then rerun the eval.
- [x] ~~**End-to-end test the v2.5.1 gap flow**~~ — **DONE 2026-08-30.** Ran on Plato.
      Claude side closed 4 unmined gaps (one turned out already closed — stale entry);
      the opencode side then closed all 9 unresearched plus the blocked 518b–d item.
      Spot-verified *Republic* 518b–d against the Internet Classics Archive: all three
      phrases word-for-word. The run also correctly caught that the old Symposium wording
      was Jowett's *Introduction* rather than dialogue text, which is exactly the
      discrimination the gap existed to enforce. Purely additive, nothing clobbered.
- [x] ~~**Two Plato decisions**~~ — **DECIDED 2026-08-30.** Seventh Letter: treat as
      disputed and flag it; now Embodiment Rule 0, marking anything resting on it with ❗.
      Translation: stay with Jowett 1892, no change needed.
- [x] ~~**Phaedo-immortality gap**~~ — **CLOSED 2026-08-30.** The dialogue was cited in
      the source index but the persona had nothing from it to say. Added as a framework
      from the three verified Jowett lines only; the two still-unverified arguments were
      deliberately left out. Plato is now at zero open gaps and `_gaps.md` was deleted per
      the tidy rule.
- [ ] **Verify the recreate backup path actually restores** — force a build failure and
      confirm `.recreate-backup/` is put back and nothing is lost. The safety net is
      written but untested. *(added: 2026-08-30)*
- [ ] **Rebuild novel coaching personas with full pipeline** — Thomas Harris, Joe Navarro,
      Gillian Flynn, Dennis Lehane all only have `persona.md` stubs (no `research/`,
      most have no `transcripts/`). Run `/coach-recreate` for each. Blocks a real test of
      v2.5.0's debate and gap detection — a coach with no `research/` can only report
      "everything is thin." *(added: 2026-08-23)*
- [ ] **Validate v2.5.0 at scale** — the proof run was 2 coaches, 2 rounds. Untested:
       3+ coaches in a round, the `wantsToPress` 1v1 narrowing, hitting the 5-round cap,
       and whether `_gaps.md` entries actually get closed correctly by a later
       `/coach-recreate`. Also untested on the opencode port's `agents/agora-*` subagents.
       *(added: 2026-08-24)*
- [ ] Run the Step 4.5 pass against the Goggins persona's `inbox/` and coverage the
      same way Hormozi was checked — v1.2.3 fixed its `research/` for accuracy, but
      that was before coverage and unsourced-claim checks existed *(added: 2026-08-19)*

### Open on the Hormozi persona itself (vault-side, not the repo)

- [ ] `Your_ACQ_100MScalingRoadmap-Stage0_.pdf` — only pages 1-3 of ~10 stages read,
      now correctly logged partial *(added: 2026-08-19)*
- [ ] 5 quotes attributed to Modern Wisdom #830 and "The Game" can't be verified —
      no copy of either in the folder; marked ⚠️ until the raw sources land in `inbox/`
      *(added: 2026-08-19)*
- [ ] The dossier's Gym Launch ad story identifies the customer as "the person who
      would later become U.S. president" — reproduced faithfully but never checked
      against the original video and not independently plausible *(added: 2026-08-19)*

---

## Planned Features

*(none stated beyond what's been built — no speculative roadmap items added)*
