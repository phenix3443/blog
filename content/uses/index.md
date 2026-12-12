---
title: "装备"
description: "phenix3443 的日常软硬件装备清单：主力开发机与本地主机、人体工学外设、音频阅读设备、Home-Lab 基础设施、AI 编程工具链与博客技术栈。"
layout: single
reward: false
comment: true
show_lastmod: false
reading_time: false
---

受 [uses.tech](https://uses.tech/) 启发，这里记录我日常写代码、搭服务、阅读与生活里用到的硬件设备、桌面外设、工具链和基础设施。清单会随设备更新持续维护。

## 电脑与主机

| 设备 | 核心配置 | 系统与主要用途 |
| --- | --- | --- |
| **MacBook Pro（M4 Pro）** | 14 核 M4 Pro · 48 GB 统一内存 · 2 TB SSD | macOS，主力移动开发机，日常编码、架构设计与远程运维 |
| **Mac mini M4 Pro（mini-m4）** | 12 核 M4 Pro（8 性能核 + 4 能效核）· 24 GB 内存 · 内置 500 GB + 外置 7 TB NVMe | macOS + Lima 虚拟机，家庭生产 K3s 集群宿主机 |
| **Intel NUC 10（nuc）** | NUC10i7FNH · Intel Core i7-10710U（6 核 12 线程）· 海盗船 32 GB DDR4 2666 · Samsung 970 EVO Plus 1 TB | Ubuntu LTS，监控探针、指标采集与常驻 Linux 服务 |
| **零刻 EQ12（eq）** | Intel N100（4 核 4 线程）· 16 GB 内存 · Samsung 970 EVO Plus 1 TB · 双 Intel I225-V 网口 | Windows 11，低功耗迷你主机与 Windows CI 构建节点 |
| **Mac mini 2018（mini）** | Intel Core i7-8700B（6 核 12 线程）· 32 GB 内存 · 1 TB SSD | macOS，辅助构建机与 macOS CI Runner |

## 桌面与人体工学外设

长时间对着屏幕写代码，外设的选型几乎全部偏向人体工学与减负。

- **显示器与支架**
  - **Dell U4320Q（43 英寸 4K）** + **Dell U3219Q（32 英寸 4K）**：双 4K 屏搭配 Type-C 一线通
  - **爱格升（Ergotron）45-509-224 双屏支架** + **LX 支臂延长支架**：腾空桌面空间，方便随时调节高度和倾角
- **键盘**
  - **Kinesis Advantage** & **Kinesis Advantage 2**（红轴）：分体凹面人体工学主力键盘，久打不累腕
  - **HHKB Professional 2 Type-S**（改 Dual Mode Controller 双模主控）& **HHKB Professional BT**：静电容便携与主力替代，配亚克力防尘罩
  - **微软通用折叠键盘**：出门临时应急输入
- **鼠标**
  - **Logitech MX Master 3**：桌面主力办公鼠
  - **Logitech MX Anywhere 3**：外出便携鼠
- **桌椅与供电**
  - **乐歌（Loctek）IE3 升降电脑桌** + **菠萝斑马坐垫**：坐站交替办公
  - **Anker 737 120W 氮化镓充电套装** · **倍思 65W 氮化镓充电器** · **飞利浦 Type-C 扩展坞**

## 音频、阅读与移动设备

- **耳机与音箱**
  - **Sony WH-1000XM4**：主力头戴降噪耳机，专注写代码与差旅必备
  - **Apple AirPods Pro（第 2 代）** · **AirPods（第 3 代）**：日常通勤与会议沟通
  - **B&O Beosound A1 Gen 2**（氧气黑限量版 & 银色）：桌面与居家蓝牙音箱
  - **Creative Sound Blaster X4** & **跳羚 K1 外置声卡**：桌面音频输出与声场扩展
- **阅读**
  - **Kindle Oasis 2（32 GB）** · **Kindle Paperwhite**：纯文字长读设备
- **娱乐与健身**
  - **Nintendo Switch（日版）+ 健身环大冒险**：居家有氧放松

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

关于 Home-Lab 的存储阵列、网络拓扑与远端集群演进，详见 [家庭服务——架构设计篇]({{< ref "posts/home/services-guide" >}})。如果你对其中的某款外设、键盘手感或组网方案感兴趣，欢迎去 [留言板](/guestbook/) 或直接在下方评论交流。
