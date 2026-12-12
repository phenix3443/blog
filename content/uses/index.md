---
title: "装备"
description: "phenix3443 的日常软硬件装备清单：主力开发机、Home-Lab 自托管集群、网络设备、AI 编程工具链与博客技术栈。"
layout: single
reward: false
comment: true
show_lastmod: false
reading_time: false
---

受 [uses.tech](https://uses.tech/) 启发，这里记录我日常写代码、搭服务和折腾基础设施用到的硬件设备、软件工具与技术栈。清单会随设备更新持续维护，所有规格均以实际在用设备为准。

## 主力开发设备

| 设备 | 核心配置 | 主要用途 |
| --- | --- | --- |
| **MacBook Pro（M4 Pro）** | 14 核 M4 Pro · 48 GB 统一内存 · 2 TB SSD | 主力移动开发机，日常编码、架构设计与远程运维 |
| **Mac mini（Intel）** | Intel Core i7-8700B（6 核 12 线程）· 32 GB 内存 · 1 TB SSD | macOS 辅助构建机与 CI Runner |
| **Dell OptiPlex 5080** | Intel Core i7-10700（8 核 16 线程）· 32 GB 内存 · 512 GB NVMe + 1 TB HDD | Linux 工作站、文件同步与日常实验 |

## Home-Lab 与自托管基础设施

### 本地节点

| 节点 | 硬件规格 | 系统与职责 |
| --- | --- | --- |
| **Mac mini（M4 Pro）** | 12 核 M4 Pro（8 性能核 + 4 能效核）· 24 GB 内存 · 内置 500 GB + 外置 7 TB NVMe | macOS + Lima 虚拟机，承载家庭生产 K3s 集群 |
| **Intel NUC 10（NUC10i7FNH）** | Intel Core i7-10710U（6 核 12 线程）· 32 GB 内存 · Samsung 970 EVO Plus 1 TB | Ubuntu LTS，运行监控探针、指标采集与常驻 Linux 服务 |
| **AZW EQ（N100）** | Intel N100（4 核 4 线程）· 16 GB 内存 · Samsung 970 EVO Plus 1 TB · 双 Intel I225-V 网口 | Windows 11，低功耗迷你主机与 Windows CI 构建节点 |
| **Raspberry Pi 5（Model B）** | ARM Cortex-A76 四核 · 8 GB 内存 · Samsung 970 EVO 1 TB | Debian，轻量常驻服务与边缘节点实验 |

### 生产外置存储（7 TB NVMe）

家庭生产节点通过外置 NVMe 阵列直通给 K3s 虚拟机，按用途分盘存放数据与 etcd 快照：

- **Samsung SSD 980 PRO（1 TB）**：核心数据与 etcd 快照
- **Samsung SSD 970 EVO Plus（2 TB）**：应用持久化存储
- **aigo NVMe SSD P7000D（2 TB）**：大体积数据与镜像缓存
- **ZHITAI TiPlus7100（2 TB）**：归档与扩展存储

### 网络设备

- **光纤入户与全屋覆盖**：华为 OptiXstar FTTR 光纤组网（主从光网络终端）
- **无线路由**：华为路由 BE3 Pro（支持 Wi-Fi 7）
- **核心交换机**：FutureMatrix S1730S-L16PR-A（16 个千兆电口、支持 PoE+ 125 W 供电、无风扇静音设计）

### 远端云节点与构建集群

- **Netcup 云主机**：承载测试环境 K3s 控制面、轻量常驻服务与远程运维入口
- **AMD EPYC 远端物理宿主机**：AMD EPYC 9354（32 核 64 线程）· 1 TB 级内存 · NVMe RAID 存储，通过 LXD 虚拟化划分测试 K3s 工作节点与多组 Linux CI Runner 容器

## 开发与 AI 工具链

- **主要语言**：Go、Python、TypeScript / Node.js、Shell
- **编辑器与终端**：VS Code（重度使用 Remote SSH 远程开发）、Git、tmux
- **AI 编程助手**：Claude Code、Codex、Antigravity，用于日常开发、源码分析、代码审查与多 Agent 自动化协作
- **基础设施与自动化**：
  - 容器与编排：Kubernetes（K3s）、Lima、LXD
  - 配置与交付：Ansible、Flux CD（GitOps）、GitHub Actions 自托管 Runner
  - 组网与边缘：Tailscale 网格组网、Cloudflare（Workers、D1、Tunnel）

## 博客技术栈

本站由以下开源与免费额度服务组合搭建：

- **静态站点生成**：[Hugo](https://gohugo.io/) + [FixIt](https://fixit.lruihao.cn/) 主题，支持原生中英双语
- **部署与统计**：GitHub Pages 静态托管，搭配自建 Cloudflare Workers + D1 实现同源访客与阅读量统计
- **评论与互动**：基于 GitHub Discussions 的 [Giscus](https://giscus.app/)
- **质量保障**：自研 HTML5 Canvas 科学星空背景，并通过 Python 校验脚本与 Playwright 端到端测试做全站回归检查

---

> 桌面外设（显示器、键盘、鼠标等）和常用效率软件清单会在后续陆续补全。如果你对其中的某套配置或 Home-Lab 方案感兴趣，欢迎去 [留言板](/guestbook/) 交流。
