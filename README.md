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

[Watch a debate](#watch-a-debate) · [Use it for anything](#use-it-for-anything) · [Install](#install) · [What you can do](#what-you-can-do) · [How it works](#how-it-works) · [Guide](docs/guide.md)

</div>

## Watch a debate

**My brother lied to me and took my money. Now he says he is sorry. Should I forgive him or cut him out of my life?**

<a href="assets/readme/philosophy.mp4"><img src="assets/readme/philosophy.gif" alt="Animated debate. Epictetus, Plato and Marcus Aurelius say forgive him, Aristotle says not yet. Aristotle and Marcus Aurelius then argue about whether anger is ever useful, and each gives way on one point." width="100%"></a>

<div align="center"><sub>Every quote is word for word from a real run. Click for the full-size video, or <a href="docs/debates/forgive-my-brother.md">read the whole debate</a>.</sub></div>

## Use it for anything

Philosophy is only one table. Seat coaches, investors, writers or scientists, and ask them what's on your mind.

<table>
<tr>
<td width="50%" align="center"><a href="docs/debates/lift-or-run.md"><img src="assets/readme/sports.gif" alt="Animated sports debate. Dan John says lift weights, Jeff Galloway says run. They agree to start with a five-minute walk." width="100%"></a></td>
<td width="50%" align="center"><a href="docs/debates/borrow-or-wait.md"><img src="assets/readme/business.gif" alt="Animated business debate. Warren Buffett and Alex Hormozi agree not to borrow, and argue about how fast to grow." width="100%"></a></td>
</tr>
</table>

<div align="center"><sub>Click either one to read the full conversation.</sub></div>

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
/coach marcus aurelius
```

The first build does the research, so it takes a few minutes. After that the coach loads from disk. All three tools share one folder, `~/.agora`, so a coach you build in one works in the others.

**Optional:** install [yt-dlp](https://github.com/yt-dlp/yt-dlp) and Agora can also learn from their videos and interviews.

## What you can do

| You want to | Type |
| --- | --- |
| Talk to one person | `/coach marcus aurelius` |
| Seat a few people you've built | `/roundtable marcus aurelius, aristotle, plato` |
| Make them debate | `/discuss should I quit my job?` |
| Ask just one of them | `@plato what would you do?` |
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

<img src="assets/readme/pipeline.svg" alt="The pipeline in two rows. Building a coach: find, listen, read, check, write, talk. Running a debate: ask, answer alone, argue, stop, admit gaps." width="100%">

### Building a coach

You type `/coach marcus aurelius`. The first time, Agora does this:

1. **Find.** It works out who you mean, even if you misspell the name, and lists the topics they're known for.
2. **Listen.** If they have talks or interviews on YouTube, it pulls the transcripts. This step needs yt-dlp.
3. **Read.** It researches their books, letters and articles, and saves what it finds in one file per topic.
4. **Check.** It goes back to the sources to catch wrong quotes, missing ideas and claims with nothing behind them.
5. **Write.** It puts their voice, beliefs and best-known ideas into one persona file, with a map to the research.
6. **Talk.** Before each answer, the coach looks up the research that fits your question. If nothing fits, it should tell you.

It's all plain text files on your computer, in `~/.agora`. You can open them, fix them, or add your own.

### Running a debate

1. **Ask.** You seat the coaches and give them a question with `/discuss`.
2. **Answer alone.** Each coach is a separate agent that reads only its own files. Nobody hears the others yet.
3. **Argue.** Now they answer each other by name. The same agents stay in the room, so they remember what they said and can take it back.
4. **Stop.** It ends when nobody is changing their mind or adding anything new, or after five rounds. If they still disagree, you get both sides clearly.
5. **Admit gaps.** Each coach says where it was guessing. `/coach-update` works through that list later.

### Checking a coach

`/coach-health` scores a coach from 0 to 100 on how well its material is sourced. A script does the scoring, with no AI involved. Everyone in the debates above scored 70 or more.

More detail, including PDFs and your own notes, is in the [guide](docs/guide.md).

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

Agora is free. If it helped you think something through, you can buy me a Monster:

<div align="center">

<a href="https://buymeacoffee.com/YahyaZekry"><img src="assets/readme/monster.svg" alt="Buy me a Monster" width="250"></a>

<br>

A star helps too.

<sub>Built by <a href="https://github.com/YahyaZekry">Yahya Zekry</a> · <a href="LICENSE">MIT</a></sub>

</div>
