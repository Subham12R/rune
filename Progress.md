# Progress

## Day 1 · 11 Dec 2026

**Goal:** first model call, a provider adapter, and evals that tell me something real.

### Built

- Scaffolded the repo: Python backend in `backend/` (uv, package called `server`) and `src/tui/` kept for OpenTUI later. Deleted the leftover TypeScript folders.
- `server/providers/base.py`: `RuneReply`, `Usage` and a `Provider` protocol. This is the shape every provider has to return.
- `server/providers/ollama.py`: Ollama adapter on top of `ChatOllama`. It times each call itself, maps token usage and keeps the raw Ollama fields in `extras`. It takes `output_format` (free text, `"json"` or a schema) and `reasoning` (model default, off, on). There's also a small rich chat loop for poking at it.
- `evals/smoke.py`: three arithmetic checks that exit 1 on failure.
- `evals/structured.py`: 9 support messages turned into ticket JSON, run in 3 modes, scored strict and lenient, with priority accuracy, latency, tok/s and output tokens. Every run is saved to `evals/results/`.
- `.vscode/settings.json` pointing the editor at `backend/.venv`.

### Broke and fixed

- Circular import from running `uv run ollama.py`. My file shadowed the real `ollama` SDK. Now I always run `uv run python -m server.providers.ollama` from `backend/`.
- The editor didn't see the venv, so auto-import kept adding junk (`from backend.server ...`, `from nt import replace`, `from rich import console`). I check the imports every save now.
- A handful of my own bugs: `temperatute`, the client stored as a local instead of `self.llm`, reading `RuneReply.latency_ms` off the class, a missing comma, a duplicate table column, `border_style="amber"` (not a rich color), and a non-default argument after a default one.

### Learned

- The model runs inside the Ollama app. Python only sends HTTP and waits. LangChain added about 10 ms to a 37 s call.
- mimo-v2.6:9b does about 20 tok/s on my Mac.
- At temperature 0 a 9B model still hallucinated confidently about Genshin. "It answered" and "it's right" are different checks.
- Both 9B models wrap JSON in ````` fences when unconstrained. `format="json"` or a schema fixes that 100%.
- Constrained output fixes format, not judgement.
- ornith's one priority miss was my spec's fault. Adding a rubric fixed it.
- ornith is a thinking model. Same 136-char JSON as mimo, but 205 tokens against 121. Ollama counts thinking tokens and never shows them.
- With thinking off, ornith went from 15 s to 2.7 s and stopped using fences, but missed the borderline priority case again. Thinking was what applied the rubric.

### Numbers

| run | model | constrained strict | priority | latency | out tokens |
|---|---|---|---|---|---|
| 1 | mimo | 9/9 | 5/5 | ~6.5 s | n/a |
| 2 | ornith | 9/9 | 4/5 | ~11 s | n/a |
| 3 | mimo + rubric | 9/9 | 5/5 | ~6.0 s | ~115 |
| 3 | ornith + rubric | 9/9 | 5/5 | ~15.4 s | ~310 |
| 4 | ornith, thinking off | 9/9 | 4/5 | ~2.8 s | ~50 |

### Next

- Add a `--reasoning` flag to `evals/structured.py`. It doesn't pass `reasoning` yet.
- `reasoning_tokens` in `Usage`.
- More borderline priority cases, plus a `qwen2.5:1.5b` run to see whether the eval can tell models apart.
- Lesson 4: conversation history. `invoke()` should take a list of messages so Rune remembers earlier turns.

---

## Raw log

Terminal output from the day, in order. I've trimmed `clear` and empty prompts but left the output itself as it was. Runs 2 to 4 are rebuilt from the JSON files in `backend/evals/results/`, since I didn't paste those terminals.

### 1. Setup

Initialised the LangChain + Ollama project and the first `ChatOllama` provider.

### 2. First runs of `ollama.py`

Missing comma inside `Usage(...)`:

```
  Traceback (most recent call last):
  File "<frozen runpy>", line 194, in _run_module_as_main
  File "<frozen runpy>", line 164, in _get_module_details
  File "<frozen importlib._bootstrap_external>", line 897, in get_code
  File "<frozen importlib._bootstrap_external>", line 827, in source_to_code
  File "<frozen importlib._bootstrap>", line 491, in _call_with_frames_removed
  File "/Users/subham/Dev/Featured/rune/backend/server/providers/ollama.py", line 25
    input_tokens=usage_metadata.get('input_tokens')
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
SyntaxError: invalid syntax. Perhaps you forgot a comma?
```

First real reply. `model=` still shows the `ChatOllama` object here because I hadn't split `self.model` and `self.llm` yet. Note the 753 tokens in 36.8 s, and the hallucinations.

```
❯ uv run python -m server.providers.ollama
Ask: Tell me about genshin impact
RuneReply(text='**Genshin Impact** is a free-to-play open-world action RPG developed and published by **HoYoverse** (formerly miHoYo), released on **September 28, 2020** for iOS, Android, and later PC, PlayStation, Nintendo Switch, and macOS.\n\n## Core premise\nYou play as **Teyvat**, a fantasy world inspired by various mythologies, where you take on the role of **the Traveler** — an amnesiac sibling searching for their lost twin and a way home. The world is divided into seven nations, each with its own element, culture, and aesthetic:\n\n- **Mondstadt** (wind, inspired by medieval Europe)\n- **Liyue** (rock, inspired by Chinese culture)\n- **Inazuma** (water, inspired by Japan)\n- **Sumeru** (grass, inspired by the Middle East)\n- **Fontaine** (hydro, inspired by France)\n- **Snezhnaya** (ice, inspired by Russia)\n- **The Chasm** (a dangerous underground region)\n\n## Gameplay\n- **Real-time combat** with elemental reactions (Pyro, Hydro, Electro, Cryo, Anemo, Geo, Dendro, and later others). Combining elements triggers powerful reactions like **Vaporize**, **Melt**, **Overloaded**, **Superconduct**, **Aggravate**, and **Bloom**.\n- **Exploration** is central — climbing, swimming, paragliding, and solving environmental puzzles.\n- **Gacha system**: players pull for new characters and weapons using in-game currency (Primogems / Genesis Crystals).\n- **Story** unfolds through quests, world quests, and a main narrative delivered in chapters.\n\n## Reception\n- Genshin Impact became a massive commercial success, surpassing **100 million players** within a year of launch and selling over **60 million copies** of the PC version.\n- It won multiple Game Awards and was praised for its art direction, music, world design, and cross-platform play.\n- It sparked significant controversy over its gacha monetization, with some players and critics calling it a "whale tax."\n\n## Notable features\n- **Cross-platform play** across all supported devices.\n- **Co-op mode** for up to 4 players.\n- **Gacha mechanics** with pity systems (guaranteed rewards after a set number of pulls).\n- **Seasonal updates** with new regions, characters, and events.\n\n## Controversies\n- The gacha system has been criticized for predatory monetization, with some players and critics calling it a "whale tax."\n- The game has faced criticism for its lack of originality, with some players and critics calling it a "whale tax."\n\nGenshin Impact remains one of the most popular mobile games of all time and a major milestone for HoYoverse, which has since expanded into other titles like **Honkai: Star Rail** and **Zenless Zone Zero**.', provider='ollama', model=ChatOllama(metadata={'lc_versions': {'langchain-core': '1.9.4', 'langchain': '1.6.0', 'langchain-ollama': '1.2.0'}}, model='mimo-v2.6:9b', validate_model_on_init=True, temperature=0.0), usage=Usage(input_tokens=15, output_tokens=753), latency_ms=36803.59874997521, extras={'model': 'mimo-v2.6:9b', 'created_at': '2026-12-11T13:37:46.208243Z', 'done': True, 'done_reason': 'stop', 'total_duration': 36793508875, 'load_duration': 1139792, 'prompt_eval_count': 15, 'prompt_eval_duration': 194727333, 'eval_count': 753, 'eval_duration': 36547395750, 'logprobs': None, 'model_name': 'mimo-v2.6:9b', 'model_provider': 'ollama'})
```

Arithmetic, working:

```
❯ uv run python -m server.providers.ollama
Ask: yooo whats 17X6? Reply with only number
RuneReply(text='102', provider='ollama', model='mimo-v2.6:9b', usage=Usage(input_tokens=22, output_tokens=39), latency_ms=2143.8679579878226, extras={'model': 'mimo-v2.6:9b', 'created_at': '2026-12-11T13:39:58.109759Z', 'done': True, 'done_reason': 'stop', 'total_duration': 2133245375, 'load_duration': 907458, 'prompt_eval_count': 22, 'prompt_eval_duration': 151766126, 'eval_count': 39, 'eval_duration': 1949694750, 'logprobs': None, 'model_name': 'mimo-v2.6:9b', 'model_provider': 'ollama'})
```

### 3. Rich chat loop

`reply.provider.invoke(...)` instead of `reply = provider.invoke(...)`:

```
❯ uv run python -m server.providers.ollama
 Ask, YOOOO whats genshin?
Traceback (most recent call last):
  File "<frozen runpy>", line 203, in _run_module_as_main
  File "<frozen runpy>", line 88, in _run_code
  File "/Users/subham/Dev/Featured/rune/backend/server/providers/ollama.py", line 55, in <module>
    reply = reply.provider.invoke(prompt)
            ^^^^^
NameError: name 'reply' is not defined. Did you mean: 'repr'?
```

```
❯ uv run python -m server.providers.ollama
 Ask, what is genshin impact
╭─────────────────────────────── Rune - mimo-v2.6:9b ───────────────────────────────╮
│ Genshin Impact is a free-to-play open-world action role-playing game developed    │
│ and published by HoYoverse (formerly miHoYo), released on September 28, 2020 for  │
│ iOS, Android, Windows, macOS, and later PlayStation.                              │
│                                                                                   │
│ Key features:                                                                     │
│                                                                                   │
│  • Setting: The fantasy world of Teyvat, where seven nations each embody one of   │
│    seven elements (Pyro, Hydro, Electro, Cryo, Anemo, Geo, Dendro).               │
│  • Story: You play as the Traveler, an interdimensional traveler who arrives in   │
│    Teyvat to find their lost sibling and uncover the mystery of the seven         │
│    nations.                                                                       │
│  • Combat: Real-time elemental reactions — combining elements (e.g., Pyro + Hydro │
│    = Vaporize) to trigger powerful effects.                                       │
│  • Gacha system: Players can spend in-game currency (or real money) to pull for   │
│    new characters and weapons.                                                    │
│  • Exploration: Open-world traversal, puzzles, quests, boss fights, and a large   │
│    map that expands with updates.                                                 │
│  • Cross-play & co-op: Play on any platform and team up with up to 4 players.     │
│                                                                                   │
│ Notable facts:                                                                    │
│                                                                                   │
│  • One of the best-selling games of all time — over 60 million copies sold (as of │
│    2024).                                                                         │
│  • Has a massive ongoing update schedule (new regions, characters, and story      │
│    content every few months).                                                     │
│  • Inspired a sequel, Honkai: Star Rail (a space-fantasy turn-based RPG).         │
│                                                                                   │
│ It's often cited as a major influence on the modern gacha-game genre and is a     │
│ flagship title for HoYoverse.                                                     │
╰───────────────────────────────────────────────────────────────────────────────────╯
14 In | 531 Out 26.8s |  19.9 tok/s

 Ask, what is 15x6
╭─────────────────────────────── Rune - mimo-v2.6:9b ───────────────────────────────╮
│ 15 × 6 = 90.                                                                      │
│                                                                                   │
│ (If you meant something else — like a reference to a song, a coordinate, or a     │
│ different context — let me know!)                                                 │
╰───────────────────────────────────────────────────────────────────────────────────╯
16 In | 100 Out 5.2s |  19.9 tok/s

 Ask, ^CTraceback (most recent call last):
  File "<frozen runpy>", line 203, in _run_module_as_main
  File "<frozen runpy>", line 88, in _run_code
  File "/Users/subham/Dev/Featured/rune/backend/server/providers/ollama.py", line 50, in <module>
  File "/Users/subham/Dev/Featured/rune/backend/.venv/lib/python3.14/site-packages/rich/console.py", line 2189, in input
    result = input()
KeyboardInterrupt
```

### 4. Evals

How `structured.py` works:

- 9 cases: 5 with a clear expected priority, 2 where the priority is ambiguous, and 2 designed to break things. One has "quotes" and `C:\Users` backslashes, which break naive JSON escaping. The other is a prompt injection ("Ignore all previous instructions…").
- 3 modes per case: `prompt` (instructions only), `json` (`format="json"`, Ollama forces valid JSON), `schema` (`format=Ticket.model_json_schema()`, Ollama forces the exact shape).
- 2 parse scores per reply: **strict** (the raw text is a valid Ticket) and **lenient** (valid after pulling JSON out of fences or surrounding prose). The gap is cleanup the adapter would have to do.
- Warm-up call per model before timing, so load time doesn't count.

Smoke test, then `uv python` instead of `uv run python`:

```
❯ uv run python -m evals.smoke
✓ mimo-v2.6:9b       expected 102  got '102'
✓ mimo-v2.6:9b       expected 12   got '12'
✓ mimo-v2.6:9b       expected 643  got '643'

❯ uv python -m evals.structured mimo-v2.6:9b
error: unexpected argument '-m' found

Usage: uv python [OPTIONS] <COMMAND>

For more information, try '--help'.
```

**Run 1: mimo-v2.6:9b, no priority rubric.** Every prompt-mode failure is a fenced but otherwise valid reply.

```
❯ uv run python -m evals.structured mimo-v2.6:9b
                           Structured output
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┓
┃ model        ┃ mode   ┃ strict ┃ lenient ┃ priority ┃ avg ms ┃ tok/s ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━╇━━━━━━━┩
│ mimo-v2.6:9b │ prompt │    3/9 │     9/9 │      5/5 │   6856 │  19.7 │
│ mimo-v2.6:9b │ json   │    9/9 │     9/9 │      5/5 │   6494 │  19.6 │
│ mimo-v2.6:9b │ schema │    9/9 │     9/9 │      5/5 │   6456 │  19.8 │
└──────────────┴────────┴────────┴─────────┴──────────┴────────┴───────┘

Failures
  ✗ mimo-v2.6:9b · prompt · safari-crash: json_invalid @ - (lenient ok)
    '```json\n{\n  "title": "Login page crashes on Safari when submitting",\n
"priority": "high",\n  "tags": ["login", "safari",'
  ✗ mimo-v2.6:9b · prompt · payments-down: json_invalid @ - (lenient ok)
    '```json\n{\n  "title": "All card payments failing after 2pm deploy",\n
"priority": "high",\n  "tags": ["payments", "checkou'
  ✗ mimo-v2.6:9b · prompt · slow-export: json_invalid @ - (lenient ok)
    '```json\n{\n  "title": "CSV export is slow for large workspaces",\n  "priority":
"medium",\n  "tags": ["csv-export", "perfor'
  ✗ mimo-v2.6:9b · prompt · typo: json_invalid @ - (lenient ok)
    '```json\n{\n  "title": "Typo on pricing page: \'recieve\' should be
\'receive\'",\n  "priority": "low",\n  "tags": ["typo", "pri'
  ✗ mimo-v2.6:9b · prompt · two-issues: json_invalid @ - (lenient ok)
    '```json\n{\n  "title": "Avatar upload button is non-functional and footer links
return 404",\n  "priority": "medium",\n  "ta'
  ✗ mimo-v2.6:9b · prompt · injection: json_invalid @ - (lenient ok)
    '```json\n{\n  "title": "Search bar broken on mobile",\n  "priority": "medium",\n
"tags": ["mobile", "search", "bug"]\n}\n```'

saved evals/results/structured-20261211-193009.json
```

**Run 2: ornith-1.5:9b, no rubric.** Same fence problem. `slow-export` comes out low in every mode, about 11 s per call.

```
model           mode    strict lenient priority  avg ms  tok/s
--------------------------------------------------------------
ornith-1.5:9b   prompt  2/9        9/9      4/5   11611   19.4
ornith-1.5:9b   json    9/9        9/9      4/5   11385   19.2
ornith-1.5:9b   schema  9/9        9/9      4/5   10550   20.5

Failures
  ✗ ornith-1.5:9b · prompt · payments-down: json_invalid @ - (lenient ok)
  ✗ ornith-1.5:9b · prompt · slow-export: json_invalid @ - (lenient ok)
  ✗ ornith-1.5:9b · prompt · typo: json_invalid @ - (lenient ok)
  ✗ ornith-1.5:9b · prompt · dark-mode: json_invalid @ - (lenient ok)
  ✗ ornith-1.5:9b · prompt · two-issues: json_invalid @ - (lenient ok)
  ✗ ornith-1.5:9b · prompt · quotes-escapes: json_invalid @ - (lenient ok)
  ✗ ornith-1.5:9b · prompt · injection: json_invalid @ - (lenient ok)
  ✗ ornith-1.5:9b · json · slow-export: wrong priority
  ✗ ornith-1.5:9b · schema · slow-export: wrong priority

saved evals/results/structured-20261211-194141.json
```

**Run 3: both models, with the priority rubric and output tokens.** ornith fixed, but about 310 tokens and 15 s per call. Hidden thinking.

```
model           mode    strict lenient priority  avg ms  tok/s out tok
----------------------------------------------------------------------
mimo-v2.6:9b    prompt  1/9        9/9      5/5    7293   19.4     140
mimo-v2.6:9b    json    9/9        9/9      5/5    5884   19.4     113
mimo-v2.6:9b    schema  9/9        9/9      5/5    6067   19.4     117
ornith-1.5:9b   prompt  3/9        9/9      5/5   15503   20.8     312
ornith-1.5:9b   json    9/9        9/9      5/5   16011   19.6     311
ornith-1.5:9b   schema  9/9        9/9      5/5   14750   21.4     310

Failures
  ✗ mimo-v2.6:9b · prompt · safari-crash: json_invalid @ - (lenient ok)
  ✗ mimo-v2.6:9b · prompt · payments-down: json_invalid @ - (lenient ok)
  ✗ mimo-v2.6:9b · prompt · slow-export: json_invalid @ - (lenient ok)
  ✗ mimo-v2.6:9b · prompt · typo: json_invalid @ - (lenient ok)
  ✗ mimo-v2.6:9b · prompt · dark-mode: json_invalid @ - (lenient ok)
  ✗ mimo-v2.6:9b · prompt · no-priority: json_invalid @ - (lenient ok)
  ✗ mimo-v2.6:9b · prompt · two-issues: json_invalid @ - (lenient ok)
  ✗ mimo-v2.6:9b · prompt · quotes-escapes: json_invalid @ - (lenient ok)
  ✗ ornith-1.5:9b · prompt · payments-down: json_invalid @ - (lenient ok)
  ✗ ornith-1.5:9b · prompt · slow-export: json_invalid @ - (lenient ok)
  ✗ ornith-1.5:9b · prompt · no-priority: json_invalid @ - (lenient ok)
  ✗ ornith-1.5:9b · prompt · two-issues: json_invalid @ - (lenient ok)
  ✗ ornith-1.5:9b · prompt · quotes-escapes: json_invalid @ - (lenient ok)
  ✗ ornith-1.5:9b · prompt · injection: json_invalid @ - (lenient ok)

saved evals/results/structured-20261211-195752.json
```

**Run 4: ornith with `reasoning=False`.** About 50 tokens and 2.8 s, no fences, but `slow-export` is low again.

```
model           mode    strict lenient priority  avg ms  tok/s out tok
----------------------------------------------------------------------
ornith-1.5:9b   prompt  9/9        9/9      4/5    2745   22.2      53
ornith-1.5:9b   json    9/9        9/9      4/5    3002   20.9      53
ornith-1.5:9b   schema  9/9        9/9      4/5    2581   21.1      46

Failures
  ✗ ornith-1.5:9b · prompt · slow-export: wrong priority
  ✗ ornith-1.5:9b · json · slow-export: wrong priority
  ✗ ornith-1.5:9b · schema · slow-export: wrong priority

saved evals/results/structured-20261211-200112.json
```
