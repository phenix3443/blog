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

从 Xcode 装到自己手机，仍然要求你在电脑旁操作。想让朋友远程安装、更新并反馈，就需要一个合适的分发渠道。TestFlight 是 Apple 的测试分发工具。

<!--more-->

## 先创建商店里的应用记录

TestFlight 通过 [App Store Connect](https://appstoreconnect.apple.com/) 后台管理测试版：在“我的 App”新增应用，选平台、主要语言和应用标识（Bundle ID），与 Xcode 一致。名称用于展示，SKU 是你自定的内部编号，商店数字 Apple ID 则由 Apple 生成。这条记录保存版本、构建（每次打包的结果）、测试者、资料和审核历史，更新时复用。[新增应用记录](https://developer.apple.com/help/app-store-connect/create-an-app-record/add-a-new-app)说明了字段与权限要求。



## 从工程生成可上传的归档

建档后，在 Xcode 左侧点开工程（App 的代码和设置），从 TARGETS 选 App（应用目标），在 General 核对 Bundle ID、对外版本号与打包序号（构建号）。选所属付费开发者团队，按[分发签名设置](https://developer.apple.com/documentation/xcode/preparing-your-app-for-distribution)核对配置，设备选 Any iOS Device；用 Product → Archive 归档，在 Window → Organizer（归档管理）中按[分发步骤](https://developer.apple.com/documentation/xcode/distributing-your-app-for-beta-testing-and-releases)验证并上传。归档（Archive）保留构建及符号等资料；导出的 IPA 是用于相应分发场景的应用包。模拟器产物不能直接作为商店安装包。每次准备重新上传时增加构建号。例如修复首次测试的问题后，将 `1.0.0 (1)` 更新为 `1.0.0 (2)` 再上传。Apple 按应用标识与包内版本等信息关联构建，见[上传构建说明](https://developer.apple.com/help/app-store-connect/manage-builds/upload-builds)。

## 上传成功以后还要等处理

上传完成后，Apple 还要处理安装包。到 App Store Connect 的 TestFlight 中查找这次的版本和构建号，确认 Apple 已完成处理，查看是否还有出口合规或其他待处理提示。没有看到构建时，先核对账号、应用、版本和处理状态。邮箱里的处理失败通知或后台具体错误，往往比上传进度条更有诊断价值。

```text
Xcode 归档完成
  → 上传完成
  → Apple 处理完成
  → 满足测试条件
  → 测试者可以安装
```

## 内部和外部测试怎么选

内部测试面向有应用访问权限的 App Store Connect 用户，外部测试面向受邀或通过测试链接加入的人。按最小必要权限安排协作，选择测试渠道。[TestFlight 概览](https://developer.apple.com/help/app-store-connect/test-a-beta-version/testflight-overview/)解释了两类测试者的差别。首次外部测试的构建需经 TestFlight 审核，后续构建也可能需要；测试审核和正式上架审核分开进行。邀请前填写测试说明，告诉测试者要看什么，并提供必要的测试登录条件。

## 测试版也有有效期

TestFlight 的每个构建可测试 90 天。到期后需要分发新的可用构建。具体限制见 [TestFlight 官方说明](https://developer.apple.com/testflight/)。

测试者先安装 TestFlight，再接受邀请并安装你的 App。开发者检查构建可用状态，测试者体验安装与更新流程，最好两边都实际验证一次。

## 给测试者一个明确任务

对口袋清单，可以写：“本次测试版本为 1.0.0，构建号 2。请添加两条事项，完成其中一条，关闭后重新打开，再确认内容和完成状态。请反馈手机型号、系统版本、操作步骤和截图，截图中不要包含私人事项。”这样比“帮我看看能不能用”更容易得到可排查的反馈。若有后台，使用隔离测试账号与虚构数据，确保服务在测试期间可访问。受邀测试者装好应用并反馈后，在后台确认对应构建，核实至少一条关键路径通过，并记下问题复现记录。正式商店介绍和审核资料，留到下一篇准备。

---

[上一篇：04｜真机调试与测试：应用能打开以后还要检查什么](/posts/ios-testing-on-device/) · [下一篇：06｜准备商店资料：截图、多语言、隐私与审核账号](/posts/ios-store-listing-privacy/)
