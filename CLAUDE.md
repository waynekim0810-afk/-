# CLAUDE.md

This file provides guidance to Claude Code and other AI assistants working in this repository.

**Last reviewed:** 2026-03-31

---

## Project Overview

**Brandy Content Engine** is a multi-agent Python system that automates social media content creation for a dog named Brandy. It runs a sequential pipeline of six Claude-powered agents to produce content ideas, platform-specific scripts, thumbnails, hashtags, and a weekly posting schedule for Instagram, TikTok, and YouTube.

---

## Directory Structure

```
/
├── brandy_engine.py   # Entire application — all agents, orchestrator, and CLI
└── CLAUDE.md          # This file
```

All output is written to `~/BrandyContent/week_<timestamp>/` at runtime (not committed).

---

## Setup

**Requirement:** Python 3.8+ and the `anthropic` package.

```bash
pip install anthropic
export ANTHROPIC_API_KEY='your-key-here'
```

---

## Running the Project

```bash
# Interactive full pipeline (pauses for review after idea generation)
python brandy_engine.py

# Full pipeline with no pauses
python brandy_engine.py --batch

# Start with a specific theme
python brandy_engine.py --topic "beach day"

# Run a single agent
python brandy_engine.py --agent trend
python brandy_engine.py --agent script --topic "bath time reactions"
# Agent choices: trend | script | hashtag | visual | schedule
```

---

## Architecture

All code lives in `brandy_engine.py`. Key components:

### `Agent` (base class)
Wraps a single `client.messages.create()` call. Every agent has a `name`, `emoji`, `role`, and a `system_prompt` baked in at construction. The `run(user_prompt, context)` method is the only public interface — it prints status, calls the API, and returns the raw text response.

### Agents (subclasses of `Agent`)

| Class | CLI key | Responsibility |
|---|---|---|
| `TrendScout` | `trend` | Generates 10 content ideas with hooks, platform fit, and difficulty |
| `ScriptWriter` | `script` | Writes full scripts (hook → body → CTA) with shot lists and audio notes |
| `HashtagEngine` | `hashtag` | Produces platform-specific hashtag sets, captions, and SEO metadata |
| `VisualDirector` | `visual` | Creates thumbnail/cover image concepts with composition details |
| `SchedulePlanner` | `schedule` | Builds a 7-day cross-platform posting calendar with batch filming plan |

### `Orchestrator`
Runs agents in sequence, passing outputs forward as context:

```
TrendScout → [human approval gate] → ScriptWriter → VisualDirector
          → HashtagEngine → SchedulePlanner → 00_SUMMARY.md
```

Each step's output is saved to a numbered `.md` file before the next agent runs. `--batch` skips the approval gate.

### Configuration constants (top of file)

| Constant | Purpose |
|---|---|
| `MODEL` | Claude model ID used by all agents |
| `OUTPUT_DIR` | Root output path (`~/BrandyContent`) |
| `MAX_TOKENS` | Max response tokens per agent call |
| `BRANDY_PROFILE` | Freeform dog profile injected into every system prompt |
| `PLATFORM_SPECS` | Dict of platform constraints injected into `ScriptWriter` |

---

## Customization

Before first use, fill in `BRANDY_PROFILE` at the top of `brandy_engine.py` with Brandy's actual breed, personality, quirks, and target audience. This string is interpolated into every agent's system prompt.

---

## Key Conventions

- **One file:** Keep everything in `brandy_engine.py` unless the file grows beyond reasonable size.
- **Agent interface:** All agents expose only `run(**kwargs) -> str`. Do not add methods to individual agents.
- **No streaming:** Agents use standard `messages.create()`, not streaming. Keep it that way unless latency becomes a problem.
- **Output is markdown:** All saved files are `.md`. Don't change this without updating `Orchestrator.save_output` and the summary table.
- **Error handling:** `Agent.run()` catches `anthropic.APIError` and returns an `"ERROR: ..."` string. Downstream agents receive this string — they won't crash but output will be degraded. Don't add more layers of error handling.

---

## Security

- Never commit `ANTHROPIC_API_KEY` or any `.env` file.
- The API key check in `main()` exits early with a clear message if the key is missing — don't remove this gate.

---

## Git Workflow

- **Active development branch:** `claude/add-claude-documentation-bVH5v` (current session)
- Branch naming for Claude sessions: `claude/<task-slug>-<id>`
- Commit with descriptive messages explaining *why*, not just *what*.
- Push with: `git push -u origin <branch-name>`
- Do **not** push to `main`/`master` without explicit user permission.
- Do **not** create pull requests unless the user explicitly asks.

---

## Updating This File

- After adding new agents, update the agent table and pipeline diagram.
- After changing CLI flags, update the "Running the Project" section.
- After changing `MODEL` or `OUTPUT_DIR`, update the configuration table.
- Update **Last reviewed** whenever this file changes meaningfully.
