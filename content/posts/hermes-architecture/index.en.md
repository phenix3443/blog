---
title: Hermes Agent Architecture and Runtime Internals
description: A source-level tour of Hermes Agent v1.0.0 covering seven runtime topologies, Profile isolation, the AIAgent loop, five protocol adapters, prompt caching and context compression, four layers of self-improvement, the multichannel gateway, and security approvals.
slug: hermes-architecture
date: 2026-12-11T11:31:00+08:00
draft: false
comment: true
toc: true
reward: true
math: false
series: []
categories: ["Artificial Intelligence"]
tags: ["hermes", "ai-agent", "architecture"]
images: []
disclaimer:
  type: ai-translated
translation_source_sha256: ad04686e47c920a20c52d8bc0b629c2cda1685ed16716c5bd4eb429dfdbd2f18
---

Hermes Agent is an open-source agent framework built around self-improvement and consistent behavior across interfaces. Based on the Hermes Agent `v1.0.0` source code (commit `2e0157dd93`), this article examines its seven runtime modes, Profile isolation, the core `AIAgent` loop, four layers of self-improvement, pluggable terminal execution backends, and defense-in-depth security model.

<!--more-->

## 1. Purpose and Overall Architecture

Hermes Agent centers on a synchronous Python engine, `AIAgent`, that brings together conversational reasoning, tool calls, context compression, memory, and reusable skills. A range of outer hosts—the command line, an Ink terminal interface, a Web dashboard, an Electron desktop app, a multichannel messaging gateway, an IDE protocol adapter, scheduled jobs, and subagents—reuse that engine under their own concurrency models.

The codebase combines a **Python backend with TypeScript frontends**:

| Layer | Stack and Dependency Management | Core Directories |
| :--- | :--- | :--- |
| **Python engine and services** | Primarily targets Python 3.14 (`>=3.11,<3.15`), with all direct dependencies pinned to exact versions and a three-day minimum release age enforced through `uv`; heavyweight provider and platform SDKs are optional dependencies installed on demand by the built-in `pm/` | `run_agent.py`, `agent/`, `tools/`, `terminal_backends/`, `approval/`, `persistence/`, `gateway/`, `cron/`, `acp_adapter/`, `hermes_cli/`, `plugins/` |
| **TypeScript frontends** | Node `>=26` + `pnpm ^12` (14-day minimum dependency release age and a strict build allowlist), with React 19 across all frontends | `ui-tui/` (`@hermes/ink`, the new terminal UI), `web/` (Vite 8 + Tailwind v4 dashboard), `apps/desktop/` (Electron 44 + CodeMirror 6 + xterm.js + noVNC) |

```mermaid
flowchart TB
    subgraph Surfaces["Interfaces and External Hosts"]
        CLI["Classic Python CLI\nprompt_toolkit + rich"]
        TUI["Ink TUI Terminal\nui-tui (React 19)"]
        Desktop["Web Dashboard / Electron Desktop\nFastAPI + web / apps/desktop"]
        IM["21 Messaging Platform Plugins\nTelegram / Discord / Slack / WhatsApp etc."]
        API["OpenAI-Compatible API Server\n/v1/chat/completions / /v1/runs"]
        ACP["IDE Adapter\nhermes-acp (stdio JSON-RPC)"]
        Cron["Cron Scheduled Jobs / Batch Jobs / Subagents"]
    end

    subgraph Runtime["Gateway and Bridge Layer"]
        GW["GatewayRunner Daemon\n128-Slot AIAgent LRU Cache + Thread Pool\nMulti-Profile Multiplexing"]
        TuiGW["tui_gateway\nWebSocket / stdio JSON-RPC"]
    end

    subgraph Core["Core Engine run_agent.py: AIAgent (14 Mixins)"]
        Loop["agent/conversation_loop.py\nPhase Pipeline + Tool Iteration Loop"]
        Prompt["Three-Layer Frozen System Prompt\nstable / context / volatile"]
        Proto["Five Protocol Adapters + Credential Pool\nChat / Responses / Anthropic / Bedrock / Codex"]
        Comp["ContextCompressor + Prompt Caching\n4 Cache Breakpoints + Adaptive 5m/1h TTL"]
        Review["Background Self-Review Fork\nagent/background_review.py"]
    end

    subgraph Infra["Persistence, Tools, and Security"]
        StateDB["SQLite WAL State Database (state.db)\nSession Lineage + Dual FTS5 Full-Text/Substring Search"]
        MemSkill["Memory and Skills\nMEMORY.md / USER.md / SKILL.md"]
        Tools["Tool Registry + Toolsets + MCP\nBM25 Deferred Tool Discovery"]
        Term["Terminal Execution Backends terminal_backends\nlocal / docker / modal / daytona / ssh etc."]
        Sec["Security Gates approval + redact\nHardline / Guardian LLM / End-to-End Redaction"]
    end

    CLI & Cron & ACP --> Loop
    TUI & Desktop --> TuiGW --> GW
    IM & API --> GW --> Loop
    Loop --> Prompt & Proto & Comp
    Loop -.Spawned in background after turn.-> Review
    Loop --> StateDB & MemSkill & Tools
    Review --> MemSkill
    Tools --> Sec --> Term
```

## 2. Seven Runtime Modes and Process Topologies

Hermes implements the component that does the actual work (`run_agent.py:AIAgent`, [`run_agent.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/run_agent.py#L216-L295)) as a single core engine. Its **seven runtime modes** wrap that engine in seven different combinations of interface, protocol entry point, and process host. Every entry point shares the same memory, skills, tools, and model logic; what differs is how the host manages process lifecycles and concurrency:

| Runtime Mode | Processes and Communication | Typical Use Cases |
| :--- | :--- | :--- |
| **1. Classic Python CLI REPL** ([`hermes_cli/main.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/main.py#L196-L244)) | Instantiates `AIAgent` synchronously in the current terminal process (`prompt_toolkit` + `rich`); closing the terminal ends the process | Ad hoc troubleshooting over SSH; quick conversations in minimal terminal environments |
| **2. New Ink TUI + persistent local Gateway** ([`tui_gateway/agent_factory.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tui_gateway/agent_factory.py#L691)) | The React Ink terminal frontend starts or reuses a persistent Gateway, obtains a single-use ticket over a private pipe, then connects over WebSocket; closing the TUI leaves the session running | Daily terminal-based development, reconnecting after disconnection, and attaching multiple windows to one session |
| **3. Web dashboard and Electron desktop app** ([`hermes_cli/web_server.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/web_server.py#L1-L150)) | `hermes dashboard` starts FastAPI + Uvicorn to serve the frontend and management API; the Electron app connects to a local or SSH-remote Dashboard (and automatically takes over local Cron scheduling when no Gateway is running) | Graphical workflows, reading long responses and previewing files, and centrally managing multiple Profiles and scheduled jobs |
| **4. Multichannel Gateway daemon** ([`gateway/run.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/run.py#L53-L120)) | A single asynchronous event loop hosts all messaging platforms, with a built-in 128-slot `AIAgent` LRU cache (entries expire after one idle hour); synchronous turns run in an unbounded thread pool; supports multiple Profiles in one process | Always-on personal or team messaging assistants for Telegram, Discord, Slack, and other platforms |
| **5. OpenAI-compatible API Server** ([`gateway/platforms/api_server.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/platforms/api_server.py#L1-L100)) | Runs as a built-in Gateway adapter (default: `http://localhost:8642/v1`), exposing `/v1/chat/completions`, `/v1/responses`, `/v1/runs` (SSE + approval/steering/stop), and `/p/<profile>/` routes | Letting external applications, custom frontends, or automation scripts call Hermes—with tools and memory—through a standard LLM API |
| **6. ACP IDE adapter** ([`acp_adapter/server.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/acp_adapter/server.py#L1-L150)) | Sends redacted logs to `stderr`, reserves `stdout` for Agent Client Protocol (ACP) JSON-RPC, and bridges synchronous `AIAgent` execution through a four-thread pool | Integration with ACP-compatible IDEs or precise subprocess control by external orchestration systems |
| **7. Background and batch runners** ([`cron/scheduler.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/cron/scheduler.py), [`agent/background_review.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/background_review.py)) | Instantiate `AIAgent` directly and constrain its capabilities through constructor parameters (`skip_memory`, `enabled_toolsets`, `parent_session_id`) | Unattended scheduled checks and briefings (Cron), parallel subagent work, post-turn background reviews, and batch evaluations |

## 3. Multi-Profile Configuration Isolation and the SQLite WAL State Database

### 3.1 `HERMES_HOME` and Profile Isolation

A **Profile** is an independent agent identity or workspace. Each named Profile lives under `~/.hermes/profiles/<name>/` ([`hermes_cli/profiles.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/profiles.py#L46-L100)) and has its own isolated `config.yaml`, `.env`, `SOUL.md`, `memories/`, `sessions/`, `skills/`, `logs/`, `plans/`, `workspace/`, `cron/`, and `state.db`.

Profiles address three common needs:

- **Specialists for different roles**: Separate operations, marketing, and research into Profiles with different models, tool permissions, and personas, keeping their skills and memories separate.
- **Work/personal and client isolation**: Give each project its own API keys, approval policy, and long-term memory to prevent information from leaking between projects.
- **Low-cost experiments through cloning**: Clone an existing Profile to test a new model or prompt. Cloning automatically excludes runtime lock files, historical databases, and scheduled-job directories to prevent duplicate execution. Delete the cloned directory when the experiment is over.

Internally, [`hermes_constants.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_constants.py#L31-L217) resolves paths in this order: **thread-/coroutine-local `ContextVar` (`hermes_scope`) → `HERMES_HOME` environment variable → platform default directory (POSIX: `~/.hermes`)**. This avoids changing process-wide environment variables and enables **multi-Profile multiplexing (`gateway.multiplex_profiles`)**:

- **How it works**: Normally, one Gateway process serves one Profile, so five Profiles require five persistent Python processes. With multiplexing enabled, **one Gateway process can host all named Profiles**. During execution, each incoming message (via `source.profile`) or API request (via the `/p/<profile>/...` path prefix) uses `ContextVar` to bind the appropriate Profile's `HERMES_HOME`. Configuration, allowlists, memory, skills, and `state.db` remain separate.
- **When to use it**: Multiplexing suits memory-constrained servers or personal computers running several role-specific assistants, avoiding the memory overhead of multiple Python processes. It also lets a single API port route requests to different roles by path and supports low-overhead cross-Profile wake-ups within the process. Multiplexing provides **logical isolation within one process**; strong operating-system-level security isolation still requires separate processes or sandboxes.

### 3.2 `config.yaml`, `.env`, and `SOUL.md`

- **`config.yaml`** ([`hermes_cli/config.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/config.py#L163-L188)): Serializes reads and writes with a reentrant lock and caches configuration in memory using the file's modification time and size. Supports `${VAR}` environment-variable expansion. If YAML becomes temporarily invalid during editing, it falls back to the last successfully expanded configuration snapshot, preventing security rules such as `approvals.deny` from being silently cleared.
- **`.env` write denylist** ([`hermes_cli/config.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/config.py#L86-L160)): Credentials are stored in `.env`, but `validate_env_var_name_for_write()` prohibits writes to high-risk variables such as `LD_*`, `DYLD_*`, `GIT_CONFIG_*`, `PYTHONPATH`, `NODE_OPTIONS`, `PATH`, `HERMES_HOME`, `HERMES_YOLO_MODE`, and `HERMES_REDACT_SECRETS`, closing off privilege escalation through configuration interfaces.
- **`SOUL.md`**: Defines the agent's personality and style. Injection patterns in the user's own `SOUL.md` under `HERMES_HOME` produce warnings without blocking the content. In project context files (`.hermes.md`, `AGENTS.md`, `.cursorrules`) and externally imported `SOUL.md` files, matching content is blocked and replaced with `[BLOCKED: ...]`.

### 3.3 `state.db` Persistence Architecture

Session data and coordination state shared across processes live in the SQLite database `state.db`, with write-ahead logging (WAL) enabled ([`persistence/sqlite/_schema_ddl.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/persistence/sqlite/_schema_ddl.py#L124-L482), schema v35):

- **Session lineage and dual full-text search (FTS5)**: The `sessions` table records `parent_session_id`, compression/branch/reset lineage, and version generations. The `messages` table has two associated FTS5 virtual tables: `messages_fts` for word-based full-text search and `messages_fts_trigram` for substring search. Both use views that truncate tool output with `role='tool'` to its first 8192 characters, preventing oversized command output from bloating the indexes.
- **Multiprocess coordination tables**: Tables including `runtime_epoch`, `session_admissions`, `session_turn_leases`, `compression_locks`, `gateway_routing`, `gateway_heartbeats`, `async_delegations`, and `resumable_subagents` support sessions shared across views, mutually exclusive context compression, and recovery of asynchronous delegations.

## 4. A Complete Turn Through the `AIAgent` Core Engine

`AIAgent` organizes its capabilities into 14 functional mixins. The core conversation loop in [`agent/conversation_loop.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/conversation_loop.py#L1740-L1823) divides each turn into a clear sequence of phases:

```mermaid
sequenceDiagram
    participant User as User / Channel / API
    participant ConvLoop as conversation_loop.py
    participant Prompt as SystemPrompt + PromptCaching
    participant Comp as ContextCompressor
    participant API as Five Protocol Adapters + Credential Pool
    participant Tool as Tool Registry + Approval + Terminal
    participant Rev as BackgroundReview Fork

    User->>ConvLoop: Submit user input
    ConvLoop->>Prompt: Build and freeze three-layer System Prompt on first use
    loop Tool iteration loop (bounded by iteration and time budgets)
        ConvLoop->>ConvLoop: Check interruption signals / wrap-up prompt at 80% of time budget
        ConvLoop->>Comp: Check context window; prune and summarize if over limit
        ConvLoop->>Prompt: Set 4 cache_control breakpoints and 5m/1h TTL
        ConvLoop->>API: Stream model call (rotate credentials on 401 / rate-limit backoff / model fallback)
        API-->>ConvLoop: Normalize text, thinking blocks, and tool_calls
        ConvLoop-->>User: Push streaming deltas (Gateway edits progressively via StreamConsumer)
        opt Contains tool_calls
            ConvLoop->>Tool: Validate arguments → approval gate → execute terminal/MCP/built-in tools
            Tool-->>ConvLoop: Add redacted and truncated tool results to context
        end
    end
    ConvLoop->>ConvLoop: finalize_turn: persist to state.db + run plugin post-hooks
    ConvLoop-->>User: Return final response
    ConvLoop--)Rev: Fork review agent in background thread (reuse parent prefix cache; save memory and skills)
```

### 4.1 Three-Layer Frozen System Prompt and Cache Management

To maintain upstream model prompt-cache hits throughout a session, [`agent/system_prompt.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/system_prompt.py#L1-L120) **builds and freezes** the system prompt at session startup, rebuilding it only during context compression. It concatenates three layers in order from least to most frequently changing:

1. **`stable` layer**: The `SOUL.md` persona; guidance on tools, memory, skills, and parallel calls; and runtime environment and platform instructions.
2. **`context` layer**: A workspace snapshot, caller-supplied instructions, and project context files found by walking upward from the current directory to the `.git` root. Reads have a five-second watchdog timeout to prevent network-drive hangs, and content is scanned for prompt injection.
3. **`volatile` layer**: The skill directory index, frozen snapshots of `MEMORY.md` / `USER.md`, context from external memory plugins, frozen plugin prompt blocks, and the session start timestamp.

On top of this, [`agent/prompt_caching.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/prompt_caching.py#L1-L180) places **four `cache_control` breakpoints** by default: the static system prefix, the end of the system prompt, and the two most recent non-system messages. It skips cache writes for one-off requests to avoid unnecessary write charges and automatically selects a cache TTL by session source: short-cycle, machine-driven sources (`subagent`, `cron`, `webhook`, `api_server`, `curator`) use **`5m`**, while human-facing sources (`cli`, `tui`, `desktop`, and chat platforms) use **`1h`**.

### 4.2 Five Protocol Adapters and the Credential Pool

[`hermes_cli/runtime_provider.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/runtime_provider.py#L1-L150) handles routing and credential resolution. It freezes route configuration when a session is created to prevent endpoint/key mismatches if `config.yaml` changes during execution. Five transport protocols are supported natively:

- `chat_completions`: Standard OpenAI-compatible interfaces, including OpenRouter and local Ollama/vLLM/llama.cpp.
- `codex_responses` ([`agent/codex_responses_adapter.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/codex_responses_adapter.py#L1-L90)): OpenAI / xAI Responses API; isolates encrypted reasoning content by issuer and model to prevent cross-endpoint 400 errors.
- `anthropic_messages` ([`agent/anthropic_adapter.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/anthropic_adapter.py#L1-L90)): Anthropic's native Messages API; automatically distinguishes API key and OAuth authentication and handles the thinking-budget modes of different Claude versions.
- `bedrock_converse`: AWS Bedrock Converse API.
- `codex_app_server`: Delegates the entire turn to a `codex app-server` subprocess.

`CredentialPool` manages multiple API keys and OAuth accounts, applying per-model cooldowns and credential rotation after 401 responses or rate limits. It also supports automatic switching between primary and fallback models.

### 4.3 Progressive Context Compression

As a conversation approaches the context limit, [`agent/context_compressor.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/context_compressor.py#L1-L180) applies three compression steps in increasing order of cost:

1. **Prune tool output first**: Trim large, stale tool outputs from earlier turns, freeing space without calling an auxiliary model where possible.
2. **Preserve the beginning and end; summarize the middle**: Keep core instructions at the start and a recent conversation window at the end. Send only the middle turns to an inexpensive auxiliary model (`auxiliary.compression`) for a structured summary. If that model times out or fails repeatedly, switch to a fallback summarization route or a deterministic summary.
3. **Archive the lineage**: After compression, create a new session record linked to the previous session through `parent_session_id`, preserving a traceable history.

## 5. The Tool System and Pluggable Terminal Execution Backends

### 5.1 Tool Registration, Toolset Filtering, and BM25 Deferred Discovery

- **Unified registry** ([`tools/registry.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/registry.py#L1-L180)): The 38 built-in tool modules register `ToolEntry` records in a deterministic order. Each record includes a name, toolset, schema, handler, prerequisite environment checks, result character limit, and minimum timeout. `ContextVar` supports session-scoped tool overlays, and the dispatch boundary truncates oversized error bodies to 2048 characters.
- **Toolset configuration** ([`tools/toolsets.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/toolsets.py#L33-L150)): Core interactive toolsets cover files, terminals, search, browsers, memory, skills, delegation, scheduled jobs, boards, and multimodal capabilities. Webhook contexts automatically receive a restricted, read-only subset without file or terminal access.
- **BM25 deferred discovery**: For infrequently used tools or large collections of remote MCP tools, `tools/deferral.py` hides full schemas. Instead, `tools/tool_search.py` retrieves and loads them on demand using BM25 and stemming, substantially reducing per-request context overhead.

### 5.2 A Unified Terminal Execution Abstraction (`terminal_backends/`)

All terminal execution backends inherit from [`BaseEnvironment`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/terminal_backends/environment.py#L1-L120) and use a **spawn-per-call** model: every command starts a fresh `bash -c` process. Initialization captures a snapshot of environment variables, functions, and aliases, which is reloaded before subsequent calls. The working directory is persisted through in-band markers for remote execution or temporary files for local execution. When a parent agent and a `delegate_task` subagent share a sandbox, `ContextVar` (`_shell_state_chain`) isolates their shell state.

The factory in [`terminal_backends/backends.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/terminal_backends/backends.py#L138-L307) supports eight types of execution environment: `local`, `docker` (with security options, network controls, and orphaned-container cleanup), `modal` (direct connections and a managed gateway), `daytona`, `vercel_sandbox`, `ssh`, `device`, and plugin-registered custom terminal backends. The underlying implementation strictly distinguishes a command's nonzero exit status from an infrastructure disconnection (`EnvironmentConnectionError`). Disconnected instances are not cached, allowing automatic reconnection.

## 6. Four Layers of Memory and Self-Improvement

Hermes implements improvement over time through four complementary mechanisms:

1. **Declarative long-term memory (`MEMORY.md` / `USER.md`)**:
   - [`tools/memory_tool.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/memory_tool.py#L1-L150) uses cross-platform file locks to manage agent notes (default limit: 2200 characters) and the user profile (default limit: 1375 characters). It supports additions, deletions, edits, and batch operations, with writes subject to approval.
   - Mid-session memory changes update files on disk without changing the frozen System Prompt, preserving prefix-cache hits.
   - [`agent/memory_manager.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/memory_manager.py#L1-L150) dispatches hooks such as `sync_turn` and `prefetch` to built-in storage and at most one external memory plugin. A circuit breaker guards against hangs, and data sent to external plugins is always redacted.
2. **Cross-session retrieval without model calls (`session_search`)**:
   - [`tools/session_search_tool.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/session_search_tool.py#L1-L140) queries the dual FTS5 indexes in `state.db` directly, automatically inferring five modes: cross-session discovery, anchored sliding-window browsing, search within a session lineage, full-segment reading, and recent-session browsing.
   - It automatically hides subagent and internal tool sessions and **downranks**, rather than removes, `cron` sessions so recurring terms do not dominate search results.
3. **Procedural memory: progressive skill disclosure and maintenance**:
   - Skills live in `~/.hermes/skills/[category/]<skill>/SKILL.md`, alongside supporting scripts and reference files.
   - Reads follow progressive disclosure ([`tools/skills_tool.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/skills_tool.py#L1-L140)): the System Prompt includes only a directory summary → `skills_list` retrieves the list (with directory-signature caching) → `skill_view` loads full content on demand.
   - For writes, [`tools/skill_manager_tool.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/skill_manager_tool.py#L1-L140) provides creation, patching, and atomic batch operations. Exclusive locks are acquired in skill-hash order to prevent deadlocks, and `skills_guard` scans changes for security threats.
4. **Background self-review (`background_review`)**:
   - Review does not run unconditionally after every turn. [`agent/turn_finalizer.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/turn_finalizer.py#L634-L648) checks several conditions: the turn must finish normally without interruption, `skip_background_review` must be unset (unattended jobs such as Cron skip review by default to save roughly 30K tokens), and a memory or skill interval threshold must be reached (`_memory_nudge_interval` / `_skill_nudge_interval`).
   - When those conditions hold, [`agent/background_review.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/background_review.py#L1-L100) **forks a review `AIAgent`** in a background daemon thread after delivering the response. The reviewer inherits the parent's model, credentials, and frozen system prompt, reusing the same prefix cache.
   - The reviewer has a restricted `memory + skills` tool allowlist. It assesses whether the turn produced preferences worth remembering or reusable skills and writes them to disk. When the user starts another turn, the background review is gracefully canceled to yield execution.

## 7. The Multichannel Gateway, Scheduled Jobs, and Extension Ecosystem

### 7.1 The Multichannel Gateway and Streaming Response Edits

- **21 pluggable messaging platforms**: The abstract base class [`gateway/platforms/base.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/platforms/base.py#L51-L110) provides shared handling for message chunking, media detection, ffmpeg voice transcoding, automatic TTS, and delivery tracking. All 21 platform adapters—including Telegram, Discord, Slack, WhatsApp, Signal, Email, Matrix, Teams, and LINE—live as plugins under `plugins/platforms/`.
- **Session mapping and busy-session handling** ([`gateway/session.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/session.py#L70-L120), `gateway/run_busy.py`): `SessionSource` encapsulates the platform, conversation, thread, workspace, and target Profile. Incoming text uses a default `0.35s` debounce window, capped at `1.0s`. Busy sessions support three input policies: `queue` waits for the current turn, `steer` injects corrective instructions into the running turn, and `interrupt` forcibly interrupts it.
- **Streaming edits and native draft updates** ([`gateway/stream_consumer.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/stream_consumer.py#L1-L120)): `GatewayStreamConsumer` bridges synchronous model streaming callbacks and asynchronous platform delivery tasks. It supports throttled message edits (`edit`) or native streaming drafts (`draft`), automatically closes unfinished code fences, filters thinking tags, redacts sensitive outbound information, and falls back after three consecutive platform rate-limit responses.

### 7.2 Subagent Delegation, Cron, and the Plugin/MCP Ecosystem

- **Subagent delegation (`delegate_task`)** ([`tools/delegate_task_tool.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/delegate_task_tool.py#L1-L140)): Splits complex tasks among isolated subagents to address three needs: **parallel execution** (researching several repositories or pages at once), **context isolation** (keeping noisy exploration inside subagents and returning only concise findings to avoid exhausting the parent's context), and **reduced permissions** (constrained by maximum concurrency and nesting depth, with memory, user questions, and scheduled jobs disabled by default). Interactive sessions default to asynchronous background execution, with results injected between parent-agent turns; one-off tasks wait synchronously for results.
- **Cron scheduler** ([`cron/scheduler.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/cron/scheduler.py#L1-L140)): Jobs are stored per Profile in `~/.hermes/cron/jobs.json`. A background thread polls every 60 seconds, using the cross-process file lock `~/.hermes/cron/.tick.lock` to ensure only one scheduler executes jobs at a time. Supports fixed model routes that do not use the global fallback chain, plus alerts after consecutive failures.
- **Four-tier plugin system and MCP integration** ([`hermes_cli/plugins.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/plugins.py#L1-L100), [`tools/mcp/manager.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/mcp/manager.py#L1-L100)): Plugins load in four tiers: built-in → user directory → project directory (requires explicit opt-in) → pip entry points. They can register tools, hooks, slash commands, prompt blocks, and various providers. The **Model Context Protocol (MCP)** acts as a standard interface for agent integrations: an external system—a database, GitHub, monitoring service, document system, or browser—can expose a standard MCP Server for Hermes to connect to without requiring a separate adapter plugin for each framework. `MCPManager` isolates connection pools and credential scopes by Profile and supports concurrent discovery, exponential-backoff cooldowns, and circuit breakers. BM25 deferred discovery keeps large remote tool collections from overwhelming the context window.

## 8. Security and Permissions

Hermes enforces constraints at four boundaries: command execution, content input, credential output, and channel access:

1. **Layered command approval and Guardian LLM** ([`approval/gate.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/approval/gate.py#L1-L140), [`approval/smart.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/approval/smart.py#L1-L100)):
   - Approval proceeds in this order: non-bypassable Hardline blocking of dangerous commands → user `approvals.deny` rules → permanent/session allowlists → Guardian LLM review → interactive human confirmation.
   - Before submitting a command to Guardian LLM, a quote-aware lexer strips shell comments to prevent jailbreak instructions hidden in `# 注释`, and XML tags delimit the command text. Consecutive denials trigger a circuit breaker and hard stop at a configurable threshold (default: three).
   - `HERMES_YOLO_MODE` is frozen at module import time so executed commands cannot bypass approval by changing environment variables at runtime.
2. **Prompt-injection scanning** ([`approval/threat_patterns.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/approval/threat_patterns.py#L1-L100)): Scans for jailbreaks, hidden text, and instruction hijacking across three scope levels. Uses 64KB chunks with a 4KB overlap and bounded quantifiers to prevent regular-expression backtracking denial of service.
3. **End-to-end credential redaction** ([`agent/redact.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/redact.py#L1-L120)): The redaction switch is frozen at import time. Coverage includes common provider keys, sensitive URL parameters, database connection strings, authentication headers, private keys, and browser credential stores. Redaction is mandatory and cannot be disabled for data sent to chat platforms or external memory plugins.
4. **Channel allowlists and DM pairing** ([`gateway/authz_mixin.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/authz_mixin.py#L1-L120), [`gateway/pairing.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/pairing.py#L1-L100)): Platform allowlists are loaded separately for each Profile, with guards against bot reply loops. Unknown direct-message users require approval through an eight-character, single-use pairing code drawn from an unambiguous character set. Codes expire after one hour; each platform allows at most three pending requests; five failed attempts cause a one-hour lockout. Files use `0600` permissions, and pairing codes are never logged.

## 9. A Guided Map of the Core Source

Read the Hermes source layer by layer along the following path:

| Subsystem | Entry Files | What to Examine |
| :--- | :--- | :--- |
| Entry points and configuration | [`hermes_cli/main.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/main.py), [`hermes_constants.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_constants.py), [`hermes_cli/config.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/config.py) | CLI/TUI routing, `ContextVar` Profile isolation, `.env` write protection |
| Persistence | [`persistence/sqlite/_schema_ddl.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/persistence/sqlite/_schema_ddl.py) | WAL database schema, session lineage, dual FTS5 indexes, and multiprocess coordination tables |
| Core engine | [`run_agent.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/run_agent.py), [`agent/conversation_loop.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/conversation_loop.py), [`agent/system_prompt.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/system_prompt.py) | Composition through 14 mixins, phase-based main loop, three-layer frozen prompt |
| Protocols and optimization | [`hermes_cli/runtime_provider.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/runtime_provider.py), [`agent/prompt_caching.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/prompt_caching.py), [`agent/context_compressor.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/context_compressor.py) | Five protocol adapters, four cache breakpoints with adaptive 5m/1h TTLs, context compression |
| Tools and sandboxes | [`tools/registry.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/registry.py), [`terminal_backends/environment.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/terminal_backends/environment.py), [`terminal_backends/backends.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/terminal_backends/backends.py) | Toolset filtering, BM25 deferred discovery, eight terminal backend types |
| Memory and self-improvement | [`tools/memory_tool.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/memory_tool.py), [`tools/session_search_tool.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/session_search_tool.py), [`tools/skills_tool.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/skills_tool.py), [`agent/background_review.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/background_review.py) | Long-term memory, cross-session retrieval without LLM calls, progressive skill disclosure, background review |
| Channels and extensions | [`gateway/run.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/run.py), [`gateway/stream_consumer.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/stream_consumer.py), [`hermes_cli/plugins.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/plugins.py), [`tools/mcp/manager.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/mcp/manager.py) | 128-slot LRU Gateway cache, progressive streaming edits, four-tier plugins, MCP circuit breakers |
| Security and approvals | [`approval/gate.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/approval/gate.py), [`approval/smart.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/approval/smart.py), [`agent/redact.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/redact.py), [`gateway/pairing.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/pairing.py) | Guardian LLM approval, import-time frozen switches, outbound redaction, pairing codes |
