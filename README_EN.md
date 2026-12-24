<div align="center">

# 🛠️ agent-foreman

**Zero-dependency Architect-Worker AI Dispatch & Verification Console**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen.svg)](#quick-start)
[![Agent Skill](https://img.shields.io/badge/Agent_Skill-Claude_%7C_Codex_%7C_Gemini-orange.svg)](#quick-start)
[![GitHub Stars](https://img.shields.io/github/stars/youngman05/agent-foreman?style=social)](https://github.com/youngman05/agent-foreman)

**English** | [简体中文](./README.md)

</div>

Let a frontier reasoning model (such as GPT-6.3 Astra or Claude Fable 5.2) act purely as your **Engineering Foreman**—focusing on architecture, authoring high-density specifications with explicit guardrails, and reviewing ground-truth Git diffs—while delegating codebase scouting and multi-step edit/test loops to fast, low-cost worker models or account-authenticated local clients (such as DeepSeek V4.1 Flash, Kimi K3.1 Pro, or Gemini CLI).

Unlike heavyweight multi-window desktop IDEs (e.g., Orca or T3 Code), `agent-foreman` has **no GUI bloat and zero third-party `pip` dependencies** (Python 3.9+ standard library only). It works out of the box both as an **Agent Skill** (for Claude Code, Codex, Antigravity, OpenCode) and as a standalone CLI.

---

## Terminal Startup Preview

When running `cruise` (or `status` in an interactive TTY), `agent-foreman` prints a 6-line `ANSI Shadow` truecolor gradient logo directly above the existing progress dashboard. Non-TTY pipes strip ANSI colors automatically, narrow terminals (`< 62` cols) fall back to a compact single-line badge, and non-UTF-8 consoles fall back to pure ASCII.

<p align="center">
  <img src="./assets/terminal-banner-preview.svg" alt="agent-foreman terminal startup logo and cruise dashboard preview" width="618" />
</p>

Customize via environment variables:

| Variable | Description |
| :--- | :--- |
| `AGENT_FOREMAN_THEME` | Gradient theme: `forge` (default) / `cyber` / `emerald` |
| `AGENT_FOREMAN_BANNER=0` | Disable the startup logo |
| `AGENT_FOREMAN_COLOR=0\|1` | Force disable or enable 24-bit ANSI colors |
| `NO_COLOR=1` | Standard opt-out to disable terminal colors |

---

## 💡 Why Architect-Worker Dispatch Cuts Token Costs by 70%+ Without Losing Quality

1. **Isolating `O(N^2)` Trial-and-Error Context Bloat**: When a frontier agent searches files, edits boilerplate, hits test failures, reads stack traces, and retries across 20 tool calls, tens of thousands of input tokens are re-billed on every turn. `agent-foreman` traps that entire trial-and-error loop inside the worker session; the Foreman only pays for **one concise Spec out + one clean Git Diff review in**.
2. **Closing the Capability Gap via High-Density Specs**: When an experienced engineer specifies exact file anchors, reusable helpers, and edge-case pitfalls, fast models produce near-frontier code. `agent-foreman` enforces a structured 6-section Engineering Spec template so the Foreman writes those guardrails for you.
3. **Zero-Trust External Audit**: Fast models occasionally claim tests passed without running them or touch unrelated files. After a worker finishes, `agent-foreman` independently performs:
   - Workspace content-hash snapshots and **Allow-Files / Forbid-Files boundary enforcement**;
   - **External independent execution of `--verify` commands**;
   - Ground-truth **Git / Unified Diff** extraction (including newly created untracked files).
4. **2-Strike Revise Circuit Breaker**: Supports stateful `--resume` revisions via `revise <task_id>`, capped at 2 rounds by default. Once reached, the circuit breaker stops unproductive loops and instructs the Foreman to take over the final 10% directly.
5. **Native File-Based Memory (PWF) Coexistence**: Automatically exempts `task_plan.md`, `progress.md`, and `findings.md` from dirty-tree blocks, shields them from worker tampering by default, and filters them out of worker audit diffs.

---

## 🔌 Four Unified Drivers: API Relays, Local OAuth Accounts & GUI Chat Bridges

Real-world setups mix API relays, OAuth CLI subscriptions, and desktop chat apps. `agent-foreman` unifies all four under a single profile system:

- **`api`**: Built-in zero-dependency tool-calling worker speaking both **OpenAI** (`/chat/completions`) and **Anthropic** (`/v1/messages`) protocols. System prompt + 6-tool schema overhead is only **~600 tokens** (saving ~95% cold-start overhead compared to spawning heavy CLIs).
- **`acp`**: Built-in lightweight **Agent Client Protocol** stdio client for account-authenticated tools (`gemini --acp`, `opencode acp`, `kimi acp`, `qwen --acp`, `dsh`). Uses your existing OAuth login without API keys and physically denies write permissions during `scout` runs.
- **`claude` / `codex` / `agy`**: Drives headless Claude Code, Codex, or Antigravity CLIs while stripping host session env vars and supporting per-profile `--env-file` overrides.
- **`handoff`**: Compliant clipboard/packet bridge for desktop or web-only chat apps without CLIs or APIs (e.g., **Doubao Desktop running Kimi 3.1 Pro / DeepSeek**). Bundles your Spec + target source files + strict `<<<EDIT>>>` / `<<<FILE>>>` patch formatting onto your clipboard (`--copy`), then parses the pasted reply via `apply --from-clipboard` and runs the exact same boundary check, unit tests, and Git diff audit.

---

## 🚀 Quick Start

Requires **Python 3.9+** and **Git** only.

```bash
git clone https://github.com/youngman05/agent-foreman.git ~/.agents/skills/agent-foreman

# Symlink as an Agent Skill (Claude Code / Antigravity)
mkdir -p ~/.claude/skills && ln -sfn ~/.agents/skills/agent-foreman ~/.claude/skills/agent-foreman
mkdir -p ~/.gemini/config/skills && ln -sfn ~/.agents/skills/agent-foreman ~/.gemini/config/skills/agent-foreman

# Auto-discover installed CLIs/ACP agents and initialize config
python3 ~/.agents/skills/agent-foreman/foreman.py init
```

### Add a Low-Cost Native API Worker (Relay / DeepSeek / OpenRouter)

```bash
python3 foreman.py profile add-api ds-flash \
  --protocol openai \
  --base-url https://your-relay.example.com/v1 \
  --model deepseek-v4.1-flash \
  --api-key-env RELAY_API_KEY

python3 foreman.py profile set-default --worker ds-flash --fallbacks gemini
```

---

## Core Commands

```bash
# 1. Read-only scouting (saves Foreman context; add --async for detached background run)
python3 foreman.py scout ./project "Map auth middleware files, line numbers, and call chain" [--async]

# 2. Spec-driven dispatch (supports isolated --worktree and --async zero-polling execution)
python3 foreman.py dispatch ./project ./spec.md --verify "pytest -q" --worktree [--async]

# 3. Stateful revision with circuit-breaker protection
python3 foreman.py revise <task_id> "Keep auth.py intact; handle empty token header at middleware.py:48" [--async]

# 3b. Silent blocking wait for --async jobs (zero output while running, emits full audit report on completion)
python3 foreman.py wait <task_id...> [--timeout 540] [--any]

# 3c. Unmanned multi-phase cruise runner (1 Phase = 1 fresh Lead Foreman session via task_plan.md, zero context bloat)
python3 foreman.py cruise ./project ./goal.md --lead codex --verify "pytest -q" [--async]

# 4. Apply reply from GUI/Web chat models (handoff driver)
python3 foreman.py apply <task_id> --from-clipboard

# 5. Accept or discard isolated Git worktree sandboxes
python3 foreman.py worktree accept <task_id>
python3 foreman.py worktree discard <task_id>

# 6. View offloaded tool steps, revise ratios, and worker token ledger
python3 foreman.py stats
```

---

## Running Tests

```bash
python3 tests/lint_repo.py
python3 -m unittest discover -s tests -p "test_*.py" -v
```

---

## Acknowledgements & License

- Local CLI discovery and ACP client interoperability draw inspiration from [KKKKhazix/khazix-skills (`agent-cast`)](https://github.com/KKKKhazix/khazix-skills/tree/main/agent-cast).
- Released under the [MIT License](./LICENSE).
