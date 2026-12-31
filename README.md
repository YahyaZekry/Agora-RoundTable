<div align="center">

<img src="assets/readme/hero.svg" alt="Agora RoundTable. Ask one great mind, or seat four and let them argue it out." width="100%">

<br>

**Got a hard question? Put it to people who disagree.**

Agora turns public figures into AI coaches, built from what they really wrote and said.<br>
Talk to one, or seat a few at a table and watch them change each other's minds.

[![License: MIT](https://img.shields.io/badge/license-MIT-e8823c?style=flat-square)](LICENSE)
![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-141d31?style=flat-square)
![OpenCode](https://img.shields.io/badge/OpenCode-plugin-141d31?style=flat-square)
![Codex](https://img.shields.io/badge/Codex-plugin-141d31?style=flat-square)

[Watch a debate](#watch-a-debate) · [Install](#install) · [What you can do](#what-you-can-do) · [How it works](#how-it-works) · [Guide](docs/guide.md)

</div>

## Watch a debate

*"Should I show people my work early, while it is still bad, or wait until it is good?"*

<a href="assets/readme/debate.mp4"><img src="assets/readme/debate.gif" alt="Animated replay of the debate. Hormozi, Sanderson, Abercrombie and Rothfuss give opening answers, challenge each other by name, and two of them change their minds." width="100%"></a>

<div align="center"><sub>Every quote is word for word from a real run. Click it for the full-size video, or <a href="docs/debates/show-your-work-early.md">read the whole debate</a>.</sub></div>

<br>

All four said "show it early". Then they started on each other:

> **Joe Abercrombie:** Pat, thirty or forty people? I'd need a lie down. Past a handful, you're running an election.
>
> **Patrick Rothfuss:** Joe, three people is too few, and they're your family.
>
> **Brandon Sanderson:** Yeah, Joe, you've moved me. I said finish before you show anyone, and that's too strict.

**Where they landed:** show it early, in parts. Keep going, and don't rewrite the opening until you have the ending. They never agreed on how many people should read it, and Agora tells you that too.

## Install

**Claude Code**

```
/plugin marketplace add YahyaZekry/Agora-RoundTable
/plugin install agora@agora-roundtable
```

<details>
<summary><b>OpenCode</b></summary>

```bash
git clone https://github.com/YahyaZekry/Agora-RoundTable
bash Agora-RoundTable/opencode-plugin/install.sh
```

Commands start with `/agora` here, for example `/agora coach`.

</details>

<details>
<summary><b>Codex</b></summary>

```bash
codex plugin marketplace add YahyaZekry/Agora-RoundTable
codex plugin add agora-roundtable@agora-roundtable
```

Call the skills by name, or just describe what you want.

</details>

Then build your first coach:

```
/coach brandon sanderson
```

The first build does the research, so it takes a few minutes. After that the coach loads from disk. All three tools share one folder, `~/.agora`, so a coach you build in one works in the others.

**Optional:** install [yt-dlp](https://github.com/yt-dlp/yt-dlp) and Agora can also learn from their videos and interviews.

## What you can do

| You want to | Type |
| --- | --- |
| Talk to one person | `/coach alex hormozi` |
| Seat a few people you've built | `/roundtable alex hormozi, brandon sanderson` |
| Make them debate | `/discuss should I quit my job?` |
| Ask just one of them | `@sanderson what would you do?` |
| Give a coach your own notes or PDFs | drop them in its `inbox/`, then `/coach-update <name>` |
| Check how well sourced a coach is | `/coach-health <name>` |

<details>
<summary><b>All the commands</b></summary>

| Command | What it does |
| --- | --- |
| `/coach <name>` | Build or load a persona, talk one-on-one |
| `/coach-switch <name>` · `/coach-end` · `/coach-list` | Swap · exit · list personas and presets |
| `/coach-recreate <name>` | Delete and rebuild from scratch (old build kept aside until the new one succeeds; renamed from `/coach-refresh`) |
| `/coach-update <name>` | Sync new files from their `inbox/` into research |
| `/coach-gaps [name]` | Audit where a coach's sourcing is thin |
| `/coach-health [name]` | Deterministic 0-100 grounding score per topic (no AI judges it) and what to fix next |
| `/coach-eval [name]` | Score how close a coach's answers are to what the real person said, and flag invented figures or quotes |
| `/roundtable <names or preset>` | Open a multi-coach session |
| `/discuss <topic>` | Run a real multi-round debate |
| `/roundtable-save <preset>` | Save the active roster as a named preset |
| `/roundtable-add` · `/roundtable-remove` · `/roundtable-end` | Manage the table |
| `/coach-update-all` | Sync the inbox of every coach, or of a preset |

Namespaced form if names collide on Claude Code: `/agora:coach <name>`. On OpenCode every
command is `/agora <command>` already. In Codex, invoke the matching skill by name or describe
the coach/roundtable task naturally.

</details>

## How it works

**They don't share a brain.** Each coach is its own agent, reading only its own files. In round one, nobody knows what the others will say.

**They remember what they said.** The same agents stay alive for the whole debate, so a coach can defend its first answer or take it back.

**The debate ends when it's done.** It keeps going while someone is still changing their mind or adding something new, up to five rounds. If they still disagree at the end, you get the disagreement, clearly laid out.

**They own up to gaps.** After a debate, each coach is asked where it was guessing. Those gaps go on a list, and `/coach-update` works through it.

**You can check them.** `/coach-health` scores every coach from 0 to 100 on how well its material is sourced. A script does the scoring, with no AI involved. The four in the debate above scored 81 to 95.

Want the diagrams, the scoring and the build steps? They're in the [guide](docs/guide.md).

## Good to know

These are imitations built from public material. They are not the real people, and nobody featured here has endorsed this project. A coach will tell you so if you ask, and it isn't a replacement for a doctor, lawyer or financial adviser.

People with lots of talks and interviews online sound the most like themselves.

<details>
<summary><b>Something not working?</b></summary>

| Problem | Fix |
| --- | --- |
| `yt-dlp is not installed` | `brew install yt-dlp`, then `/coach-recreate <name>` |
| Zero transcripts fetched | Captions disabled or region-blocked; persona builds from web research instead |
| Wrong person picked | `/coach-recreate` with a more specific name ("the founder of X") |
| Commands not showing (Claude Code) | `/plugin` → verify it's installed + enabled, then restart |
| Commands not showing (OpenCode) | re-run `opencode-plugin/install.sh`, then restart OpenCode |
| Skills not appearing (Codex) | Start a new task after installing or updating the plugin |

</details>

## Keep me awake

Agora is free. If it helped you think something through, pick my next drink:

<div align="center">

<a href="https://buymeacoffee.com/YahyaZekry"><img src="assets/readme/coffee.svg" alt="Buy me a coffee" width="250"></a>
<a href="https://buymeacoffee.com/YahyaZekry"><img src="assets/readme/monster.svg" alt="Buy me a Monster" width="250"></a>
<a href="https://buymeacoffee.com/YahyaZekry"><img src="assets/readme/mate.svg" alt="Buy me a yerba mate" width="250"></a>

<br>

A star helps too.

<sub>Built by <a href="https://github.com/YahyaZekry">Yahya Zekry</a> · <a href="LICENSE">MIT</a></sub>

</div>
