---
title: OpenClaw 架构设计与运行原理
description: 基于 OpenClaw v2026.11.10 源码，深入解析其单端口 Gateway 运行时拓扑、9 级路由与并发队列、Agent 核心执行循环、混合检索记忆、Plugin SDK 扩展与多层安全模型。
slug: openclaw-architecture
date: 2026-12-11T11:30:00+08:00
draft: false
comment: true
toc: true
reward: true
math: false
series: []
categories: ["人工智能"]
tags: ["openclaw", "ai-agent", "architecture"]
images: []
---

OpenClaw 是一个以常驻网关（Gateway）为核心的多通道智能体运行时。本文基于 OpenClaw `v2026.11.10`（commit `6ea542fd9`）源码，从进程拓扑、消息路由、并发排队、Agent 执行循环、记忆检索、插件扩展到安全模型，完整拆解它的架构设计与运行原理。

<!--more-->

## 一、定位与整体架构

OpenClaw 的设计核心，是把所有外部入口（聊天软件、命令行工具、Web 控制面板、移动端应用、远程设备节点）统一收拢到同一个网关进程中，由网关负责身份认证、消息路由、并发排队、状态持久化、插件治理与智能体调度。

整个代码库是一个以 TypeScript（ESM）为主体的 pnpm 工作区，运行在 Node.js（要求 `>=24.16.0 <25 || >=26.1.0`，强依赖内置 `node:sqlite`；也兼容提供 `node:sqlite` 的 Bun `>=1.4`）上，并辅以 Rust 节点组件和原生多端应用：

| 目录 | 定位 | 代表性内容 |
| :--- | :--- | :--- |
| `src/` | 主包核心实现 | Gateway、配置与热重载、路由、并发队列、嵌入式 Agent 调度器、Cron、安全与沙箱 |
| `packages/*` | 内部基础库 | `@openclaw/agent-core`（执行循环）、`@openclaw/ai`（多模型流式适配）、`@openclaw/gateway-protocol`（通信协议）、`@openclaw/gateway-client`、`@openclaw/plugin-sdk`、`@openclaw/memory-host-sdk` |
| `extensions/*` | 扩展插件 | 即时通讯渠道、模型提供商、记忆引擎（`memory-core`、`memory-lancedb`、`memory-wiki`、`active-memory`）、浏览器与画布等能力 |
| `ui/` | Web 控制面板 | SolidJS 2.0 + Vite 8 + CodeMirror 6 + `ghostty-web` + noVNC |
| `apps/` | 多端客户端 | macOS、iOS、Android、Linux 原生宿主应用 |
| `crates/` | Rust 节点与客户端 | `openclaw-gateway-client`、`openclaw-node-host`、`openclaw-iroh-node` |

```mermaid
flowchart TB
    subgraph Clients["外部客户端与通道"]
        IM["即时通讯渠道插件\nTelegram / Discord / Slack / Feishu 等"]
        CLI["CLI 命令行"]
        WebUI["Web 控制面板\nSolidJS"]
        Mobile["桌面与移动应用\nmacOS / iOS / Android"]
        Node["远程设备节点\nNode Host"]
    end

    subgraph GW["Gateway 网关进程（单端口 18789）"]
        Transport["HTTP / WebSocket 传输层\n鉴权 / 限流 / 强类型帧协议"]
        Router["路由引擎\n9 级 Binding 匹配 → agentId + sessionKey"]
        Queue["并发队列 Command Lane\n按会话串行 + 全局容量组"]
        Runner["Embedded Agent Runner\n系统提示词 / 上下文引擎 / 模型回退"]
        Core["@openclaw/agent-core\n多轮推理 / 并发工具 / 转向 / 重复守卫"]
        Async["异步调度\nCron / 主动巡检 / Subagent / Swarm"]
        PluginHost["Plugin SDK 宿主\n工具 / 渠道 / 钩子 / HTTP 与 RPC 扩展"]
    end

    subgraph Storage["状态与执行底座"]
        Config["openclaw.json\nJSON5 / Zod 校验 / 热重载"]
        StateDB["双模状态库\nSQLite (node:sqlite) / PostgreSQL"]
        Memory["记忆引擎\n向量 + BM25 + 时间衰减 + MMR"]
        Sandbox["执行环境\n宿主机 / Docker / Podman / 远程 Node"]
    end

    IM & CLI & WebUI & Mobile & Node --> Transport
    Transport --> Router --> Queue --> Runner --> Core
    Async --> Queue
    PluginHost -.扩展注册.-> Transport & Router & Core & Memory
    Runner --> Config & StateDB & Memory
    Core --> Sandbox
    Core -->|"node.invoke"| Node
```

## 二、启动链路与 Gateway 运行时拓扑

### 2.1 CLI 启动与快速路径

执行 `openclaw` 时，进程先经过两层轻量引导，避免在查看版本或帮助信息时加载庞大的运行时依赖树：

1. **薄启动器** [`openclaw.mjs`](https://github.com/openclaw/openclaw/blob/v2026.11.10/openclaw.mjs#L33-L159)：监听父进程存活、探测 `node:sqlite` 能力与 Node 版本、处理 V8 编译缓存重启，然后加载构建产物 `dist/entry.js`。
2. **主入口** [`src/entry.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/entry.ts#L133-L399)：设置数据库进程角色、检查更新准入、解析 `--profile` / `--container` / `--dev` 参数。对 `--version` 与根帮助命令直接走预计算快速路径；其他命令才懒加载 [`src/cli/run-main.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/cli/run-main.ts) 执行 Commander 分发。

### 2.2 Gateway 进程装配与资源隔离

Gateway 启动由 [`src/gateway/server.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/server.ts#L73-L287) 和 [`src/gateway/server-start.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/server-start.ts#L20-L156) 协同完成，启动时做了几项关键的工程治理：

- **单实例所有权锁**：通过 `acquireGatewayLock` 获取状态目录与端口的独占权，一旦锁丢失立即触发优雅停机或恢复回调，防止多个网关实例并发写坏状态库。
- **双模数据库与只读工作线程**：支持 SQLite 和 PostgreSQL 两种后端（[`src/state/openclaw-state-db.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/state/openclaw-state-db.ts#L1-L120)）。在 SQLite 模式下，Gateway 会创建专门的只读 Worker 作用域（`createSqliteReadOnlyWorkerScope`），将读查询与主线程写事务隔离开。
- **Linux 子进程孵化代理（Spawn Broker）**：在 Linux 上初始化 cgroup 并拉起独立的 `startGatewaySpawnBroker`，由轻量代理进程负责派生工具子进程，规避大内存 Node 进程直接 `fork` 带来的页表复制开销。
- **就绪延迟栅栏**：HTTP/WS 服务绑定完成后，等待 `500ms`（`POST_READY_WORK_START_DELAY_MS`）再释放后台巡检与定时任务，保证首屏连接和健康探针优先响应。

### 2.3 单端口复用与强类型 RPC 协议

Gateway 默认在单一端口（`18789`）同时承载 HTTP 与 WebSocket 流量：

- **HTTP 分发管线**（[`src/gateway/server-http-request.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/server-http-request.ts#L111-L180)）：按顺序处理探针、SolidJS Web 控制面板、Canvas 画布文档、OpenAI / OpenResponses 兼容接口、`/tools/invoke`、文件与制品传输、设备配对路由、Webhook，以及插件注册的自定义 HTTP 路由。
- **WebSocket 接入与帧协议**（[`src/gateway/server/ws-connection.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/server/ws-connection.ts#L45-L180)、[`packages/gateway-protocol/src/schema/frames.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/packages/gateway-protocol/src/schema/frames.ts#L34-L227)）：
  - 预认证连接受独立配额与帧大小上限约束；认证通过后按连接类型分流为普通网关连接与 Worker 连接，并启动心跳保活。
  - 握手阶段客户端提交 `ConnectParams`（协议版本、客户端元信息、角色 `role`、权限范围 `scopes`、能力声明、Ed25519 设备签名与凭证），服务端返回 `HelloOk`（方法与事件清单、初始状态快照、限流与附件策略）。
  - 运行期所有通信统一为三种强类型帧：`req`（请求，带 `id`、`method`、`params`、`traceparent`）、`res`（响应，带 `ok`、`payload` 或 `error`）和 `event`（服务端推送事件，带序列号 `seq` 与 `stateVersion`）。
- **统一 RPC 调用封装**（[`src/gateway/server-methods.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/server-methods.ts#L89-L160)）：所有 RPC 方法（核心方法 + 插件注册方法）都在统一的请求处理管道中执行，集中完成写操作限流、前置权限校验、会话变更提交守卫和插件请求作用域注入。

CLI、Web 控制面板、桌面/移动客户端与远程 Node 节点全部通过同一套协议接入，仅以 `role`（如 `operator`、`node`）和 `scopes` 区分操作边界。

## 三、配置管理与分级热重载

OpenClaw 的配置主文件为 `openclaw.json`，由 [`src/config/io.factory.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/config/io.factory.ts#L35-L171) 统一读写，具备以下特性：

- **JSON5 与模块化组合**：支持注释、尾逗号、`$include` 子配置引入（默认限制在配置同级目录，可通过 `OPENCLAW_INCLUDE_ROOTS` 扩展）以及环境变量插值。
- **分段 Schema 校验**：使用 Zod 4 按领域拆分校验规则（Agent、渠道、网关、沙箱、记忆检索与各插件自有 Schema）。
- **写锁与自愈快照**：写入经文件锁串行化；通过校验的配置自动晋升为 `openclaw.json.last-good`（晋升前会拦阻被脱敏占位符污染的密钥）。若主配置损坏，启动时可从 `.last-good` 恢复。在 `OPENCLAW_NIX_MODE=1` 或只读模式下，禁止一切自动写回。

运行期的配置变更由 [`src/gateway/config-reload.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/config-reload.ts#L89-L180) 与 [`src/gateway/config-reload-plan.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/config-reload-plan.ts#L13-L120) 处理。热重载器对新旧配置做路径级差异比对（`diffConfigPaths`），将每项改动精确归类为三种动作：

1. **无动作（`noop`）**：运行时直接读取最新快照即可生效。
2. **局部热更新（`hot`）**：只重载受影响的子系统，例如重载 Hooks、重启 Cron、按渠道甚至**单账号粒度**重启渠道适配器、重载指定插件、刷新 Skills 列表或释放 MCP 运行时。
3. **整进程重启（`restart`）**：仅当监听端口、核心底座等不可热替换项变化时，才通过插件生命周期租约有序安排网关重启。

## 四、消息如何流转：渠道、9 级路由与并发队列

所有外部即时通讯平台（Telegram、Discord、Slack、WhatsApp、Feishu、Matrix、iMessage、MS Teams 等）统一实现 [`ChannelPlugin`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/channels/plugins/types.plugin.ts#L69-L133) 契约，将账号配置、配对、安全策略、群组与提及规则、流式输出、线程、目录与审批拆分为 20 余个正交子接口。

当一条入站消息进入网关后，依次经过**路由解析 → 并发队列排队 → Agent 执行 → 前景保序回复**：

```mermaid
sequenceDiagram
    participant User as 外部用户 / 渠道插件
    participant Route as 路由引擎 resolveAgentRoute
    participant Lane as 并发队列 Command Lane
    participant Runner as Embedded Agent Runner
    participant Loop as @openclaw/agent-core
    participant LLM as 模型 Provider (@openclaw/ai)
    participant Tool as 工具 / 沙箱 / Node

    User->>Route: 入站消息（channel, accountId, peer, guild/team）
    Route-->>Lane: 9 级绑定匹配 → agentId + sessionKey
    Lane->>Lane: 进入 per-session 串行队列 + 全局容量组
    Lane->>Runner: 获得执行槽位，准入会话与模型
    Runner->>Runner: 组装 System Prompt（含缓存边界与 Workspace 文件）
    Runner->>Loop: 启动 runAgentLoop
    loop 工具调用循环（直至纯文本回复或中止）
        Loop->>LLM: 流式请求（支持模型链回退与认证轮转）
        LLM-->>Loop: 流式文本 / 思考 / tool_calls
        Loop-->>User: EmbeddedBlockChunker 分块流式推送
        opt 包含 tool_calls
            Loop->>Tool: 策略过滤 + 审批检查 + 并发执行工具
            Tool-->>Loop: 工具结果回填（含重复调用与污点检查）
        end
    end
    Loop-->>Runner: 回合结束，写入持久化会话记录（transcript）
    Runner-->>User: 经 foregroundReplyLeases 严格保序交付终态回复
```

### 4.1 9 级优先级路由与 Session Key

[`resolveAgentRoute`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/routing/resolve-route.ts#L474-L608) 为每份配置建立 `WeakMap` 多桶路由索引，按以下严格顺序决定由哪个 Agent 处理消息：

1. `binding.peer`：精确匹配会话对象（`kind:id`）
2. `binding.peer.parent`：线程或子会话回落匹配父级会话
3. `binding.peer.wildcard`：按 `kind:*` 通配匹配
4. `binding.guild+roles`：服务器与成员角色组合（如 Discord）
5. `binding.guild`：服务器维度
6. `binding.team`：工作区维度（如 Slack / Teams）
7. `binding.account`：渠道账号维度
8. `binding.channel`：渠道全局维度
9. `default`：默认 Agent（未配置则给出明确的绑定修复提示）

确定 `agentId` 后，[`src/routing/session-key.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/routing/session-key.ts#L91-L160) 生成规范化的 `sessionKey`（格式为 `agent:<agentId>:<rest>`），将不同私聊范围、群组范围或身份映射关联到独立的持久化会话。

### 4.2 双层并发队列（Command Lane）

为防止同一会话同时触发两轮推理导致消息乱序或会话记录损坏，[`src/process/command-queue.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/process/command-queue.ts#L107-L180) 与 [`src/process/lanes.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/process/lanes.ts#L2-L43) 实现了一套双层排队机制：

- **按会话串行**：每个会话对应一个独立的 `maxConcurrent = 1` 队列，保证同一会话的回合严格串行；空闲动态队列会自动回收。
- **按任务类别与容量组限流**：系统划分了 `main`、`cron`、`subagent`、`subagent:swarm:`、`background`、`active-memory` 等静态/动态队列，支持前景/默认/后台三级优先级、任务超时中断以及网关停机排空（`GatewayDrainingError`）。
- **前景回复保序**：在派发层（[`src/auto-reply/dispatch.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/auto-reply/dispatch.ts#L103-L140)），同一目标会话的对外回复通过 `foregroundReplyLeases` 严格按先进先出顺序发出，同时对 `/status` 等只读控制命令放行，避免被长耗时推理卡住。

## 五、Agent 核心执行引擎

OpenClaw 将智能体执行引擎拆为两层：上层业务编排位于 `src/agents/embedded-agent-runner/`，底层推理与工具循环内化在 `packages/agent-core` 与 `packages/ai`。

### 5.1 系统提示词组装与前缀缓存优化

[`src/agents/system-prompt.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/system-prompt.ts#L1-L160) 负责拼装运行环境、工具清单、记忆提示、Skills 目录、子代理指引、渠道回复规范和审批策略，并在稳定段与动态段之间插入**提示词缓存边界**（`SYSTEM_PROMPT_CACHE_BOUNDARY`），配合 64 槽 LRU 前缀缓存提升上游模型提供商的缓存命中率。

工作区引导文件由 [`src/agents/workspace-bootstrap-policy.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/workspace-bootstrap-policy.ts#L11-L37) 按固定顺序注入：`AGENTS.md` → `SOUL.md` → `IDENTITY.md` → `USER.md` → `BOOTSTRAP.md`（首次引导完成后自动过滤）→ `MEMORY.md`。支持 `always`、`continuation-skip` 和 `never` 三种注入模式：在 `continuation-skip` 模式下，通过检查活跃会话记录分支中的完整注入标记，跳过续聊时的重复注入以节省上下文。

### 5.2 推理循环、并发工具执行与安全护栏

底层 [`runAgentLoop`](https://github.com/openclaw/openclaw/blob/v2026.11.10/packages/agent-core/src/agent-loop.ts#L86-L180) 驱动“流式生成 → 工具并发执行 → 结果回填 → 下一轮推理”的完整闭环，并在循环中内置了四项关键机制：

- **并发工具批次**：单轮返回多个 `tool_calls` 时，通过 `launchParallelToolCalls` 与 `drainToolCallGroup` 并发准备与执行，并统一合并成功/失败结果。
- **中途转向（Steering）**：在每个检查点（`getSteeringAtCheckpoint`）拉取外部注入的新指令，允许在长耗时多步任务中途纠偏，无需等待整轮结束。
- **重复调用死循环守卫**：`tool-repeat-guard.ts` 监控模型是否反复以相同参数调用同一工具，超限后强制注入停止信号。
- **回合污点追踪与可续传中断**：`turn-taint.ts` 追踪外部不可信工具输出对当前回合的污染状态；若中途被取消，会写入规范的中止消息，确保后续对话仍可从该会话记录安全续传。

### 5.3 格式感知的流式分块输出

即时通讯平台普遍有单条消息字数限制，直接按字符硬切会截断 Markdown 代码块或表格。[`EmbeddedBlockChunker`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/embedded-agent-block-chunker.ts#L23-L120) 在流式分块时按段落/换行/句子优先断行，并主动扫描代码围栏（`scanFenceSpans`）与表格区域（`findTableSpans`）：跨块切分时自动在上一块末尾闭合围栏、在下一块开头重开围栏或续接表头。

### 5.4 上下文压缩与模型高可用回退

- **可插拔上下文引擎与摘要压缩**：[`src/context-engine/types.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/context-engine/types.ts#L5-L100) 定义了 `bootstrap`、`assemble-before-prompt`、`after-turn`、`maintain`、`compact` 等生命周期钩子。发生上下文溢出或触发压缩时，[`summarizeCompactionHistory`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/compaction.ts#L75-L140) 在严格 token 预算内单次生成摘要，剥离冗长的 `toolResult.details` 与运行时元数据，同时要求模型原样保留 UUID、哈希、IP、文件路径等关键标识符。
- **模型链回退与认证轮转**：[`runWithModelFallback`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/model-fallback-runner.ts#L139-L160) 按候选模型链和认证配置轮转重试，内置冷却期管理、瞬态探测槽位以及**限流粘性回退**（当主模型触发限流后，在后续回合暂时粘滞在备用模型上，避免频繁来回切换破坏前缀缓存）；若整条链路耗尽，则挂起会话而非直接丢失状态。

## 六、记忆与混合检索

OpenClaw 将记忆能力抽象为宿主槽位（`src/memory-host-sdk`），默认实现为 `extensions/memory-core` 插件（也可切换或组合 `memory-lancedb`、`memory-wiki`、`active-memory`）：

- **双模索引与增量更新**：同时支持 SQLite（全文检索 FTS5 + 向量近邻检索 KNN）和 PostgreSQL 后端；支持多向量化（Embedding）提供商及本地模型，配合向量缓存与文件监听（`file-watcher.ts`）自动增量重建索引。
- **四阶段混合排序**（[`extensions/memory-core/src/memory/hybrid.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/extensions/memory-core/src/memory/hybrid.ts#L66-L120)）：
  1. 将向量相似度与反饱和缩放后的 BM25 关键词分融合；
  2. 施加**时间衰减**，让近期记录权重更高；
  3. 施加**活跃项目加权**，优先召回当前工作项目相关记忆；
  4. 执行 **最大边际相关性重排（MMR）**，去除语义高度重复的片段。
- **后台记忆巩固（Dreaming）**：通过 Cron 定时任务（`extensions/memory-core/src/dreaming*.ts`）定期在后台把零散对话片段去重、提炼并写入长期记忆文件。

## 七、扩展体系：Plugin SDK、Skills 与双层 Hook

OpenClaw 的绝大多数业务能力都建立在插件体系之上：

- **Plugin SDK（60+ 扩展点）**：[`buildPluginApi`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/plugins/api-builder.ts#L14-L153) 为插件暴露统一注册面，覆盖工具与结果中间件、渠道、交互处理器、网关 RPC 与 HTTP 路由、控制面板标签页、模型/向量/语音/多模态提供商、上下文引擎、压缩器、记忆能力、CLI 子命令、后台服务、远程节点命令以及安全审计采集器。在仅扫描插件元信息的冷启动阶段，运行时对象通过 Proxy 处于关闭拦截状态，避免插件误触发副作用。
- **Skills 多根发现与优先级裁剪**：`src/skills/loading/` 从内置目录、插件目录、用户目录和工作区目录分层扫描技能文档，按优先级去重并上报冲突，经字符预算裁剪后注入系统提示词。
- **双层 Hook 事件体系**：
  - **内部事件总线**（[`src/hooks/internal-hook-types.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/hooks/internal-hook-types.ts#L1-L55)）：覆盖 `command`、`session`、`agent`、`gateway`、`message` 五类共 15 个核心生命周期事件。
  - **插件强类型钩子**（[`src/plugins/hooks.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/plugins/hooks.ts#L1-L120)）：分为观测型（带独立超时）、修改型（如 `before_prompt_build`、`before_tool_call`、`tool_result_persist`，采用隔离克隆与白名单交集合并）和抢占接管型（如 `inbound_claim`）。

## 八、异步调度、多代理与远程节点

- **Cron 与默认主动巡检**：[`CronService`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/cron/service.ts#L32-L120) 基于 `croner` 管理定时与事件驱动任务，热重载时通过移交机制停发新任务并等待在途任务收尾。系统会为主 Agent 自动创建默认主动巡检任务（[`src/cron/default-proactive-job.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/cron/default-proactive-job.ts#L23-L72)）：默认每 30 分钟仅在空闲时触发，若检查清单为空则直接跳过，无事可报时输出 `NO_REPLY`。
- **Subagent 与 Swarm 派生**：[`spawnSubagentDirect`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/subagents/spawn/subagent-spawn.ts#L73-L130) 负责检查嵌套深度上限、计算委派工具策略交集、申请 Swarm 并发槽位、创建隔离会话或绑定线程并进入 `subagent:` 队列运行；也支持通过 ACP 协议派生外部代理。结束后由 `subagent-announce` 模块提取成果、直接回复或唤醒父会话。
- **远程设备节点（Node Host）**：远程终端（macOS/Linux/移动端或 Rust `openclaw-node-host`）以 `role: "node"` 连入网关。Agent 调用 `node.invoke` 后，节点侧 [`src/node-host/invoke.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/node-host/invoke.ts#L1-L120) 净化宿主机环境变量并绑定规范化工作目录，再分发给本地命令执行（经本地审批）、本地 MCP 工具、文件系统、桌面流操控或插件注册的节点命令。

## 九、安全与权限模型

OpenClaw 采用多层纵深防御，核心原则是**任何叠加策略只能收紧、不能放宽**：

1. **Gateway 多模式鉴权**（[`src/gateway/auth.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/auth.ts#L51-L160)）：支持 token、密码、Ed25519 设备签名 token、bootstrap token、Tailscale 双向核验、受信任反向代理与远程入口隧道；内置常量时间密钥比对、弱口令拦截、按 IP/主体的限流、浏览器 Origin 校验及 `role + scopes` 方法级授权。
2. **陌生私聊配对（DM Pairing）**（[`src/pairing/pairing-store.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/pairing/pairing-store.ts#L1-L80)）：未授权私聊发送者默认触发带有效期与待审上限的配对审批，已批准白名单统一落库，严禁在单条记录中写入通配符 `*`。
3. **工具策略交集**（[`src/agents/tool-policy.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/tool-policy.ts#L26-L130)）：支持预设 Profile、工具分组展开、历史别名归一化与插件命名空间归属检查；多层策略或插件 Hook 叠加时强制取独立白名单交集（`attachToolAllowlistIntersection`）。
4. **容器沙箱与命令审批**（[`src/agents/sandbox/docker-backend.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/sandbox/docker-backend.ts#L57-L100)、[`src/infra/exec-approvals.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/infra/exec-approvals.ts)）：支持按 `scopeKey` 复用 Docker/Podman 持久化容器、按最小挂载计划隔离宿主机并剥离敏感凭据；宿主机命令执行前先解析 shell 包装与命令段，按 `security`（`deny` / `allowlist` / `full`）与 `ask`（`off` / `on-miss` / `always`）矩阵放行、拦截或发起交互审批。

## 十、核心源码导读地图

如果想直接沿着代码脉络深入阅读，建议按以下顺序切入：

| 子系统 | 入口文件 | 关注重点 |
| :--- | :--- | :--- |
| 启动与 CLI | [`openclaw.mjs`](https://github.com/openclaw/openclaw/blob/v2026.11.10/openclaw.mjs)、[`src/entry.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/entry.ts) | 运行时探测、Profile 解析、快速路径 |
| 网关与协议 | [`src/gateway/server.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/server.ts)、[`src/gateway/server-start.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/server-start.ts)、[`packages/gateway-protocol/src/schema/frames.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/packages/gateway-protocol/src/schema/frames.ts) | 单实例锁、Spawn Broker、WS 强类型帧协议 |
| 配置与状态 | [`src/config/io.factory.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/config/io.factory.ts)、[`src/gateway/config-reload-plan.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/config-reload-plan.ts)、[`src/state/openclaw-state-db.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/state/openclaw-state-db.ts) | JSON5、`.last-good` 自愈、分级热重载、双模数据库 |
| 渠道与路由 | [`src/channels/plugins/types.plugin.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/channels/plugins/types.plugin.ts)、[`src/routing/resolve-route.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/routing/resolve-route.ts)、[`src/process/command-queue.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/process/command-queue.ts) | 渠道契约、9 级路由、Command Lane 并发控制 |
| Agent 引擎 | [`src/agents/embedded-agent-runner/run-orchestrator.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/embedded-agent-runner/run-orchestrator.ts)、[`packages/agent-core/src/agent-loop.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/packages/agent-core/src/agent-loop.ts)、[`src/agents/model-fallback-runner.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/model-fallback-runner.ts) | 推理循环、Steering、流式分块、压缩与模型回退 |
| 记忆与扩展 | [`extensions/memory-core/src/memory/hybrid.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/extensions/memory-core/src/memory/hybrid.ts)、[`src/plugins/api-builder.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/plugins/api-builder.ts)、[`src/plugins/hooks.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/plugins/hooks.ts) | 混合检索与 MMR 重排、Plugin SDK 注册面、三类 Hook |
| 异步与安全 | [`src/cron/service.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/cron/service.ts)、[`src/agents/subagents/spawn/subagent-spawn.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/subagents/spawn/subagent-spawn.ts)、[`src/gateway/auth.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/gateway/auth.ts)、[`src/agents/tool-policy.ts`](https://github.com/openclaw/openclaw/blob/v2026.11.10/src/agents/tool-policy.ts) | 主动巡检、子代理与 Swarm、鉴权与工具策略交集 |
