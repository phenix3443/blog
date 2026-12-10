---
title: "iOS 从零到上架 00｜从零理解 iOS：一款 App 怎样走到用户手机上"
description: "建立 iOS 开发全流程地图：分清开发者账号、Xcode、签名、TestFlight、商店审核和发布，并找到适合零基础读者的学习顺序。"
slug: ios-release-roadmap
date: 2026-12-06T12:00:00+08:00
draft: false
capitalize_titles: false
comment: false
toc: true
reward: false
math: false
series: [ios-app-release]
categories: [软件工程]
tags: ["ios", "app-store", "xcode"]
---

手里刚有一个 App 的想法，或者刚开始学写代码，你可能想先把它装到自己手机上，以后再让别人从 App Store 下载。可真要上手的话，中间要经过哪些环节、哪些地方需要花钱、容易卡在哪里，往往一时摸不清。这篇是“从零到上架”系列的第一篇，先带你把全局理顺。读完它，你会清楚从写代码到用户下载的整条路线：每一步做什么、在哪个工具或后台完成、产出什么，具体操作留到后面几篇再展开。

在自己手机上试跑，和正式交给用户下载，是两个不同阶段。把应用想成一件准备售卖的商品，你就会豁然开朗：先在工坊里做出样品、自己试用，再贴上标签送去检验，通过后才摆上货架让顾客带走。

<!--more-->

## 先看清从写代码到上架的路

对照前面的比喻，三步正好对应真实的上架流程：“样品”是在自己手机上能运行的版本，“贴标签送检”是准备好资料并提交苹果审核，“摆上货架”则是在 App Store 上架。

先在本地开发：用 Mac 上的开发软件 Xcode 写代码，把应用装到自己的 iPhone 上试用并修改问题。准备交给别人下载时，在 Xcode 里给应用完成签名并打包。打包就是 Xcode 把这一版应用整理成能上传的安装包。<!-- source: docs/research/ios-series-sources.md -->打包后，把安装包上传到 App Store Connect，这是苹果管理应用测试和上架的网站。上传就是把电脑里的安装包发到苹果服务器。<!-- source: docs/research/ios-series-sources.md -->

安装包发上去后，苹果服务器会先自动检查和整理。等苹果服务器处理完，这一版安装包就会出现在 App Store Connect 的可选列表里，供后面的步骤选用。<!-- source: docs/research/ios-series-sources.md -->接着可以按需用 TestFlight 提前试跑。TestFlight 是苹果提供的测试工具，方便邀请内部成员或外部用户提前试用。<!-- source: docs/research/ios-series-sources.md -->

准备面向公众开放前，要在 App Store Connect 填好商店资料（包括图标、截图、介绍文字、价格和上架地区、隐私说明），再在后台为这次上架选好要发布的安装包并提交审核。<!-- source: docs/research/ios-series-sources.md -->App Store 按国家或地区分别上架，审核通过并发布后，对应国家或地区商店的用户就能搜到并下载（见 [管理应用上架地区](https://developer.apple.com/help/app-store-connect/manage-your-apps-availability/manage-availability-for-your-app-on-the-app-store)）。<!-- source: docs/research/ios-series-sources.md -->

![从本地开发、签名打包、上传与处理到提交审核和发布下载，TestFlight 是可选测试路线。](ios-release-flow.svg)

## 两个后台，一个制作工具

路线看清了，接着要知道每一步在哪儿做。整条流程拆在三个地方：一个装在 Mac 上的制作软件，加两个职责不同的苹果网页后台。Xcode 是 Mac 上制作应用的软件，写代码、排查运行问题、打包成安装包都在这里完成。刚起步时，用免费 Apple 账号（就是平时登录 iPhone 的 Apple ID）就能学开发，并把应用装到自己的手机上试跑。<!-- source: docs/research/ios-series-sources.md -->

Apple Developer 是苹果管理开发者会员资格的网站。开通付费会员，以及管理签名相关设置，都要在这个网站完成。<!-- source: docs/research/ios-series-sources.md -->App Store Connect 是管理应用上架的网站，用来给应用建立应用记录（也就是在 App Store Connect 登记的资料记录）；管理上传的安装包、安排 TestFlight 测试、提交审核和发布也都在这里完成。<!-- source: docs/research/ios-series-sources.md -->想把应用放到 App Store 让别人下载，需要加入苹果付费的开发者会员计划 Apple Developer Program。<!-- source: docs/research/ios-series-sources.md -->

![Xcode 制作应用，Apple Developer 管理会员和签名设置，App Store Connect 管理应用记录、测试和上架。](ios-release-tools.svg)

## 签名把身份、应用和设备连起来

这三个地方里，你最先打交道的是 Xcode。第一次把应用装上自己的手机，就会碰到签名：无论装到自己的 iPhone，还是提交到 App Store 上架，手机系统和苹果都要核验两件事：这个安装包来自谁、是否获准安装。这套核验来源和安装许可的机制叫签名，可以理解成给安装包盖上专属印章。<!-- source: docs/research/ios-series-sources.md -->Xcode 在制作和打包应用时会完成签名。把应用装到自己手机时，手机系统会核验签名与安装许可；上传安装包时，苹果服务器也会自动核验。这些自动核验确认来源和许可，能否上架由后面的人工审核决定（见 [Xcode 应用分发说明](https://developer.apple.com/documentation/xcode/distributing-your-app-for-beta-testing-and-releases.md)）。<!-- source: docs/research/ios-series-sources.md -->

![Xcode 给安装包签名，手机安装和上传苹果服务器时分别核验来源与安装许可。](signing-chain.svg)

用免费 Apple 账号把应用装到自己手机上时，测试版 7 天后会到期打不开，需要用 Xcode 重新制作并安装。这项 7 天期限只针对免费账号装在自己手机上的测试版（见 [Apple 开发者账号说明](https://developer.apple.com/help/account/basics/about-your-developer-account)）。<!-- source: docs/research/ios-series-sources.md -->日常开发时，在 Xcode 里打开自动签名就能处理签名设置。详细原理和签名报错排查，留到第 03 篇[《签名到底在做什么：证书、私钥、应用标识与描述文件》](/posts/ios-signing-explained/)再展开。<!-- source: docs/research/ios-series-sources.md -->

## 同一个版本，可以有不同安装包

签名回答的是“谁做的”。等你准备上传，苹果还要知道“这是哪个应用、哪一版”，这就要靠 Bundle ID、版本号和构建号。先说 Bundle ID：它是应用的唯一编号，要在把安装包传到 App Store Connect 前定好。Xcode 里填的编号必须和 App Store Connect 应用记录里登记的一致。<!-- source: docs/research/ios-series-sources.md -->下面用虚构的教学例子“口袋清单”来演示。假设它的示例 Bundle ID 是 `com.example.pocketlist`，这类编号通常用倒过来的域名，目的是保证全世界唯一。<!-- source: docs/research/ios-series-sources.md -->

除了 Bundle ID，每次打包还要填版本号和构建号。用户只看商店页面上的版本号；同一版本修小问题重新上传时，苹果靠构建号区分不同安装包，所以每次重新上传都要换一个新的构建号。<!-- source: docs/research/ios-series-sources.md -->按这个例子，口袋清单首次准备发布 `1.0.0` 版本时，先上传构建号 1 的安装包；修完问题重打再传，版本号仍是 `1.0.0`，构建号改成 2。以后发正式更新时，再把版本号升到 `1.1.0`，并上传新的安装包。<!-- source: docs/research/ios-series-sources.md -->

![口袋清单用 Bundle ID 识别应用，版本 1.0.0 下以构建号 1 和 2 区分安装包，正式更新升到 1.1.0。](version-build.svg)

## 上传之后，还要经过哪些步骤

编号和版本号都定好，就到了比喻里“贴标签送检”的那一步。上传前要先在 App Store Connect 建好应用记录（见 [App Store Connect 工作流](https://developer.apple.com/help/app-store-connect/get-started/app-store-connect-workflow/)）；安装包传上去后，还要等苹果服务器处理完，这一版安装包才会出现在 App Store Connect 的可选列表里。<!-- source: docs/research/ios-series-sources.md -->

安装包处理完成后，可以先通过 TestFlight 邀请人试跑：内部测试面向团队成员，外部测试面向团队以外的邀请用户。<!-- source: docs/research/ios-series-sources.md -->TestFlight 外部测试审核按苹果规范决定测试版能否交给团队以外的人试用，首次外部测试安装包需要审核，后续安装包也可能再次审核。正式上架审核则决定应用能否在 App Store 公开发布，两道审核分开进行（见 [App 审核指南](https://developer.apple.com/app-store/review/guidelines/)）。<!-- source: docs/research/ios-series-sources.md -->

到了正式上架阶段，上传安装包、填好商店资料、在后台为这次上架选好要发布的安装包，再点提交审核，这些是分开的操作。<!-- source: docs/research/ios-series-sources.md -->如果应用有登录功能，必须提供专门的审核测试账号，供审核员登录检查功能；配套的联网服务也要保持可用（见 [提交审核前检查](https://developer.apple.com/help/app-review/before-submitting-for-review/complete-review/)）。<!-- source: docs/research/ios-series-sources.md -->

App Store Connect 会用“状态”标明当前进度。提交后状态变为 Waiting for Review（等待审核），表示已进入队列排队审查。审核时长不固定；如果被拒，你会收到邮件通知，再到 App Store Connect 看具体反馈，改完重新提交排队（见 [回复审核消息](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/reply-to-app-review-messages/)）。<!-- source: docs/research/ios-series-sources.md -->审核通过后何时上架，取决于你选的发布方式。三种常见方式的区别如下：<!-- source: docs/research/ios-series-sources.md -->

| 发布方式 | 审核通过后的状态 | 适用说明 |
| --- | --- | --- |
| 手动发布 | 进入 Pending Developer Release（等待开发者手动发布），等你在 App Store Connect 点击发布 | 适合需要配合公告或人工确认节奏的发布 |
| 通过后自动发布 | 审核通过后自动开始上架 | 适合没有固定时间点、希望尽快上架的发布 |
| 通过后且不早于指定时间发布 | 审核通过后，最早在指定时间上线，可能更晚 | 适合希望在某个时间点之后再开放的发布 |

应用发布后只在你选定的国家或地区上架。App Store 按国家或地区设置可用性，用户看到的是其 Apple ID 所属国家或地区的商店，上线后应到 App Store Connect 核对目标地区是否已显示为 Available（已上线可下载）。<!-- source: docs/research/ios-series-sources.md -->

![安装包处理完成后选包并准备资料，提交排队和正式审核，被拒后修改再排队，通过后发布并核对目标地区可用性。](review-release.svg)

## 第一次动手，先走最短的一段

整条路上的环节都认识了。刚入门时，先把路分成三小步，按顺序走完最短的一段：<!-- source: docs/research/ios-series-sources.md -->

1. 用 Mac 和 Xcode 新建工程（存放代码和设置的应用项目），先在电脑上模拟手机运行，把界面和基本功能跑通。
2. 电脑上跑通后，用免费 Apple 账号通过 Xcode 装到自己的 iPhone 上，看应用在真实手机上的表现。
3. 确定要把应用交给别人安装或下载时，再集中办理 Apple Developer Program 会员资格，并到 App Store Connect 准备应用记录和商店资料。

后面的系列文章会顺着这条路线逐步展开。你可以从[系列目录](/ios-app-release/)按顺序读，先看下一篇[《注册开发者账号：免费、付费、个人和团队怎么选》](/posts/ios-developer-account/)，也可以按当下卡住的位置直接跳读：

- 初学整个上架流程：按系列顺序从头读，先在自己电脑上把应用跑起来再走发布。
- 遇到自己手机安装或签名报错：直接看第 03 篇[《签名到底在做什么：证书、私钥、应用标识与描述文件》](/posts/ios-signing-explained/)。
- 安装包已上传，卡在测试、审核或发布状态：从第 05 篇[《上传与 TestFlight：把测试版交给别人安装》](/posts/ios-testflight-upload/)读到第 08 篇[《首次提交审核：从准备资料到真正公开下载》](/posts/ios-app-review-release/)。
- 应用已上线，准备发新版或日常维护：看第 09 篇[《上架以后怎么更新：版本、数据迁移、逐步发布与故障处理》](/posts/ios-app-updates-maintenance/)和第 10 篇[《把发布流程自动化：Xcode、Fastlane、API 密钥和 CI 怎样配合》](/posts/ios-release-automation/)。

## 参考文档

- [About Your Developer Account（开发者账号基础）](https://developer.apple.com/help/account/basics/about-your-developer-account)
- [Program Enrollment（加入 Apple Developer Program）](https://developer.apple.com/help/account/membership/program-enrollment/)
- Xcode 帮助文档：[签名概览](https://help.apple.com/xcode/mac/current/en.lproj/dev1c7c2c67d.html)、[打包并上传新安装包](https://help.apple.com/xcode/mac/current/en.lproj/devba7f53ad4.html)、[应用分发说明](https://developer.apple.com/documentation/xcode/distributing-your-app-for-beta-testing-and-releases.md)
- [App Store Connect Workflow（App Store Connect 工作流）](https://developer.apple.com/help/app-store-connect/get-started/app-store-connect-workflow/)
- [Upload Builds（上传安装包）](https://developer.apple.com/help/app-store-connect/manage-builds/upload-builds) 与 [Create a New Version（创建新版本）](https://developer.apple.com/help/app-store-connect/update-your-app/create-a-new-version)
- [TestFlight Overview（TestFlight 概览）](https://developer.apple.com/help/app-store-connect/test-a-beta-version/testflight-overview/) 与 [Invite External Testers（邀请外部测试者）](https://developer.apple.com/help/app-store-connect/test-a-beta-version/invite-external-testers/)
- [App Review Guidelines（App 审核指南）](https://developer.apple.com/app-store/review/guidelines/) 与 [Complete Review Information（提交审核前检查）](https://developer.apple.com/help/app-review/before-submitting-for-review/complete-review/)
- [Overview of Submitting for Review（提交审核概览）](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/overview-of-submitting-for-review) 与 [Reply to App Review Messages（回复审核消息）](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/reply-to-app-review-messages/)
- [Select an App Store Version Release Option（选择发布方式）](https://developer.apple.com/help/app-store-connect/manage-your-apps-availability/select-an-app-store-version-release-option/) 与 [Manage Availability for Your App on the App Store（管理应用上架地区）](https://developer.apple.com/help/app-store-connect/manage-your-apps-availability/manage-availability-for-your-app-on-the-app-store)
- [App and Submission Statuses（应用与提交状态）](https://developer.apple.com/help/app-store-connect/reference/app-information/app-and-submission-statuses/)
