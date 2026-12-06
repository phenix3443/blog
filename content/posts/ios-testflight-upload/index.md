---
title: "iOS 从零到上架 05｜上传与 TestFlight：把测试版交给别人安装"
description: "理解 Archive、上传处理、内部和外部 TestFlight 测试，按明确版本与构建号分发，并分清测试审核与正式商店审核。"
slug: ios-testflight-upload
date: 2026-12-06T12:05:00+08:00
draft: false
capitalize_titles: false
comment: false
toc: true
reward: false
math: false
series: [ios-app-release]
categories: [软件工程]
tags: ["ios", "testflight", "app-store-connect", "distribution"]
---

[系列目录](/ios-app-release/) · 官方规则核对：2026-12-06。

从 Xcode 装到自己手机，仍然要求你在电脑旁操作。想让朋友远程安装、更新并反馈，就需要一个合适的分发渠道。

TestFlight 是 Apple 的测试分发工具。它让别人测试你的 App，但不会因此把 App 正式放到公开商店。

<!--more-->

## 先创建商店里的应用记录

进入 App Store Connect 的“我的 App”，新增应用，选择平台、主要语言和匹配的 Bundle ID。名称用于展示，SKU 是你自定的内部编号，商店数字 Apple ID 则由 Apple 生成。

这条记录以后承载版本、构建、测试者、资料和审核历史。应用每次更新都复用它，不应每修一个问题就再创建一个同名 App。[新增应用记录](https://developer.apple.com/help/app-store-connect/create-an-app-record/add-a-new-app)说明了字段与权限要求。

创建记录不等于已经上传程序。此时后台可能只有一个名字和若干配置。

## 从工程生成可上传的归档

先核对 Target 中的 Bundle ID、版本号、构建号、Team 和分发配置。选择适合归档的设备目标，按当前 Xcode 的 Product → Archive 生成归档，再在 Organizer 中选择相应的 App Store Connect 分发方式，验证并上传。

归档（Archive）保留构建及符号等资料；导出的 IPA 是用于相应分发场景的应用包。模拟器产物不能直接作为商店安装包。某些流程直接从归档上传，不一定要先手工导出 IPA。

每次准备重新上传时增加构建号。例如修复首次测试的问题后使用 `1.0.0 (2)`，不要拿之前的 `1.0.0 (1)` 反复上传。Apple 按应用标识与包内版本等信息关联构建，见[上传构建说明](https://developer.apple.com/help/app-store-connect/manage-builds/upload-builds)。

## 上传成功以后还要等处理

上传工具成功，只证明传输流程完成。到 App Store Connect 的 TestFlight 中查找这次的版本和构建号，确认 Apple 已完成处理，查看是否还有出口合规或其他待处理提示。

```text
Xcode 归档完成
  → 上传完成
  → Apple 处理完成
  → 满足测试条件
  → 测试者可以安装
```

没有看到构建时，先核对账号、应用、版本和处理状态，不要立即重新构建十次。邮箱里的处理失败通知或后台具体错误，往往比上传进度条更有诊断价值。

## 内部和外部测试怎么选

内部测试面向具备相应应用访问权限的 App Store Connect 用户。外部测试面向受邀测试者或通过测试链接加入的人，不要求他们成为你的后台协作者。

不要为了省一次外部测试审核，给普通测试者分配商店管理权限。按最小必要权限安排协作，再选择对应测试渠道。[TestFlight 概览](https://developer.apple.com/help/app-store-connect/test-a-beta-version/testflight-overview/)解释了两类测试者的差别。

首次用于外部测试的构建需要经过 TestFlight 审核，后续构建也可能要求审核；测试审核和正式上架审核是不同环节。邀请前填写测试说明，告诉测试者要看什么，并提供必要的测试登录条件。

## 测试版也有有效期

TestFlight 的每个构建可测试 90 天。到期后需要分发新的可用构建，不能把测试链接当作永久给付费客户使用的正式产品交付方式。具体限制见 [TestFlight 官方说明](https://developer.apple.com/testflight/)。

测试者先安装 TestFlight，再接受邀请并安装你的 App。开发者检查的是构建可用状态；测试者看到的是安装与更新流程，最好两边都实际走一遍。

## 给测试者一个明确任务

对口袋清单，可以写：

> 本次测试版本为 1.0.0，构建号 2。请添加两条事项，完成其中一条，关闭后重新打开，再确认内容和完成状态。请反馈手机型号、系统版本、操作步骤和截图，截图中不要包含私人事项。

这比“帮我看看能不能用”更容易得到可行动反馈。若有后台，使用隔离测试账号与虚构数据，确保服务在测试期间可访问。

这一篇完成的标志是：你能在后台指认具体构建，受邀测试者能安装它，至少一条关键路径通过，并且发现的问题有复现记录。正式商店介绍和审核资料，留到下一篇准备。

---

[上一篇：04｜真机调试与测试：应用能打开以后还要检查什么](/posts/ios-testing-on-device/) · [下一篇：06｜准备商店资料：截图、多语言、隐私与审核账号](/posts/ios-store-listing-privacy/)
