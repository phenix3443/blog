---
title: Hermes Agent 架构设计与运行原理
description: 基于 Hermes Agent v1.0.0 源码，深入解析其七种运行时拓扑、多 Profile 隔离、AIAgent 核心循环、五协议适配、提示词缓存与上下文压缩、四层自我改进闭环、多通道网关及安全审批模型。
slug: hermes-architecture
date: 2026-12-11T11:31:00+08:00
draft: false
comment: true
toc: true
reward: true
math: false
series: []
categories: ["人工智能"]
tags: ["hermes", "ai-agent", "architecture"]
images: []
---

Hermes Agent 是一个主打自我改进（Self-Improving）与多端一致运行的开源智能体框架。本文基于 Hermes Agent `v1.0.0`（commit `2e0157dd93`）源码，拆解它的七种运行时形态、多 Profile 隔离、`AIAgent` 核心循环、四层自我改进闭环、可插拔终端执行后端与纵深安全模型。

<!--more-->

## 一、定位与整体架构

Hermes Agent 的架构核心，是把对话推理、工具调用、上下文压缩、记忆与技能沉淀全部收拢到一个同步 Python 引擎 `AIAgent` 中，再由多种外层宿主（命令行、Ink 终端界面、Web 控制台、Electron 桌面端、多通道消息网关、IDE 协议适配器、定时任务与子代理）按各自并发模型去复用同一个引擎。

代码库采用 **Python 后端 + TypeScript 多端前端** 的混合结构：

| 层次 | 技术栈与依赖治理 | 核心目录 |
| :--- | :--- | :--- |
| **Python 核心引擎与服务** | Python 3.14 主目标（`>=3.11,<3.15`），直接依赖全部精确锁版本并配合 `uv` 3 天冷静期；重型 Provider 与平台 SDK 全部作为可选依赖，由内置 `pm/` 按需动态安装 | `run_agent.py`、`agent/`、`tools/`、`terminal_backends/`、`approval/`、`persistence/`、`gateway/`、`cron/`、`acp_adapter/`、`hermes_cli/`、`plugins/` |
| **TypeScript 多端前端** | Node `>=26` + `pnpm ^12`（14 天依赖冷静期 + 严格构建白名单），React 19 贯穿全端 | `ui-tui/`（`@hermes/ink` 新一代终端 UI）、`web/`（Vite 8 + Tailwind v4 Web 控制台）、`apps/desktop/`（Electron 44 + CodeMirror 6 + xterm.js + noVNC） |

```mermaid
flowchart TB
    subgraph Surfaces["多端入口与外部宿主"]
        CLI["经典 Python CLI\nprompt_toolkit + rich"]
        TUI["Ink TUI 终端\nui-tui (React 19)"]
        Desktop["Web 控制台 / Electron 桌面端\nFastAPI + web / apps/desktop"]
        IM["21 个消息平台插件\nTelegram / Discord / Slack / WhatsApp 等"]
        API["OpenAI 兼容 API Server\n/v1/chat/completions / /v1/runs"]
        ACP["IDE 适配器\nhermes-acp (stdio JSON-RPC)"]
        Cron["Cron 定时任务 / 批处理 / 子代理"]
    end

    subgraph Runtime["网关与桥接层"]
        GW["GatewayRunner 守护进程\n128 槽 AIAgent LRU 缓存 + 线程池\n多 Profile 多路复用"]
        TuiGW["tui_gateway\nWebSocket / stdio JSON-RPC"]
    end

    subgraph Core["核心引擎 run_agent.py: AIAgent（14 个 Mixin）"]
        Loop["agent/conversation_loop.py\nPhase 流水线 + 工具迭代循环"]
        Prompt["三层冻结 System Prompt\nstable / context / volatile"]
        Proto["五大协议适配 + 凭据池\nChat / Responses / Anthropic / Bedrock / Codex"]
        Comp["ContextCompressor + Prompt Caching\n4 断点缓存 + 自适应 5m/1h TTL"]
        Review["后台自我复盘 Fork\nagent/background_review.py"]
    end

    subgraph Infra["持久化、工具与安全底座"]
        StateDB["SQLite WAL 状态库 (state.db)\n会话谱系 + 双 FTS5 全文/子串检索"]
        MemSkill["记忆与技能\nMEMORY.md / USER.md / SKILL.md"]
        Tools["Tool Registry + Toolsets + MCP\nBM25 工具延迟搜索"]
        Term["终端执行后端 terminal_backends\nlocal / docker / modal / daytona / ssh 等"]
        Sec["安全门禁 approval + redact\nHardline / Guardian LLM / 全链路脱敏"]
    end

    CLI & Cron & ACP --> Loop
    TUI & Desktop --> TuiGW --> GW
    IM & API --> GW --> Loop
    Loop --> Prompt & Proto & Comp
    Loop -.回合结束后台派生.-> Review
    Loop --> StateDB & MemSkill & Tools
    Review --> MemSkill
    Tools --> Sec --> Term
```

## 二、七种运行时形态与进程拓扑

Hermes 把真正干活的大脑（`run_agent.py:AIAgent`，[`run_agent.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/run_agent.py#L216-L295)）做成了统一的核心引擎，所谓**七种运行时形态**，就是给这个大脑套上 7 种不同的“外壳”（交互界面、协议入口与进程托管方式）。无论从哪种入口进入，底层共享同一套记忆、技能、工具和模型逻辑，区别只在于外层怎么管进程生命周期和并发：

| 运行时形态 | 进程与通信方式 | 典型使用场景 |
| :--- | :--- | :--- |
| **1. 经典 Python CLI REPL**（[`hermes_cli/main.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/main.py#L196-L244)） | 在当前终端进程内直接同步实例化 `AIAgent`（`prompt_toolkit` + `rich`），关终端即结束 | SSH 登录服务器临时排障、极简终端环境快速对话 |
| **2. 新一代 Ink TUI + 本地常驻 Gateway**（[`tui_gateway/agent_factory.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tui_gateway/agent_factory.py#L691)） | React Ink 终端前端拉起或复用常驻 Gateway，经私密管道换取单次票据后走 WebSocket 连接；关 TUI 不终止会话 | 主力终端开发，需要断线重连恢复现场、多窗口同时挂载同一会话 |
| **3. Web 控制台与 Electron 桌面端**（[`hermes_cli/web_server.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/web_server.py#L1-L150)） | `hermes dashboard` 启动 FastAPI + Uvicorn 托管前端与管理 API；Electron 桌面端连本地或 SSH 远端 Dashboard（无 Gateway 时自动接管本地 Cron） | 偏好图形界面、查看长文与预览文件、集中管理多套档案和定时任务 |
| **4. 多通道 Gateway 守护进程**（[`gateway/run.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/run.py#L53-L120)） | 单一异步事件循环托管所有消息平台，内置 128 槽（空闲 1 小时过期）`AIAgent` LRU 缓存，同步回合派发至无界线程池；支持单进程多 Profile 多路复用 | 7×24 小时在线的个人或团队 IM 聊天助理（Telegram、Discord、Slack 等） |
| **5. OpenAI 兼容 API Server**（[`gateway/platforms/api_server.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/platforms/api_server.py#L1-L100)） | 作为 Gateway 内置适配器运行（默认 `http://localhost:8642/v1`），提供 `/v1/chat/completions`、`/v1/responses`、`/v1/runs`（SSE + 审批/转向/停止）与 `/p/<profile>/` 路由 | 外部应用、自定义前端或自动化脚本把带工具和记忆的 Hermes 当标准大模型 API 调用 |
| **6. ACP IDE 适配器**（[`acp_adapter/server.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/acp_adapter/server.py#L1-L150)） | 日志脱敏走 `stderr`，`stdout` 专供 Agent Client Protocol（ACP）JSON-RPC，内部以 4 线程池桥接同步 `AIAgent` | 接入支持 ACP 的 IDE，或被外部编排系统以子进程方式精准驱动 |
| **7. 后台与批处理运行器**（[`cron/scheduler.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/cron/scheduler.py)、[`agent/background_review.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/background_review.py)） | 直接实例化 `AIAgent` 并按构造参数（`skip_memory`、`enabled_toolsets`、`parent_session_id`）裁剪能力边界 | 无人值守定时巡检/简报（Cron）、子代理并行拆活、回合后后台复盘沉淀、批量评测 |

## 三、多 Profile 配置隔离与 SQLite WAL 状态库

### 3.1 `HERMES_HOME` 与多 Profile 隔离

所谓 **Profile（档案）**，可以理解为智能体的一个**独立分身或独立工位**。每个命名 Profile 存放在 `~/.hermes/profiles/<name>/`（[`hermes_cli/profiles.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/profiles.py#L46-L100)），拥有完全隔离的 `config.yaml`、`.env`、`SOUL.md`、`memories/`、`sessions/`、`skills/`、`logs/`、`plans/`、`workspace/`、`cron/` 和 `state.db`。

它主要解决三类典型场景：

- **按专业角色拆分专家**：例如把运维、营销、调研拆成不同 Profile，各自配置不同的模型、工具权限和人设，技能与记忆互不串味；
- **工作与个人 / 不同客户隔离**：不同项目使用独立的 API 密钥、审批严格度与长期记忆，防止跨项目信息泄露；
- **低成本克隆实验**：克隆已有 Profile 测试新模型或新提示词时，系统会自动排除运行态锁文件、历史库和定时任务目录（避免同一任务双跑），试错后可直接整目录删除。

在实现上，[`hermes_constants.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_constants.py#L31-L217) 通过**线程/协程局部 `ContextVar`（`hermes_scope`）→ `HERMES_HOME` 环境变量 → 平台默认目录（POSIX `~/.hermes`）**的优先级解析路径，不污染进程级全局环境变量。这也支撑了 **多 Profile 多路复用（`gateway.multiplex_profiles`）**：

- **含义**：常规模式下 1 个 Gateway 进程只服务 1 个 Profile，有 5 个档案就要常驻 5 个 Python 进程；开启多路复用后，**只跑 1 个 Gateway 进程即可同时托管所有命名 Profile**。每条入站消息（按 `source.profile`）或 API 请求（按 `/p/<profile>/...` 路径前缀）在执行时通过 `ContextVar` 动态绑定对应 Profile 的 `HERMES_HOME`，读取各自独立的配置、白名单、记忆、技能和 `state.db`，互不串味。
- **使用场景**：适合在内存有限的单台服务器或个人电脑上同时运行多个角色助理（省去多份 Python 进程常驻内存），或用一个统一 API 端口按路径分发不同角色，并支持进程内低开销跨 Profile 唤醒。需要注意的是，多路复用属于**进程内逻辑隔离**，若需要操作系统级强安全隔离，仍应分进程或分沙箱部署。

### 3.2 `config.yaml`、`.env` 与 `SOUL.md`

- **`config.yaml`**（[`hermes_cli/config.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/config.py#L163-L188)）：通过可重入锁串行读写并按文件修改时间与大小做内存缓存；支持 `${VAR}` 环境变量展开。当用户正在编辑导致 YAML 临时损坏时，自动回退到上一次成功展开的配置快照，防止安全规则（如 `approvals.deny`）被静默清空。
- **`.env` 写入黑名单**（[`hermes_cli/config.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/config.py#L86-L160)）：凭证统一落盘 `.env`，但 `validate_env_var_name_for_write()` 严禁写入 `LD_*`、`DYLD_*`、`GIT_CONFIG_*`、`PYTHONPATH`、`NODE_OPTIONS`、`PATH`、`HERMES_HOME`、`HERMES_YOLO_MODE`、`HERMES_REDACT_SECRETS` 等高危变量，堵死通过配置接口提权的路径。
- **`SOUL.md`**：定义智能体的人格与风格。用户自有 `HERMES_HOME` 下的 `SOUL.md` 命中注入特征时仅告警不阻断；但项目仓库内的上下文文件（`.hermes.md`、`AGENTS.md`、`.cursorrules`）及外部导入的 `SOUL.md` 命中注入特征会被直接拦截替换为 `[BLOCKED: ...]`。

### 3.3 `state.db` 持久化架构

会话与多进程协调状态统一存储在开启写前日志（WAL）模式的 SQLite 数据库 `state.db` 中（[`persistence/sqlite/_schema_ddl.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/persistence/sqlite/_schema_ddl.py#L124-L482)，Schema v35）：

- **会话谱系与双全文检索（FTS5）**：`sessions` 表记录 `parent_session_id`、压缩/分支/重置谱系与版本代次；`messages` 表外挂两张 FTS5 虚拟表——`messages_fts`（词级全文检索）和 `messages_fts_trigram`（子串检索）。两者通过视图把 `role='tool'` 的工具输出统一截断到前 8192 字符，避免超大命令输出撑爆索引。
- **多进程协调表**：包含 `runtime_epoch`、`session_admissions`、`session_turn_leases`、`compression_locks`、`gateway_routing`、`gateway_heartbeats`、`async_delegations`、`resumable_subagents` 等表，用于支撑多视图共享会话、并发压缩互斥与异步委派恢复。

## 四、核心引擎 `AIAgent` 的一轮完整执行

`AIAgent` 通过 14 个功能 Mixin 组织能力，核心对话循环实现在 [`agent/conversation_loop.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/conversation_loop.py#L1740-L1823) 中，将单轮对话拆分为清晰的阶段流水线：

```mermaid
sequenceDiagram
    participant User as 用户 / 渠道 / API
    participant ConvLoop as conversation_loop.py
    participant Prompt as SystemPrompt + PromptCaching
    participant Comp as ContextCompressor
    participant API as 五协议适配器 + 凭据池
    participant Tool as Tool Registry + Approval + Terminal
    participant Rev as BackgroundReview Fork

    User->>ConvLoop: 提交用户输入
    ConvLoop->>Prompt: 会话首次构建并冻结三层 System Prompt
    loop 工具迭代循环（受迭代与时间预算约束）
        ConvLoop->>ConvLoop: 检查中断信号 / 80% 耗时预算收尾提示
        ConvLoop->>Comp: 预检上下文窗口，超限时剪枝并摘要压缩
        ConvLoop->>Prompt: 编排 4 个 cache_control 断点与 5m/1h TTL
        ConvLoop->>API: 流式调用模型（401 轮换凭据 / 限流退避 / 主备 Fallback）
        API-->>ConvLoop: 归一化文本、思考块与 tool_calls
        ConvLoop-->>User: 实时推送流式增量（网关经 StreamConsumer 渐进编辑）
        opt 包含 tool_calls
            ConvLoop->>Tool: 参数校验 → 审批门禁 → 终端/MCP/内置工具执行
            Tool-->>ConvLoop: 脱敏截断后的工具结果回填上下文
        end
    end
    ConvLoop->>ConvLoop: finalize_turn：持久化 state.db + 触发插件后置钩子
    ConvLoop-->>User: 返回最终回复
    ConvLoop--)Rev: 后台线程 Fork 审查代理（复用父前缀缓存，沉淀记忆与技能）
```

### 4.1 三层冻结的系统提示词与缓存编排

为了让上游大模型的前缀缓存（Prompt Caching）在整个会话期间持续命中，[`agent/system_prompt.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/system_prompt.py#L1-L120) 在会话启动时**一次性构建并冻结**系统提示词（仅在上下文压缩时重建），严格按变化频率由低到高分三层拼接：

1. **`stable` 层**：`SOUL.md` 人格、工具/记忆/技能/并行调用指导、运行环境与平台提示。
2. **`context` 层**：工作区快照、调用方附加指令、以及从当前目录向上查找到 `.git` 根的项目上下文文件（读取带 5 秒守护超时以防网络盘卡死，并经提示词注入扫描）。
3. **`volatile` 层**：技能目录索引、冻结的 `MEMORY.md` / `USER.md` 快照、外部记忆插件上下文、冻结的插件提示词区块与会话启动时间戳。

在此之上，[`agent/prompt_caching.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/prompt_caching.py#L1-L180) 默认放置 **4 个 `cache_control` 断点**（静态系统前缀、系统提示词末尾、最近 2 条非系统消息），对一次性请求跳过写入以免白付缓存写入费，并按会话来源自动选择缓存有效期：机器驱动的短周期来源（`subagent`、`cron`、`webhook`、`api_server`、`curator`）使用 **`5m`**，人类交互来源（`cli`、`tui`、`desktop`、聊天平台）使用 **`1h`**。

### 4.2 五大底层协议适配与凭据池

[`hermes_cli/runtime_provider.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/runtime_provider.py#L1-L150) 负责路由与凭据解析，并在会话创建时冻结路由配置（防止运行中修改 `config.yaml` 导致端点与密钥错配）。底层原生支持五种传输协议：

- `chat_completions`：标准 OpenAI 兼容接口（OpenRouter、本地 Ollama/vLLM/llama.cpp 等）。
- `codex_responses`（[`agent/codex_responses_adapter.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/codex_responses_adapter.py#L1-L90)）：OpenAI / xAI Responses API，按签发方与模型隔离加密思考内容防止跨端点 400 错误。
- `anthropic_messages`（[`agent/anthropic_adapter.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/anthropic_adapter.py#L1-L90)）：Anthropic 原生 Messages API，自动区分 API Key 与 OAuth 鉴权及不同 Claude 版本的思考预算模式。
- `bedrock_converse`：AWS Bedrock Converse API。
- `codex_app_server`：将整轮委托给 `codex app-server` 子进程。

多 Key / 多 OAuth 账号由 `CredentialPool` 统一管理，遇到 401 或限流时按模型粒度冷却轮换，并支持主备模型自动切换。

### 4.3 渐进式上下文压缩

当对话逼近上下文上限时，[`agent/context_compressor.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/context_compressor.py#L1-L180) 按成本由低到高执行三步压缩：

1. **工具输出预剪枝**：先裁剪早期陈旧的大段工具输出，尽量在不调用辅助模型的情况下腾出空间。
2. **保护首尾 + 中间摘要**：保留头部核心指令与尾部近期对话窗口，仅把中间轮次交给廉价辅助模型（`auxiliary.compression`）生成结构化摘要；若辅助模型超时或连续失败，自动切换备用摘要路由或降级为确定性摘要。
3. **谱系归档**：压缩后创建新会话记录并通过 `parent_session_id` 链接旧会话，保持完整历史可追溯。

## 五、工具系统与可插拔终端执行后端

### 5.1 工具注册、Toolset 裁剪与 BM25 延迟发现

- **统一注册表**（[`tools/registry.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/registry.py#L1-L180)）：内置 38 个工具模块按确定顺序注册 `ToolEntry`（名称、所属工具集、Schema、处理器、前置环境检查、结果字符上限与超时下限）。支持通过 `ContextVar` 做会话级工具叠加，并在分发边界强制截断超大错误体（上限 2048 字符）。
- **Toolset 编排**（[`tools/toolsets.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/toolsets.py#L33-L150)）：核心交互工具集覆盖文件、终端、搜索、浏览器、记忆、技能、委派、定时任务、看板与多模态；Webhook 场景自动收窄为无文件、无终端的只读安全子集。
- **BM25 延迟发现**：对于不常用工具或数量庞大的 MCP 远端工具，系统通过 `tools/deferral.py` 隐藏其完整 Schema，改为由基于 BM25 + 词干提取的 `tools/tool_search.py` 按需检索加载，显著减少每轮请求的上下文开销。

### 5.2 统一终端执行抽象（`terminal_backends/`）

所有终端执行后端继承自 [`BaseEnvironment`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/terminal_backends/environment.py#L1-L120)，采用**按次派生（spawn-per-call）**模型：每次命令启动全新的 `bash -c` 进程，初始化时抓取环境变量、函数与别名快照并在后续调用前重新加载，工作目录通过带内标记（远端）或临时文件（本地）持久化。当父代理与 `delegate_task` 子代理共享同一个沙箱时，通过 `ContextVar`（`_shell_state_chain`）隔离各自的 shell 状态。

工厂 [`terminal_backends/backends.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/terminal_backends/backends.py#L138-L307) 支持 8 类执行环境：`local`、`docker`（含安全参数、网络开关与孤儿容器清理）、`modal`（直连与托管网关）、`daytona`、`vercel_sandbox`、`ssh`、`device` 以及插件注册的自定义终端后端。底层严格区分“命令非零退出”与“基础设施失联（`EnvironmentConnectionError`）”，失联时不缓存坏实例以便自动重连。

## 六、记忆与自我改进的四层闭环

Hermes 把“越用越聪明”拆解为四层相互配合的机制：

1. **声明式长期记忆（`MEMORY.md` / `USER.md`）**：
   - [`tools/memory_tool.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/memory_tool.py#L1-L150) 通过跨平台文件锁管理代理笔记（默认上限 2200 字符）与用户画像（默认上限 1375 字符），支持增删改与批量操作，写操作接入审批门禁。
   - 会话中途修改记忆只写磁盘、不改当前已冻结的 System Prompt，保全前缀缓存。
   - [`agent/memory_manager.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/memory_manager.py#L1-L150) 负责把 `sync_turn`、`prefetch` 等钩子分发给内置存储和最多 1 个外部记忆插件，内置防卡死熔断门控，并对发往外部插件的数据强制脱敏。
2. **零模型消耗的跨会话检索（`session_search`）**：
   - [`tools/session_search_tool.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/session_search_tool.py#L1-L140) 直接查询 `state.db` 的双 FTS5 索引，自动推断 5 种模式（跨会话发现、锚点滑动浏览、单会话谱系内搜索、整段读取、最近会话浏览）。
   - 自动隐藏子代理和内部工具会话，并将 `cron` 定时任务会话**降权**而非删除，避免周期性重复词霸占搜索排序。
3. **程序性记忆：Skills 渐进式披露与自维护**：
   - 技能以 `~/.hermes/skills/[category/]<skill>/SKILL.md` 加附带脚本/参考文件组织。
   - 读取时走渐进式披露（[`tools/skills_tool.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/skills_tool.py#L1-L140)）：System Prompt 只放目录摘要 → `skills_list` 查列表（带目录签名缓存）→ `skill_view` 按需读全文。
   - 写入时由 [`tools/skill_manager_tool.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/skill_manager_tool.py#L1-L140) 提供创建、打补丁与原子批操作，按技能哈希顺序加排他锁防死锁，并经 `skills_guard` 做安全扫描。
4. **后台自我复盘（`background_review`）**：
   - 并非每轮对话结束都会无条件触发，而是由 [`agent/turn_finalizer.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/turn_finalizer.py#L634-L648) 按门控条件决定：需要本轮正常完成且未中断、未设置 `skip_background_review`（如 Cron 等无人值守任务默认跳过以节省约 30K token 的复盘开销），并且达到了记忆或技能的触发间隔阈值（`_memory_nudge_interval` / `_skill_nudge_interval`）。
   - 满足条件时，[`agent/background_review.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/background_review.py#L1-L100) 会在回复交付后的后台守护线程中 **Fork 一个审查 `AIAgent`**，继承父代理的模型、凭据和已冻结的系统提示词，直接复用同一份前缀缓存。
   - 审查代理仅拥有 `memory + skills` 受限工具白名单，评估本轮是否产生了值得长期记住的偏好或可复用的技能并写回磁盘；一旦用户发起新一轮对话，后台复盘立即优雅取消让路。

## 七、多通道网关、定时任务与扩展生态

### 7.1 多通道网关与流式编辑回复

- **21 个插件化消息平台**：抽象基类 [`gateway/platforms/base.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/platforms/base.py#L51-L110) 统一封装消息分块、媒体嗅探、ffmpeg 语音转码、自动 TTS 与投递账本；Telegram、Discord、Slack、WhatsApp、Signal、Email、Matrix、Teams、LINE 等 21 个平台适配器全部以插件形式位于 `plugins/platforms/`。
- **会话映射与忙态控制**（[`gateway/session.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/session.py#L70-L120)、`gateway/run_busy.py`）：`SessionSource` 封装平台、会话、线程、工作区与目标 Profile；文本入站带默认 `0.35s` 防抖（上限 `1.0s`）。会话正忙时支持三种输入策略：`queue`（排队等待）、`steer`（向运行中回合注入纠偏指令）和 `interrupt`（硬中断当前回合）。
- **流式编辑与原生草稿推送**（[`gateway/stream_consumer.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/stream_consumer.py#L1-L120)）：`GatewayStreamConsumer` 桥接同步模型的流式回调与异步平台发送任务，支持定时节流编辑消息（`edit`）或平台原生流式草稿（`draft`），自动闭合未完结的代码围栏、过滤思考标签、执行出站敏感信息脱敏，并在连续 3 次触发平台限流后自动降级。

### 7.2 子代理委派、Cron 与插件/MCP 生态

- **子代理委派（`delegate_task`）**（[`tools/delegate_task_tool.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/delegate_task_tool.py#L1-L140)）：用于把复杂任务拆给多个隔离子代理处理，核心解决三个问题——**并行提速**（同时调研多个代码库或网页）、**上下文隔离**（把会产生大量中间噪音的探索留在子代理里消化，只把精炼结论带回主会话，防止主上下文被撑爆）以及**权限收窄**（受最大并发数与最大嵌套深度限制，子代理默认禁用记忆、提问与定时任务）。交互会话中默认后台异步执行并在父代理两轮之间回注结果；一次性任务中则同步等待返回。
- **Cron 调度器**（[`cron/scheduler.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/cron/scheduler.py#L1-L140)）：任务按 Profile 存储在 `~/.hermes/cron/jobs.json`，由后台线程每 60 秒轮询一次，借助跨进程文件锁 `~/.hermes/cron/.tick.lock` 保证单活执行；支持固定模型路由（不借用全局回退链）与连续失败告警。
- **四级插件系统与 MCP 生态集成**（[`hermes_cli/plugins.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/plugins.py#L1-L100)、[`tools/mcp/manager.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/mcp/manager.py#L1-L100)）：插件按“内置 → 用户目录 → 项目目录（需显式开启）→ pip entry points”四级加载，可注册工具、钩子、斜杠命令、提示词区块及各类 Provider。**模型上下文协议（MCP）**相当于智能体世界的通用外设接口标准：任何外部系统（数据库、GitHub、监控、文档、浏览器等）只需提供一个标准 MCP Server，即可被 Hermes 即插即用，不必为每个框架重复写适配插件。`MCPManager` 按 Profile 隔离连接池与凭据作用域，支持并发发现、指数退避冷却与熔断器保护，并配合 BM25 延迟发现防止大量远端工具撑爆上下文。

## 八、安全与权限模型

Hermes 在命令执行、内容输入、凭证输出与渠道接入四个边界分别设有硬约束：

1. **多层命令审批与 Guardian LLM**（[`approval/gate.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/approval/gate.py#L1-L140)、[`approval/smart.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/approval/smart.py#L1-L100)）：
   - 审批顺序为：不可绕过的 Hardline 危险命令硬拦截 → 用户 `approvals.deny` 规则 → 永久/会话白名单 → Guardian LLM 智能审查 → 人工交互确认。
   - 送审 Guardian LLM 前，先用引号感知的词法解析器剥离 shell 注释（防止在 `# 注释` 中塞入越狱指令），并用 XML 标签隔离命令文本；连续拒绝达阈值（默认 3 次）触发熔断硬停。
   - `HERMES_YOLO_MODE` 在模块导入时即冻结，防止被执行的命令在运行期修改环境变量绕过审批。
2. **提示词注入扫描**（[`approval/threat_patterns.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/approval/threat_patterns.py#L1-L100)）：分三级作用域扫描越狱、隐藏文本与劫持指令，采用 64KB 分块 + 4KB 重叠滑窗与有界量词，防止正则回溯拒绝服务。
3. **全链路凭证脱敏**（[`agent/redact.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/redact.py#L1-L120)）：脱敏开关在导入期冻结，覆盖常见厂商密钥、敏感 URL 参数、数据库连接串、认证 Header、私钥和浏览器凭据库；数据出站到聊天平台或外部记忆插件时强制脱敏，不可关闭。
4. **渠道白名单与 DM 配对**（[`gateway/authz_mixin.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/authz_mixin.py#L1-L120)、[`gateway/pairing.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/pairing.py#L1-L100)）：各平台白名单按 Profile 隔离读取并配备机器人防死循环守卫；未知私聊用户需通过 8 位无歧义一次性配对码审批（1 小时过期、单平台最多 3 个待审、5 次失败锁定 1 小时、文件权限 `0600`、配对码不写日志）。

## 九、核心源码导读地图

建议按以下路径逐层阅读 Hermes 源码：

| 子系统 | 入口文件 | 关注重点 |
| :--- | :--- | :--- |
| 入口与配置 | [`hermes_cli/main.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/main.py)、[`hermes_constants.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_constants.py)、[`hermes_cli/config.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/config.py) | CLI/TUI 路由、`ContextVar` Profile 隔离、`.env` 写保护 |
| 持久化底座 | [`persistence/sqlite/_schema_ddl.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/persistence/sqlite/_schema_ddl.py) | WAL 表结构、会话谱系、双 FTS5 与多进程协调表 |
| 核心引擎 | [`run_agent.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/run_agent.py)、[`agent/conversation_loop.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/conversation_loop.py)、[`agent/system_prompt.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/system_prompt.py) | 14 Mixin 组合、Phase 主循环、三层冻结提示词 |
| 协议与优化 | [`hermes_cli/runtime_provider.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/runtime_provider.py)、[`agent/prompt_caching.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/prompt_caching.py)、[`agent/context_compressor.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/context_compressor.py) | 五协议适配、4 断点缓存与 5m/1h 自适应、上下文压缩 |
| 工具与沙箱 | [`tools/registry.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/registry.py)、[`terminal_backends/environment.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/terminal_backends/environment.py)、[`terminal_backends/backends.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/terminal_backends/backends.py) | Toolset 过滤、BM25 延迟发现、8 类终端后端 |
| 记忆与自学习 | [`tools/memory_tool.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/memory_tool.py)、[`tools/session_search_tool.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/session_search_tool.py)、[`tools/skills_tool.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/skills_tool.py)、[`agent/background_review.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/background_review.py) | 长期记忆、零 LLM 跨会话检索、技能披露与后台复盘 |
| 多通道与扩展 | [`gateway/run.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/run.py)、[`gateway/stream_consumer.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/stream_consumer.py)、[`hermes_cli/plugins.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/hermes_cli/plugins.py)、[`tools/mcp/manager.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/tools/mcp/manager.py) | 128 槽 LRU 网关、渐进流式编辑、四级插件与 MCP 熔断 |
| 安全与审批 | [`approval/gate.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/approval/gate.py)、[`approval/smart.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/approval/smart.py)、[`agent/redact.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/agent/redact.py)、[`gateway/pairing.py`](https://github.com/NousResearch/hermes-agent/blob/v1.0.0/gateway/pairing.py) | Guardian LLM 审批、导入期冻结开关、出站脱敏与配对码 |
