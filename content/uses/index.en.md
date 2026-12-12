---
title: "Uses"
description: "phenix3443's hardware, Home-Lab cluster, networking gear, AI coding toolchain, and blog stack."
layout: single
reward: false
comment: true
show_lastmod: false
reading_time: false
---

Inspired by [uses.tech](https://uses.tech/), this page documents the hardware, Home-Lab infrastructure, developer tools, and software stack I use every day. Everything listed here reflects equipment actually running in my setup and is updated as things evolve.

## Primary Workstations

| Device | Specs | Role |
| --- | --- | --- |
| **MacBook Pro (M4 Pro)** | 14-core M4 Pro · 48 GB Unified Memory · 2 TB SSD | Primary mobile workstation for daily coding, architecture design, and remote ops |
| **Mac mini (Intel)** | Intel Core i7-8700B (6C/12T) · 32 GB RAM · 1 TB SSD | Secondary macOS host and CI build runner |
| **Dell OptiPlex 5080** | Intel Core i7-10700 (8C/16T) · 32 GB RAM · 512 GB NVMe + 1 TB HDD | Linux workstation, file syncing, and experiments |

## Home-Lab & Self-Hosted Infrastructure

### Local Nodes

| Node | Hardware Specs | OS & Role |
| --- | --- | --- |
| **Mac mini (M4 Pro)** | 12-core M4 Pro (8P + 4E) · 24 GB RAM · 500 GB internal + 7 TB external NVMe | macOS + Lima VM hosting the production home K3s cluster |
| **Intel NUC 10 (NUC10i7FNH)** | Intel Core i7-10710U (6C/12T) · 32 GB RAM · Samsung 970 EVO Plus 1 TB | Ubuntu LTS running monitoring probes, metrics exporters, and persistent Linux services |
| **AZW EQ (N100)** | Intel N100 (4C/4T) · 16 GB RAM · Samsung 970 EVO Plus 1 TB · Dual Intel I225-V NICs | Windows 11 low-power mini PC and Windows CI runner |
| **Raspberry Pi 5 (Model B)** | ARM Cortex-A76 Quad-Core · 8 GB RAM · Samsung 970 EVO 1 TB | Debian for lightweight always-on services and edge experiments |

### Production External Storage (7 TB NVMe)

Passed through directly to the K3s Lima VM for persistent workloads and etcd snapshots:

- **Samsung SSD 980 PRO (1 TB)**: Core workloads and etcd snapshots
- **Samsung SSD 970 EVO Plus (2 TB)**: Persistent application storage
- **aigo NVMe SSD P7000D (2 TB)**: Bulk storage and image caches
- **ZHITAI TiPlus7100 (2 TB)**: Archives and overflow capacity

### Networking Gear

- **Fiber & Whole-Home Coverage**: Huawei OptiXstar FTTR (Fiber to the Room) primary/secondary ONTs
- **Wireless Router**: Huawei Router BE3 Pro (Wi-Fi 7)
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

> Desk peripherals (monitors, keyboards, mice) and everyday productivity apps will be added over time. Feel free to drop a note in the [Guestbook](/en/guestbook/) if you want to compare Home-Lab setups or toolchains.
