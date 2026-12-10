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

要用 TestFlight 分发，在管理上架与测试的 [App Store Connect 后台](https://appstoreconnect.apple.com/)的“我的 App”新增应用，选平台、主要语言和应用标识（Bundle ID，与 Xcode → TARGETS → App → Signing & Capabilities 中的标识一致）。名称用于展示，SKU 是自定的内部编号，如 `PocketList`，商店数字 Apple ID 由 Apple 生成。

这条记录以后承载版本、构建（一次打包的结果）、测试者、资料和审核历史。应用每次更新都复用它。[新增应用记录](https://developer.apple.com/help/app-store-connect/create-an-app-record/add-a-new-app)说明了字段与权限要求。



## 从工程生成可上传的归档

建好记录后，在 Xcode 左侧工程 → TARGETS 选 App（Target，即打包对象），在 General 核对 Version（对外版本号，如 `1.0.0`）、Build（同版打包序号，如 `1`），再按[签名配置说明](https://developer.apple.com/documentation/xcode/preparing-your-app-for-distribution)核对 Team（会员团队）及其[分发证书与描述文件](https://developer.apple.com/help/account/provisioning-profiles/create-an-app-store-provisioning-profile)。在顶部设备菜单选 Any iOS Device，用 Product → Archive 归档，从 Window → Organizer 管理归档，按 [App Store Connect 上传步骤](https://developer.apple.com/documentation/xcode/distributing-your-app-for-beta-testing-and-releases)选 TestFlight & App Store 分发，经[验证](https://help.apple.com/xcode/mac/current/en.lproj/dev37441e273.html)后上传。归档（Archive）保留构建及符号等资料；导出的 IPA 是用于相应分发场景的应用包。模拟器产物不能直接作为商店安装包。

每次准备重新上传时增加构建号。例如修复首次测试的问题后，将 `1.0.0 (1)` 更新为 `1.0.0 (2)` 再上传。Apple 按应用标识与包内版本等信息关联构建，见[上传构建说明](https://developer.apple.com/help/app-store-connect/manage-builds/upload-builds)。

## 上传成功以后还要等处理

传输完成后，到后台 TestFlight 查版本和构建号，确认处理完成，按[出口合规提示](https://developer.apple.com/help/app-store-connect/test-a-beta-version/provide-export-compliance-information-for-beta-builds/)填报加密使用情况，处理其他提示；找不到构建时，核对账号、应用、版本，再查该平台 Build Uploads 的处理状态。邮箱里的处理失败通知或后台具体错误，往往比上传进度条更有诊断价值。

```text
Xcode 归档完成
  → 上传完成
  → Apple 处理完成
  → 加入测试组，按需审核（见下节）
  → 测试者可以安装
```


## 内部和外部测试怎么选

内部测试面向具备相应应用访问权限的 App Store Connect 用户。外部测试面向受邀测试者或通过测试链接加入的人。按最小必要权限安排协作，再选择对应测试渠道。[TestFlight 概览](https://developer.apple.com/help/app-store-connect/test-a-beta-version/testflight-overview/)解释了两类测试者的差别。首次用于外部测试的构建需要经过 TestFlight 审核，后续构建也可能要求审核；测试审核和正式上架审核是不同环节。邀请前填写测试说明，告诉测试者要看什么，并提供必要的测试登录条件。

## 测试版也有有效期

TestFlight 的每个构建可测试 90 天。到期后需要分发新的可用构建。具体限制见 [TestFlight 官方说明](https://developer.apple.com/testflight/)。测试者先安装 TestFlight，再接受邀请并安装你的 App。开发者检查构建可用状态，测试者体验安装与更新流程，最好两边都实际验证一次。

## 给测试者一个明确任务

对口袋清单，可以写：

> 本次测试版本为 1.0.0，构建号 2。请添加两条事项，完成其中一条，关闭后重新打开，再确认内容和完成状态。请反馈手机型号、系统版本、操作步骤和截图，截图中不要包含私人事项。

这比“帮我看看能不能用”更容易收到能直接排查的反馈。若有后台，使用隔离测试账号与虚构数据，确保服务在测试期间可访问。受邀测试者装好应用并反馈后，在后台确认对应构建，核实至少一条关键路径通过，并记下问题复现记录。正式商店介绍和审核资料，留到下一篇准备。

---

[上一篇：04｜真机调试与测试：应用能打开以后还要检查什么](/posts/ios-testing-on-device/) · [下一篇：06｜准备商店资料：截图、多语言、隐私与审核账号](/posts/ios-store-listing-privacy/)
