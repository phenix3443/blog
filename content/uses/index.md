---
title: "装备"
description: "phenix3443 的日常软硬件装备清单：主力开发机、人体工学外设、音频阅读设备、Home-Lab 自托管集群、AI 编程工具链与博客技术栈。"
layout: single
reward: false
comment: true
show_lastmod: false
reading_time: false
---

受 [uses.tech](https://uses.tech/) 启发，这里记录我日常写代码、搭服务、阅读与生活里用到的硬件设备、桌面外设、工具链和基础设施。清单会随设备更新持续维护。

## 主力开发设备

| 设备 | 核心配置 | 主要用途 |
| --- | --- | --- |
| **MacBook Pro（M4 Pro）** | 14 核 M4 Pro · 48 GB 统一内存 · 2 TB SSD | 主力移动开发机，日常编码、架构设计与远程运维 |
| **MacBook Pro（2021 M1 Max）** | 10 核 CPU · 32 核 GPU · 32 GB 统一内存 · 1 TB SSD | 备用移动开发机 |
| **Mac mini（2018 Intel）** | Intel Core i7-8700B（6 核 12 线程）· 32 GB 内存 · 1 TB SSD | macOS 辅助构建机与 CI Runner |

## 桌面与人体工学外设

长时间对着屏幕写代码，外设的选型几乎全部偏向人体工学与减负。

- **显示器与支架**
  - **Dell U3219Q（32 英寸 4K）** + **Dell U2720Q（27 英寸 4K）**：双 4K 屏搭配 Type-C 一线通
  - **爱格升（Ergotron）45-509-224 双屏支架** + **LX 支臂延长支架**：腾空桌面空间，方便随时调节高度和倾角
- **键盘**
  - **Kinesis Advantage** & **Kinesis Advantage 2**（红轴）：分体凹面人体工学主力键盘，久打不累腕
  - **HHKB Professional 2 Type-S**（改 Dual Mode Controller 双模主控）& **HHKB Professional BT**：静电容便携与主力替代，配亚克力防尘罩
  - **微软通用折叠键盘**：出门临时应急输入
- **鼠标**
  - **Logitech MX Vertical**：垂直握姿减少前臂旋前疲劳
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
- **平板与阅读**
  - **iPad Pro 12.9（第 5 代）**：配妙控键盘与 Apple Pencil（第 2 代），看论文、画架构草图
  - **Kindle Oasis 2（32 GB）** · **Kindle Paperwhite**：纯文字长读设备
- **娱乐与健身**
  - **Nintendo Switch（日版）+ 健身环大冒险**：居家有氧放松

## Home-Lab 与自托管基础设施

### 本地节点

| 节点 | 硬件规格 | 系统与职责 |
| --- | --- | --- |
| **Mac mini（M4 Pro）** | 12 核 M4 Pro（8 性能核 + 4 能效核）· 24 GB 内存 · 内置 500 GB + 外置 7 TB NVMe | macOS + Lima 虚拟机，承载家庭生产 K3s 集群 |
| **Intel NUC 10（NUC10i7FNH）** | Intel Core i7-10710U（6 核 12 线程）· 海盗船 32 GB DDR4 2666 · Samsung 970 EVO Plus 1 TB | Ubuntu LTS，运行监控探针、指标采集与常驻 Linux 服务 |
| **AZW EQ（N100）** | Intel N100（4 核 4 线程）· 16 GB 内存 · Samsung 970 EVO Plus 1 TB · 双 Intel I225-V 网口 | Windows 11，低功耗迷你主机与 Windows CI 构建节点 |
| **Raspberry Pi 5（Model B）** | ARM Cortex-A76 四核 · 8 GB 内存 · Samsung 970 EVO 1 TB | Debian，轻量常驻服务与边缘节点实验（另有早期 Raspberry Pi 4B） |

### 外置与归档存储

- **生产 NVMe 阵列（7 TB）**：四块外置固态硬盘直通给家庭生产 K3s 虚拟机
  - **Samsung SSD 980 PRO（1 TB）**：核心数据与 etcd 快照
  - **Samsung SSD 970 EVO Plus（2 TB）**：应用持久化存储
  - **aigo NVMe SSD P7000D（2 TB）**：大体积数据与镜像缓存
  - **ZHITAI TiPlus7100（2 TB）**：归档与扩展存储
- **冷备与移动硬盘**：**WD My Book 12 TB** 桌面备份盘，另有 500 GB / 1 TB 移动硬盘若干

### 网络设备

- **光纤入户与全屋覆盖**：华为 OptiXstar FTTR 光纤组网（主从光网络终端）
- **无线路由**：华为路由 BE3 Pro（支持 Wi-Fi 7）、UBNT AmpliFi HD 路由器套装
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

如果你对其中的某款外设、键盘手感或 Home-Lab 组网方案感兴趣，欢迎去 [留言板](/guestbook/) 或直接在下方评论交流。
