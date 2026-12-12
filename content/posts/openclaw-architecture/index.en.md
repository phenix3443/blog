---
title: OpenClaw Architecture and Runtime Internals
description: A source-level walkthrough of OpenClaw v2026.11.10, covering its single-port Gateway topology, nine-tier routing and concurrency queues, core agent loop, hybrid memory retrieval, Plugin SDK, and layered security model.
slug: openclaw-architecture
date: 2026-12-11T11:30:00+08:00
draft: false
comment: true
toc: true
reward: true
math: false
series: []
categories: ["Artificial Intelligence"]
tags: ["openclaw", "ai-agent", "architecture"]
images: []
disclaimer:
  type: ai-translated
translation_source_sha256: d4cbfbd6827d88639df5189b0adab17b5c38bd3df167eaa90c758d5b515c968e
---

OpenClaw is a multichannel agent runtime built around a persistent Gateway process. Based on the source code for OpenClaw `v2026.11.10` (commit `6ea542fd9`), this article examines its architecture and runtime behavior, from process topology, message routing, and concurrency queues to the agent execution loop, memory retrieval, plugin extensions, and security model.

<!--more-->

## 1. Purpose and Overall Architecture

OpenClaw's central design choice is to funnel every external entry point—chat platforms, command-line tools, the Web control panel, mobile apps, and remote device nodes—through a single Gateway process. The Gateway handles authentication, message routing, concurrency queues, state persistence, plugin management, and agent scheduling.

The codebase is a pnpm workspace written primarily in TypeScript (ESM). It runs on Node.js (requiring `>=24.16.0 <25 || >=26.1.0` and relying on the built-in `node:sqlite`; Bun `>=1.4` is also supported when it provides `node:sqlite`), with Rust node components and native apps for multiple platforms:

| Directory | Purpose | Representative Components |
| :--- | :--- | :--- |
| `src/` | Core implementation of the main package | Gateway, configuration and hot reload, routing, concurrency queues, embedded agent scheduler, Cron, security, and sandboxing |
| `packages/*` | Internal libraries | `@openclaw/agent-core` (execution loop), `@openclaw/ai` (streaming adapters for multiple models), `@openclaw/gateway-protocol` (communication protocol), `@openclaw/gateway-client`, `@openclaw/plugin-sdk`, `@openclaw/memory-host-sdk` |
| `extensions/*` | Extension plugins | Messaging channels, model providers, memory engines (`memory-core`, `memory-lancedb`, `memory-wiki`, `active-memory`), browser and canvas capabilities |
| `ui/` | Web control panel | SolidJS 2.0 + Vite 8 + CodeMirror 6 + `ghostty-web` + noVNC |
| `apps/` | Cross-platform clients | Native host apps for macOS, iOS, Android, and Linux |
| `crates/` | Rust nodes and clients | `openclaw-gateway-client`, `openclaw-node-host`, `openclaw-iroh-node` |

```mermaid
flowchart TB
    subgraph Clients["External Clients, Channels, and Remote Execution"]
        IM["Messaging Channel Plugins\nTelegram / Discord / Slack / Feishu, etc."]
        CLI["CLI"]
        WebUI["Web Control Panel\nSolidJS"]
        Mobile["Desktop and Mobile Apps\nmacOS / iOS / Android"]
        Node["Remote Device Nodes\nNode Host (Single Commands / Desktop / Local MCP)"]
        Worker["Remote Worker (src/worker)\nIsolated Execution of Full Sessions and Workspaces"]
    end

    subgraph GW["Gateway Process (Single Port 18789)"]
        Transport["HTTP / WebSocket Transport\nAuthentication / Rate Limits / Frame Protocol"]
        Router["Routing Engine\n9-Tier Binding → agentId + sessionKey"]
        Queue["Command Lane Concurrency Queues\nPer-Session Serialization + Global Capacity Groups"]
        Runner["Embedded Agent Runner (Orchestration Layer)\nPrompt Assembly / History Loading / Model Fallback / Persistence"]
        Core["@openclaw/agent-core (Generic Loop Library)\nInference and Concurrent Tool Loop / Steering / Loop Protection"]
        Async["Async Scheduling\nCron / Proactive Checks / Subagent"]
        PluginHost["Plugin SDK Host\nTools / Channels / Hooks / RPC Extensions"]
    end

    subgraph Storage["State and Local Execution Infrastructure"]
        Config["openclaw.json\nJSON5 / Zod Validation / Hot Reload"]
        StateDB["Dual-Backend State Store\nSQLite / PostgreSQL"]
        Memory["Memory Engine\nVectors + BM25 + Temporal Decay + MMR"]
        Sandbox["Local and Container Execution\nHost / Docker / Podman Sandbox"]
    end

    IM & CLI & WebUI & Mobile & Node --> Transport
    Worker <-->|"Reverse WS + Admission Handshake"| Transport
    Transport --> Router --> Queue --> Runner
    Runner -->|"Pass Messages, Tools, and Model Functions"| Core
    Async --> Queue
    PluginHost -.Extension Registration.-> Transport & Router & Runner & Memory
    Runner --> Config & StateDB & Memory
    Core -->|"Local/Sandbox Tool Calls"| Sandbox
    Core -->|"node.invoke"| Node
```

## 2. Startup Sequence and Gateway Runtime Topology

### 2.1 CLI Startup and Fast Paths

When you run `openclaw`, the process passes through two lightweight bootstrap layers. This avoids loading the full runtime dependency tree just to display version or help information:

1. **Thin launcher** [`openclaw.mjs`](https://github.com/openclaw/openclaw/blob/v2026.11.10/openclaw.mjs#L33-L159): monitors the parent process, checks `node:sqlite` support and the Node version, handles restarts for the V8 compile cache, then loads the build output at `dist/entry.js`.
2. **Main entry point** [`src/entry.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/entry.ts#L133-L399): sets the process's database role, checks update admission, and parses `--profile` / `--container` / `--dev`. Requests for `--version` or root-level help use precomputed fast paths; other commands lazily load [`src/cli/run-main.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/cli/run-main.ts) for Commander dispatch.

### 2.2 Gateway Assembly and Resource Isolation

Gateway startup is coordinated by [`src/gateway/server.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/server.ts#L73-L287) and [`src/gateway/server-start.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/server-start.ts#L20-L156), with several safeguards:

- **Single-instance ownership lock**: `acquireGatewayLock` acquires exclusive ownership of the state directory and port. Losing the lock immediately triggers graceful shutdown or a recovery callback, preventing multiple Gateway instances from corrupting the state store through concurrent writes.
- **Dual database backends and read-only workers**: both SQLite and PostgreSQL are supported ([`src/state/openclaw-state-db.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/state/openclaw-state-db.ts#L1-L120)). The two engines let the same codebase serve two deployment models:
  - **SQLite (default, using Node's built-in `node:sqlite`)**: intended for personal use and single-server VPS deployments, with no external dependencies and no setup required. To keep local file locking from interfering with concurrent reads, the Gateway creates a dedicated read-only Worker scope (`createSqliteReadOnlyWorkerScope`) in SQLite mode, separating read queries from write transactions on the main thread.
  - **PostgreSQL (optional)**: intended for cloud hosting, multiuser and team workflows (such as `user_profiles`, `workboard`, and `team-reports`), and coordination across remote Workers (such as `worker_session_placements` and `worker_transcript_commits`). It addresses SQLite's lack of cross-node state sharing, limited write concurrency, and absence of managed high availability.
- **Linux Spawn Broker**: on Linux, startup initializes cgroups and launches a separate `startGatewaySpawnBroker`. This lightweight process spawns tool subprocesses, avoiding the page-table copying overhead of calling `fork` directly from a large Node process.
- **Post-readiness delay**: after the HTTP/WS server binds, startup waits `500ms` (`POST_READY_WORK_START_DELAY_MS`) before releasing background checks and scheduled jobs, giving initial UI connections and health probes priority.

### 2.3 Single-Port Multiplexing and a Strongly Typed RPC Protocol

By default, the Gateway serves both HTTP and WebSocket traffic on a single port (`18789`):

- **HTTP dispatch pipeline** ([`src/gateway/server-http-request.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/server-http-request.ts#L111-L180)): handles probes, the SolidJS Web control panel, Canvas documents, OpenAI / OpenResponses-compatible endpoints, `/tools/invoke`, file and artifact transfers, device-pairing routes, Webhooks, and plugin-defined HTTP routes in sequence.
- **WebSocket connections and frame protocol** ([`src/gateway/server/ws-connection.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/server/ws-connection.ts#L45-L180), [`packages/gateway-protocol/src/schema/frames.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/packages/gateway-protocol/src/schema/frames.ts#L34-L227)):
  - Unauthenticated connections have separate quotas and frame-size limits. After authentication, connections are classified as regular Gateway connections or Worker connections, and heartbeat keepalives begin.
  - During the handshake, the client submits `ConnectParams` (protocol version, client metadata, `role`, permission `scopes`, declared capabilities, Ed25519 device signature, and credentials). The server returns `HelloOk` (available methods and events, an initial state snapshot, and rate-limit and attachment policies).
  - All runtime communication uses three strongly typed frames: `req` (requests, with `id`, `method`, `params`, and `traceparent`), `res` (responses, with `ok` and either `payload` or `error`), and `event` (server-pushed events, with sequence number `seq` and `stateVersion`).
- **Shared RPC invocation wrapper** ([`src/gateway/server-methods.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/server-methods.ts#L89-L160)): all RPC methods, both core and plugin-defined, run through a common request pipeline. It centralizes write rate limits, authorization checks, session-mutation commit guards, and plugin request-scope injection.

The CLI, Web control panel, desktop/mobile clients, and remote Node devices all connect through this protocol. Their operational boundaries are defined by `role` (such as `operator` or `node`) and `scopes`.

## 3. Configuration Management and Tiered Hot Reload

OpenClaw's main configuration file is `openclaw.json`, with reads and writes centralized in [`src/config/io.factory.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/config/io.factory.ts#L35-L171). It provides:

- **JSON5 and modular composition**: supports comments, trailing commas, `$include` files (restricted to the configuration directory by default, with additional roots configurable through `OPENCLAW_INCLUDE_ROOTS`), and environment-variable interpolation.
- **Domain-specific schema validation**: uses Zod 4 to define separate validation rules for agents, channels, the Gateway, sandboxing, memory retrieval, and individual plugins.
- **Write locks and recovery snapshots**: file locks serialize writes. Valid configurations are automatically promoted to `openclaw.json.last-good`, after checking that secret values have not been replaced with redaction placeholders. If the main configuration is corrupted, startup can restore it from `.last-good`. All automatic writebacks are disabled in `OPENCLAW_NIX_MODE=1` or read-only mode.

Runtime configuration changes are handled by [`src/gateway/config-reload.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/config-reload.ts#L89-L210) and [`src/gateway/config-reload-plan.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/config-reload-plan.ts#L13-L140). Here, hot reload means **watching `openclaw.json`, including `$include` files and in-process RPC writes, and applying new configuration without restarting the entire Gateway process**. The pipeline has four steps:

1. **Watch and debounce**: external file changes are debounced (default `300ms`), while in-process RPC changes trigger immediately at `0ms`. A content hash (`rawHash`) filters out events that do not change the configuration.
2. **Read and validate**: the new configuration is loaded and validated against the Zod schemas. If a file is only partially written or malformed, the update is rejected and the current runtime configuration remains in effect.
3. **Diff paths and plan the reload**: `diffConfigPaths` identifies changed field paths, and `buildGatewayReloadPlan` classifies them into three actions:
   - **No action (`noop`)**: the change takes effect when a run reads the latest configuration snapshot, as with changes to the default model or prompt policy.
   - **Partial hot update (`hot`)**: only affected subsystems are rebuilt. Examples include reloading Hooks, restarting Cron, restarting channel adapters by channel or even **individual account**, reloading specific plugins, refreshing the Skills list, or releasing MCP runtimes.
   - **Full process restart (`restart`)**: changes to settings that cannot be hot-swapped, such as the listening port or core infrastructure, schedule an orderly Gateway restart through plugin lifecycle leases.
4. **Lifecycle generations prevent mixed state**: each run captures its configuration snapshot and `lifecycleGeneration` when it starts. Hot reload affects newly started runs without changing configuration underneath runs already in progress.

## 4. Message Flow: Channels, Nine-Tier Routing, and Concurrency Queues

All external messaging platforms—Telegram, Discord, Slack, WhatsApp, Feishu, Matrix, iMessage, MS Teams, and others—implement the [`ChannelPlugin`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/channels/plugins/types.plugin.ts#L69-L133) contract. It separates account configuration, pairing, security policies, group and mention rules, streaming output, threads, directories, and approvals into more than 20 orthogonal interfaces.

An inbound message passes through **route resolution → concurrency queue → agent execution → ordered foreground reply**:

```mermaid
sequenceDiagram
    participant User as External User / Channel Plugin
    participant Route as Routing Engine resolveAgentRoute
    participant Lane as Command Lane Concurrency Queue
    participant Runner as Embedded Agent Runner
    participant AgentCore as @openclaw/agent-core
    participant LLM as Model Provider (@openclaw/ai)
    participant Tool as Tool / Sandbox / Node

    User->>Route: Inbound message (channel, accountId, peer, guild/team)
    Route-->>Lane: 9-tier binding match → agentId + sessionKey
    Lane->>Lane: Enter per-session serial queue + global capacity group
    Lane->>Runner: Acquire execution slot, admit session and model
    Runner->>Runner: Assemble System Prompt (with cache boundaries and Workspace files)
    Runner->>AgentCore: Start runAgentLoop
    loop Tool-call loop (until text-only reply or abort)
        AgentCore->>LLM: Streaming request (with model-chain fallback and credential rotation)
        LLM-->>AgentCore: Streaming text / reasoning / tool_calls
        AgentCore-->>User: Stream chunks via EmbeddedBlockChunker
        opt Includes tool_calls
            AgentCore->>Tool: Policy filtering + approval checks + concurrent tool execution
            Tool-->>AgentCore: Feed back tool results (with repeat-call and taint checks)
        end
    end
    AgentCore-->>Runner: End run, persist session transcript
    Runner-->>User: Deliver final reply in strict order via foregroundReplyLeases
```

### 4.1 Nine-Tier Routing Priority and Session Keys

[`resolveAgentRoute`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/routing/resolve-route.ts#L474-L608) builds a multibucket routing index in a `WeakMap` for each configuration. It selects an agent in this strict order:

1. `binding.peer`: exact match for the conversation peer (`kind:id`)
2. `binding.peer.parent`: fallback from a thread or child conversation to its parent
3. `binding.peer.wildcard`: wildcard match using `kind:*`
4. `binding.guild+roles`: combination of server and member roles (as in Discord)
5. `binding.guild`: server-level match
6. `binding.team`: workspace-level match (as in Slack / Teams)
7. `binding.account`: channel-account-level match
8. `binding.channel`: channel-wide match
9. `default`: default agent, with explicit instructions for fixing bindings if none is configured

Once `agentId` is selected, [`src/routing/session-key.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/routing/session-key.ts#L91-L160) generates a normalized `sessionKey` in the form `agent:<agentId>:<rest>`, mapping different direct-message scopes, group scopes, or identity mappings to separate persistent sessions.

### 4.2 Two-Level Command Lane Queues and Single-Process Concurrency

The Gateway core runs in a **single Node.js process**, delegating only SQLite reads to a read-only Worker and Linux command spawning to a lightweight Spawn Broker process. Three distinctions are essential to understanding its concurrency model:

- **Queues are organized by session (`sessionKey`), rather than by platform**: a Telegram Bot or Discord server can have dozens of simultaneous direct and group conversations. Each conversation has its own `sessionKey` queue and does not block the others.
- **Multiple instances advance concurrently within one process's event loop**: from the start of inference through tool calls, the final streamed reply, and persistence, an unfinished execution is an **active run**. Each call to [`runEmbeddedAgent`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/embedded-agent-runner/run-orchestrator.ts#L107-L180) creates an independent, lightweight asynchronous execution context with its own `runId`, `AgentContext`, `AbortSignal`, and streaming connection. Agents spend most of their time waiting for network I/O (model output) and external subprocess I/O (terminal commands and tools). While one session waits for model tokens, Node.js's single-threaded event loop can advance tool calls and message delivery for other sessions. Remote model inference and OS-level tool subprocesses execute in parallel on remote servers and multiple CPU cores.
- **Two concurrency gates apply**: runs within the same `sessionKey` are strictly serialized (`maxConcurrent = 1`), while runs across sessions are subject to global lane limits.

Concurrency here means **scheduling and isolating multiple asynchronous agent runs progressing within a single Gateway process**. The lane mechanism in [`src/process/command-queue.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/process/command-queue.ts#L107-L180), [`src/process/lanes.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/process/lanes.ts#L2-L43), and [`src/gateway/server-lanes.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/server-lanes.ts#L20-L87) addresses four common scenarios:

1. **Preventing races within a session through serialization**: each session gets its own `maxConcurrent = 1` queue, which is reclaimed when idle. If a user sends several messages in succession, or several group members mention the bot at once, runs for that session execute strictly in sequence. This prevents simultaneous transcript reads and writes from corrupting the conversation context. The dispatch layer ([`src/auto-reply/dispatch.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/auto-reply/dispatch.ts#L103-L140)) also uses `foregroundReplyLeases` to deliver replies in FIFO order, while exempting read-only commands such as `/status` so they remain responsive during long inference runs.
2. **Separating foreground and background workloads so background jobs cannot starve user conversations**: user interactions use `main`, scheduled jobs use `cron`, Webhooks use `hook-dispatch`, background maintenance uses `background`, and restart recovery uses `restart-recovery`. A burst of scheduled jobs therefore cannot consume `main` interaction slots. In addition, `cron-nested` and `hook-dispatch` share a capacity group named `cron-hooks`, with at least one slot reserved for `hook-dispatch` so scheduled jobs cannot starve external event callbacks.
3. **Avoiding deadlocks from nested waits**: a run holding a slot may need to wait synchronously for another internal run—for example, a Cron job launching a subworkflow, a parent session waiting for a subagent, or a main run waiting for active memory retrieval. Queuing that child task in the same full lane would deadlock. OpenClaw therefore provides dedicated inner lanes: internal calls from `cron` move automatically to `cron-nested`, subagents use dynamic `subagent:<parent>` lanes associated with their parent sessions, memory retrieval uses `active-memory`, and cross-session sends use `nested`.
4. **Draining for graceful shutdown and hot reload**: before restarting, the Gateway calls `markGatewayRestartDraining` to stop admitting new tasks. New requests receive `GatewayDrainingError`, while runs already executing in each lane are allowed to finish.

## 5. The Core Agent Execution Engine

OpenClaw defaults to an **embedded agent runtime**: its inference loop, context management, and tool dispatch run directly inside the Gateway process, without launching a separate agent process. An **outer application orchestrator** calls an **inner generic loop library**:

| Layer | Source Location | Responsibilities |
| :--- | :--- | :--- |
| **Outer orchestration: `Embedded Agent Runner`** | `src/agents/embedded-agent-runner/` | Understands OpenClaw's application context: reads `openclaw.json` and database history, assembles system prompts with `AGENTS.md`/`SOUL.md`/Skills, filters tools by policy, handles context compaction and model/credential fallback, streams reply chunks to channels, and persists results |
| **Inner generic loop: `@openclaw/agent-core`** | `packages/agent-core/` (with `packages/ai/`) | Has no dependencies on channels, configuration, or databases; accepts only messages, tools, and a model-call function, then executes the streaming inference → concurrent tool execution → steering/repeat-call checks → result feedback loop |

In practical terms, `Embedded Agent Runner` **prepares the full context for a run, retries with another model on failure, and persists the result**. `@openclaw/agent-core` **executes the model inference and tool-call loop within a single attempt**.

OpenClaw also supports two **non-embedded runtimes running in external processes**:

- **CLI backend runner** ([`src/agents/cli-runner/execute.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/cli-runner/execute.ts#L1-L90)): when the model backend is configured as an external command-line agent, such as Claude CLI, [`runEmbeddedAgent`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/embedded-agent-runner/run-orchestrator.ts#L254) routes execution through `runEmbeddedAgentViaCliBackendIfEligible`. An external CLI subprocess handles the entire inference and tool-call run; the Gateway passes in the prompt, receives streaming output, and records usage.
- **ACP external agents** (`src/agents/acp-spawn.ts`): launches and drives independent agent processes through the Agent Client Protocol (ACP).

### 5.1 System Prompt Assembly and Prefix Cache Optimization

[`src/agents/system-prompt.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/system-prompt.ts#L1-L160) assembles runtime information, the tool list, memory guidance, the Skills directory, subagent instructions, channel reply conventions, and approval policies. It inserts a **prompt cache boundary** (`SYSTEM_PROMPT_CACHE_BOUNDARY`) between stable and dynamic sections, working with a 64-entry LRU prefix cache to improve cache hit rates at upstream model providers.

[`src/agents/workspace-bootstrap-policy.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/workspace-bootstrap-policy.ts#L11-L37) injects workspace bootstrap files in a fixed order: `AGENTS.md` → `SOUL.md` → `IDENTITY.md` → `USER.md` → `BOOTSTRAP.md` (automatically excluded after initial setup) → `MEMORY.md`. Three injection modes are supported: `always`, `continuation-skip`, and `never`. In `continuation-skip` mode, the runtime checks for a complete injection marker in the active transcript branch and skips duplicate injection on subsequent turns to save context space.

### 5.2 Inference Loop, Concurrent Tool Execution, and Guardrails

The underlying [`runAgentLoop`](https://github.com/openclaw/openclaw/blob/v2026.11.10/packages/agent-core/src/agent-loop.ts#L86-L180) drives the full cycle of streaming generation → concurrent tool execution → result feedback → further inference, with four built-in mechanisms:

- **Concurrent tool batches**: when a model response contains multiple `tool_calls`, `launchParallelToolCalls` and `drainToolCallGroup` prepare and execute them concurrently, then combine their success and failure results.
- **Steering**: each checkpoint (`getSteeringAtCheckpoint`) retrieves newly injected external instructions, allowing a long, multistep task to change direction without waiting for the entire run to finish.
- **Repeat-call loop guard**: `tool-repeat-guard.ts` detects repeated calls to the same tool with identical arguments and injects a stop signal when the limit is exceeded.
- **Turn taint tracking and resumable interruptions**: `turn-taint.ts` tracks contamination from untrusted external tool output. If a run is canceled, the runtime writes a standardized abort message so later turns can safely continue from the transcript.

### 5.3 Format-Aware Streaming Chunks

Messaging platforms generally limit message length. Splitting output at a fixed character count can break Markdown code blocks or tables. [`EmbeddedBlockChunker`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/embedded-agent-block-chunker.ts#L23-L120) prefers paragraph, newline, and sentence boundaries when splitting streamed output. It also scans code fences (`scanFenceSpans`) and table regions (`findTableSpans`): when a split crosses these structures, it closes the fence at the end of the preceding chunk and reopens it in the next, or repeats the table header.

### 5.4 Context Compaction and Model Failover

- **Pluggable context engines and summary-based compaction**: [`src/context-engine/types.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/context-engine/types.ts#L5-L100) defines lifecycle hooks such as `bootstrap`, `assemble-before-prompt`, `after-turn`, `maintain`, and `compact`. When context overflows or compaction is triggered, [`summarizeCompactionHistory`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/compaction.ts#L75-L140) generates a summary in a single pass within a strict token budget. It strips verbose `toolResult.details` and runtime metadata while instructing the model to preserve UUIDs, hashes, IP addresses, file paths, and other critical identifiers verbatim.
- **Model-chain fallback and credential rotation**: [`runWithModelFallback`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/model-fallback-runner.ts#L139-L160) retries across a chain of candidate models and authentication profiles. It includes cooldown management, transient probe slots, and **sticky fallback after rate limiting**: when the primary model hits a rate limit, subsequent runs temporarily stay on the fallback model, avoiding frequent switches that disrupt prefix caching. If all candidates are exhausted, the session is suspended rather than losing its state.

## 6. Memory and Hybrid Retrieval

OpenClaw exposes memory through a host extension slot (`src/memory-host-sdk`). The default implementation is the `extensions/memory-core` plugin, which can be replaced or combined with `memory-lancedb`, `memory-wiki`, and `active-memory`:

- **Dual-backend indexing and incremental updates**: supports both SQLite (FTS5 full-text search + KNN vector search) and PostgreSQL, along with multiple embedding providers and local models. Vector caching and file watching (`file-watcher.ts`) enable automatic incremental index updates.
- **Four-stage hybrid ranking** ([`extensions/memory-core/src/memory/hybrid.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/extensions/memory-core/src/memory/hybrid.ts#L66-L120)):
  1. Blend vector similarity with BM25 keyword scores after inverse-saturation scaling.
  2. Apply **temporal decay** to give recent records more weight.
  3. Apply an **active-project boost** to prioritize memories relevant to the current project.
  4. Perform **Maximal Marginal Relevance (MMR) reranking** to remove semantically redundant passages.
- **Background memory consolidation (Dreaming)**: scheduled Cron jobs (`extensions/memory-core/src/dreaming*.ts`) periodically deduplicate and distill conversation fragments in the background, then write them to long-term memory files.

## 7. Extensions: Plugin SDK, Skills, and Two Hook Layers

Most of OpenClaw's application capabilities are built on its plugin system:

- **Plugin SDK (60+ extension points)**: [`buildPluginApi`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/plugins/api-builder.ts#L14-L153) exposes a shared registration API for tools and result middleware, channels, interaction handlers, Gateway RPC and HTTP routes, control-panel tabs, model/embedding/speech/multimodal providers, context engines, compactors, memory capabilities, CLI subcommands, background services, remote node commands, and security audit collectors. During cold-start metadata scanning, a Proxy blocks access to runtime objects so plugins cannot accidentally trigger side effects.
- **Multiroot Skills discovery and priority-based pruning**: `src/skills/loading/` scans built-in, plugin, user, and workspace directories in layers. It deduplicates skills by priority, reports conflicts, and trims the result to a character budget before injecting it into the system prompt.
- **Two-layer Hook event system**:
  - **Internal event bus** ([`src/hooks/internal-hook-types.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/hooks/internal-hook-types.ts#L1-L55)): covers 15 core lifecycle events across five categories: `command`, `session`, `agent`, `gateway`, and `message`.
  - **Strongly typed plugin hooks** ([`src/plugins/hooks.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/plugins/hooks.ts#L1-L120)): includes observation hooks (with independent timeouts), mutation hooks (such as `before_prompt_build`, `before_tool_call`, and `tool_result_persist`, using isolated clones and allowlist-intersection merging), and takeover hooks (such as `inbound_claim`).

## 8. Async Scheduling, Multiagent Execution, and Remote Nodes

- **Cron and default proactive checks**: [`CronService`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/cron/service.ts#L32-L120) uses `croner` to manage scheduled and event-driven jobs. During hot reload, a handoff mechanism stops new dispatches and waits for in-flight jobs to finish. The system automatically creates a default proactive check for the main agent ([`src/cron/default-proactive-job.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/cron/default-proactive-job.ts#L23-L72)). By default, it runs every 30 minutes only when idle, skips execution if the checklist is empty, and emits `NO_REPLY` when there is nothing to report.
- **Subagent and Swarm spawning**: [`spawnSubagentDirect`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/subagents/spawn/subagent-spawn.ts#L73-L130) checks nesting-depth limits, computes the intersection of delegated tool policies, acquires a Swarm concurrency slot, creates an isolated session or binds a thread, and queues execution in a `subagent:` lane. It also supports spawning external agents through ACP. On completion, `subagent-announce` extracts the results, replies directly, or wakes the parent session.
- **Remote device nodes (Node Host)**: remote endpoints (macOS/Linux/mobile devices or Rust `openclaw-node-host`) connect to the Gateway with `role: "node"` to **execute individual remote tools or device commands on demand**. After an agent calls `node.invoke`, the node-side [`src/node-host/invoke.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/node-host/invoke.ts#L1-L120) sanitizes host environment variables and binds a normalized working directory. It then dispatches to local command execution (subject to local approval), local MCP tools, filesystem operations, desktop-stream control, or plugin-defined node commands.
- **Remote Workers (`src/worker/`, separating control and execution planes)**: when a deployment needs to move **an entire session's execution environment and workspace** out of the central Gateway process—for cloud deployments across multiple nodes or stronger execution isolation—an independent Worker process initiates a reverse WebSocket connection to the Gateway ([`src/worker/worker-connection-admission.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/worker/worker-connection-admission.ts#L56-L100), [`src/worker/worker-command.runtime.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/worker/worker-command.runtime.ts#L55-L100)). The handshake checks `environmentId`, `sessionId`, and the split-brain prevention epoch `ownerEpoch`. The Gateway serves as the control plane, using PostgreSQL to maintain session placements (`worker_session_placements`), authoritative transcript commits (`worker_transcript_commits`), and tool authorization. The Worker serves as the execution plane, hosting the workspace, local MCP, browser, and process-tree cleanup on the target machine. In practical terms, **Node Host lets the Gateway invoke individual remote device commands; Workers distribute complete session execution environments to remote nodes**.

## 9. Security and Permissions

OpenClaw uses defense in depth, with one central rule: **additional policies may only restrict permissions, never expand them**:

1. **Multiple Gateway authentication modes** ([`src/gateway/auth.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/auth.ts#L51-L160)): supports tokens, passwords, Ed25519 device-signed tokens, bootstrap tokens, bidirectional Tailscale verification, trusted reverse proxies, and remote ingress tunnels. Built-in protections include constant-time secret comparison, weak-password rejection, rate limits by IP/principal, browser Origin validation, and method-level authorization through `role + scopes`.
2. **Pairing for unknown direct-message senders (DM Pairing)** ([`src/pairing/pairing-store.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/pairing/pairing-store.ts#L1-L80)): unauthorized DM senders trigger pairing approval by default, with expiration and a cap on pending requests. Approved allowlists are persisted centrally, and individual records must never contain the wildcard `*`.
3. **Tool-policy intersection** ([`src/agents/tool-policy.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/tool-policy.ts#L26-L130)): supports preset profiles, tool-group expansion, normalization of legacy aliases, and plugin-namespace ownership checks. When multiple policy layers or plugin Hooks apply, their independent allowlists are intersected through `attachToolAllowlistIntersection`.
4. **Container sandboxing and command approval** ([`src/agents/sandbox/docker-backend.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/sandbox/docker-backend.ts#L57-L100), [`src/infra/exec-approvals.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/infra/exec-approvals.ts)): supports reusing persistent Docker/Podman containers by `scopeKey`, isolating the host with a minimal mount plan, and stripping sensitive credentials. Before executing host commands, it parses shell wrappers and command segments, then allows, blocks, or requests interactive approval according to the matrix of `security` (`deny` / `allowlist` / `full`) and `ask` (`off` / `on-miss` / `always`).

## 10. A Guide to the Core Source Code

To explore the implementation directly, follow this reading order:

| Subsystem | Entry Points | What to Look For |
| :--- | :--- | :--- |
| Startup and CLI | [`openclaw.mjs`](https://github.com/openclaw/openclaw/blob/v2026.11.10/openclaw.mjs), [`src/entry.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/entry.ts) | Runtime detection, profile parsing, fast paths |
| Gateway and protocol | [`src/gateway/server.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/server.ts), [`src/gateway/server-start.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/server-start.ts), [`packages/gateway-protocol/src/schema/frames.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/packages/gateway-protocol/src/schema/frames.ts) | Single-instance lock, Spawn Broker, strongly typed WS frame protocol |
| Configuration and state | [`src/config/io.factory.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/config/io.factory.ts), [`src/gateway/config-reload-plan.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/config-reload-plan.ts), [`src/state/openclaw-state-db.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/state/openclaw-state-db.ts) | JSON5, `.last-good` recovery, tiered hot reload, dual database backends |
| Channels and routing | [`src/channels/plugins/types.plugin.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/channels/plugins/types.plugin.ts), [`src/routing/resolve-route.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/routing/resolve-route.ts), [`src/process/command-queue.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/process/command-queue.ts) | Channel contract, nine-tier routing, Command Lane concurrency control |
| Agent engine | [`src/agents/embedded-agent-runner/run-orchestrator.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/embedded-agent-runner/run-orchestrator.ts), [`packages/agent-core/src/agent-loop.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/packages/agent-core/src/agent-loop.ts), [`src/agents/model-fallback-runner.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/model-fallback-runner.ts) | Inference loop, steering, streaming chunks, compaction, and model fallback |
| Memory and extensions | [`extensions/memory-core/src/memory/hybrid.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/extensions/memory-core/src/memory/hybrid.ts), [`src/plugins/api-builder.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/plugins/api-builder.ts), [`src/plugins/hooks.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/plugins/hooks.ts) | Hybrid retrieval and MMR reranking, Plugin SDK registration API, three Hook categories |
| Async execution and security | [`src/cron/service.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/cron/service.ts), [`src/agents/subagents/spawn/subagent-spawn.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/subagents/spawn/subagent-spawn.ts), [`src/gateway/auth.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/auth.ts), [`src/agents/tool-policy.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/tool-policy.ts) | Proactive checks, subagents and Swarm, authentication, and tool-policy intersection |
