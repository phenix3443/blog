---
title: "iOS 从零到上架 04｜真机调试与测试：应用能打开以后还要检查什么"
description: "把应用安装到 iPhone，理解配对、开发者模式和系统兼容性，建立从功能测试、故障定位到发布前验收的简单方法。"
slug: ios-testing-on-device
date: 2026-12-06T12:04:00+08:00
draft: false
capitalize_titles: false
comment: false
toc: true
reward: false
math: false
series: [ios-app-release]
categories: [软件工程]
tags: ["ios", "xcode", "testing", "iphone"]
---

[系列目录](/ios-app-release/) · 官方规则核对：2026-12-06。把应用装到手机上，可能遇到电脑模拟手机的工具（模拟器）里没有的白屏、键盘挡住输入框或切后台丢状态。真机测试的价值，是发现实际使用条件下的问题。这一篇把“装上手机”和“证明确实能用”分开处理。

<!--more-->

## 先确认手机与工具兼容

连手机前，记录 Mac 开发工具 Xcode、iPhone 系统及应用最低 iOS 版本，核对兼容性。版本兼容后再查业务代码。比如旧手机不能升级到最新系统，应用最低版本却设得更高，重新插线不能解决。反过来，过旧的 Xcode 也可能不支持刚升级的手机系统。查 [Xcode 支持矩阵](https://developer.apple.com/support/xcode/)比盲目重装工具更直接。模拟器可以帮助覆盖不同屏幕与系统，但不能完整复现真实设备性能、硬件和环境。[Apple 的运行说明](https://developer.apple.com/documentation/xcode/running-your-app-on-simulated-or-physical-devices)也要求用实际设备验证行为。

## 第一次连接手机

1. 确认兼容后，用数据线连接并解锁 iPhone，按提示信任电脑。按 [Xcode 运行说明](https://developer.apple.com/documentation/xcode/running-your-app-on-simulated-or-physical-devices)登录账号、选团队并启用自动签名。
2. 系统支持时，运行前通常需在“设置 → 隐私与安全 → 开发者模式”开启，重启并确认。入口可能在 Xcode 开始设备配对（建立调试连接）后出现；旧系统没有此开关可跳过。具体按[开发者模式文档](https://developer.apple.com/documentation/xcode/enabling-developer-mode-on-a-device)处理。这些要求针对开发调试。正常从 App Store 或 TestFlight 安装应用的用户，不应被要求照这套流程打开开发者模式。
3. 回到 Xcode，顶部选 iPhone，点 Run 安装运行。

## 用“口袋清单”写一份小测试表

装上手机后，把输入和预期写出来：

| 操作 | 预期结果 |
|---|---|
| 第一次打开 | 空列表有清楚说明，可以添加事项 |
| 输入空格后保存 | 不产生空白事项，并给出适当反馈 |
| 添加、完成、撤销、删除 | 每一步都作用在正确事项上 |
| 关闭后重新打开 | 已保存内容仍在 |
| 打开大字体、切深浅色 | 文字可读，关键操作不被遮挡 |
| 手机横竖屏切换 | 支持方向上文字、按钮可用；仅支持竖屏则保持竖屏 |
| 切后台、锁屏、恢复 | 状态可恢复，不无限停在加载中 |

联网时[模拟](https://developer.apple.com/videos/play/wwdc2018/417/)断网、超时（等待过久）、登录过期、地址写错、权限不足，检查报错与恢复。
测试时既用一台目标老设备，也覆盖较新的系统环境。支持范围越广，验证成本越高；最低系统版本是产品承诺，要按验证结果选择。

## 三层测试分别解决什么

有了测试表，按[创建与运行说明](https://developer.apple.com/documentation/xcode/adding-tests-to-your-xcode-project)写**单元测试**，验证拒绝空白标题、事项排序等小段逻辑。**界面测试**模拟操作路径，例如添加后能否找到新事项。**人工真机验收**检查键盘、可读性、操作反馈等实际体验。三者互相补充。自动测试通过后，仍要人工检查键盘遮挡等体验；每次改动后也要重新验证。Xcode 的测试能力见[测试入门](https://developer.apple.com/documentation/xcode/testing-your-apps-in-xcode)。可以先用自动测试和人工验收覆盖最关键的“新增 → 保存 → 重启 → 读取”，再按风险补测试。

## 遇到白屏，按证据排查

安装时[记录版本与安装包编号](https://developer.apple.com/documentation/xcode/preparing-your-app-for-distribution)；白屏时核对、重现步骤，在 Xcode 底部看日志。用系统组件写的原生界面，查启动或画页面的报错；网页应用用 [Safari 检查器](https://developer.apple.com/documentation/safari-developer-tools/inspecting-ios)查页面加载、脚本错误、页面跳转与网络请求。网页地址里的 `localhost` 指当前设备自身，手机用它访问的是手机自己。开发环境能访问的内网地址，也不代表审核员或客户能够访问。排查生产问题时，应先确认请求有没有发出、失败在哪一层。应用卡住时记录时间、版本、操作和完整错误，保留必要且脱敏的日志。调大超时或反复重试也许能暂时缓解，但不能当作已经找到了原因。

## 发布前做一次脱离调试器的检查

从 Xcode 启动后，断开调试器单独打开，检查冷启动和恢复。进入 TestFlight 阶段后，还要验收实际分发的构建，因为它的签名、优化和环境可能与本地调试不同。调试期间可以临时延长自动锁屏时间；结束后恢复，避免长时间亮屏和无意暴露数据。测试记录只保留必要设备信息，不公开设备唯一标识。这一阶段的交付是可复现的结果：在哪个构建、哪台设备和哪版系统上，执行哪些步骤，看到了什么。它会成为下一篇分发测试版本的依据。

---

[上一篇：03｜签名到底在做什么：证书、私钥、应用标识与描述文件](/posts/ios-signing-explained/) · [下一篇：05｜上传与 TestFlight：把测试版交给别人安装](/posts/ios-testflight-upload/)
