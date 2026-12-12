---
title: "Uses"
description: "phenix3443's workstations, ergonomic desk peripherals, audio & reading gear, Home-Lab cluster, AI coding toolchain, and blog stack."
layout: single
reward: false
comment: true
show_lastmod: false
reading_time: false
---

Inspired by [uses.tech](https://uses.tech/), this page documents the computers, ergonomic peripherals, audio/reading gear, Home-Lab infrastructure, and software stack I rely on every day.

## Primary Workstations

| Device | Specs | Role |
| --- | --- | --- |
| **MacBook Pro (M4 Pro)** | 14-core M4 Pro · 48 GB Unified Memory · 2 TB SSD | Primary mobile workstation for daily coding, architecture design, and remote ops |
| **MacBook Pro (2021 M1 Max)** | 10-core CPU · 32-core GPU · 32 GB Unified Memory · 1 TB SSD | Secondary mobile workstation |
| **Mac mini (2018 Intel)** | Intel Core i7-8700B (6C/12T) · 32 GB RAM · 1 TB SSD | Secondary macOS host and CI build runner |

## Desk & Ergonomic Peripherals

Most of my desk choices optimize for long coding sessions and wrist/neck comfort.

- **Monitors & Mounts**
  - **Dell U3219Q (32" 4K)** + **Dell U2720Q (27" 4K)**: Dual 4K setup with USB-C single-cable connectivity
  - **Ergotron 45-509-224 Dual-Monitor Arm** + **LX Extension Arm**: Keeps the desk clear and adjusts height effortlessly
- **Keyboards**
  - **Kinesis Advantage** & **Kinesis Advantage 2** (Cherry MX Red): Contoured split ergonomic daily drivers
  - **HHKB Professional 2 Type-S** (modded with Dual Mode Controller) & **HHKB Professional BT**: Compact Topre favorites with acrylic dust cover
  - **Microsoft Universal Foldable Keyboard**: Ultralight travel backup
- **Mice**
  - **Logitech MX Vertical**: Reduces forearm pronation during long sessions
  - **Logitech MX Master 3**: Main desktop mouse
  - **Logitech MX Anywhere 3**: Portable travel mouse
- **Desk, Seating & Power**
  - **Loctek IE3 Standing Desk** + **Pineapple Zebra Cushion**: Alternating between sitting and standing
  - **Anker 737 120W GaN Charger Kit** · **Baseus 65W GaN Charger** · **Philips USB-C Hub**

## Audio, Reading & Mobile Gear

- **Headphones, Speakers & DACs**
  - **Sony WH-1000XM4**: Go-to over-ear ANC headphones for deep work and travel
  - **Apple AirPods Pro (2nd gen)** · **AirPods (3rd gen)**: Daily commute and calls
  - **B&O Beosound A1 Gen 2** (Black Anthracite Limited Edition & Silver): Compact Bluetooth speakers
  - **Creative Sound Blaster X4** & **Jump-K1 USB DAC**: External desktop audio interfaces
- **Tablets & E-Readers**
  - **iPad Pro 12.9" (5th gen)** with Magic Keyboard & Apple Pencil (2nd gen) for reading papers and sketching architectures
  - **Kindle Oasis 2 (32 GB)** · **Kindle Paperwhite**: Distraction-free long-form reading
- **Gaming & Fitness**
  - **Nintendo Switch (JP) + Ring Fit Adventure**: Indoor cardio between coding blocks

## Home-Lab & Self-Hosted Infrastructure

### Local Nodes

| Node | Hardware Specs | OS & Role |
| --- | --- | --- |
| **Mac mini (M4 Pro)** | 12-core M4 Pro (8P + 4E) · 24 GB RAM · 500 GB internal + 7 TB external NVMe | macOS + Lima VM hosting the production home K3s cluster |
| **Intel NUC 10 (NUC10i7FNH)** | Intel Core i7-10710U (6C/12T) · Corsair 32 GB DDR4-2666 · Samsung 970 EVO Plus 1 TB | Ubuntu LTS running monitoring probes, metrics exporters, and persistent Linux services |
| **AZW EQ (N100)** | Intel N100 (4C/4T) · 16 GB RAM · Samsung 970 EVO Plus 1 TB · Dual Intel I225-V NICs | Windows 11 low-power mini PC and Windows CI runner |
| **Raspberry Pi 5 (Model B)** | ARM Cortex-A76 Quad-Core · 8 GB RAM · Samsung 970 EVO 1 TB | Debian for lightweight always-on services and edge experiments (alongside an older Raspberry Pi 4B) |

### External & Archive Storage

- **Production NVMe Array (7 TB)** passed through directly to the K3s Lima VM:
  - **Samsung SSD 980 PRO (1 TB)**: Core workloads and etcd snapshots
  - **Samsung SSD 970 EVO Plus (2 TB)**: Persistent application storage
  - **aigo NVMe SSD P7000D (2 TB)**: Bulk storage and image caches
  - **ZHITAI TiPlus7100 (2 TB)**: Archives and overflow capacity
- **Cold Backups**: **WD My Book 12 TB** desktop drive plus portable 500 GB / 1 TB drives

### Networking Gear

- **Fiber & Whole-Home Coverage**: Huawei OptiXstar FTTR (Fiber to the Room) primary/secondary ONTs
- **Wireless Routers**: Huawei Router BE3 Pro (Wi-Fi 7) & Ubiquiti AmpliFi HD Mesh Router kit
- **Core Switch**: FutureMatrix S1730S-L16PR-A (16-port Gigabit RJ45, PoE+ 125 W budget, fanless)

### Remote Cloud & CI Compute

- **Netcup Cloud Servers**: Staging K3s control plane, lightweight always-on services, and remote ops entry points
- **AMD EPYC Bare-Metal Host**: AMD EPYC 9354 (32C/64T) · ~1 TB RAM · NVMe RAID storage, running LXD VMs for staging K3s worker nodes and isolated Linux CI runner containers

## Development & AI Toolchain

- **Languages**: Go, Python, TypeScript / Node.js, Shell
- **Editor & Terminal**: VS Code (heavily using Remote SSH), Git, tmux
- **AI Coding Assistants**: Claude Code, Codex, and Antigravity for daily coding, source code analysis, code review, and multi-agent automation
- **Infrastructure & Automation**:
  - Containers & Orchestration: Kubernetes (K3s), Lima, LXD
  - Provisioning & Delivery: Ansible, Flux CD (GitOps), self-hosted GitHub Actions runners
  - Networking & Edge: Tailscale mesh VPN, Cloudflare (Workers, D1, Tunnel)

## Blog Stack

This site is built on open-source tools and free-tier edge services:

- **Static Site Generator**: [Hugo](https://gohugo.io/) with the [FixIt](https://fixit.lruihao.cn/) theme and native Chinese/English multilingual support
- **Hosting & Analytics**: GitHub Pages for static hosting, paired with a self-hosted Cloudflare Workers + D1 visitor counter
- **Comments**: [Giscus](https://giscus.app/) backed by GitHub Discussions
- **Quality & Visuals**: Custom HTML5 Canvas science-cosmos background, backed by Python linters and Playwright end-to-end regression tests

---

Feel free to drop a note in the [Guestbook](/en/guestbook/) or comment below if you want to compare ergonomic keyboards, desk setups, or Home-Lab topologies.
