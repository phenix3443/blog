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

手里刚有一个 App 的想法，或者刚开始学写代码，你可能想先把它装到自己手机上，以后再让别人从 App Store 下载。可真要往前走，中间要经过哪些环节、哪些地方需要花钱、容易卡在哪里，往往一时摸不清。

这篇是“从零到上架”系列的第一篇，先带你把全局理顺。读完它，你会带走一张从写代码到用户下载的完整路线图：每一步做什么、在哪个工具或后台完成、产出什么，具体操作留到后面几篇再展开。

在自己手机上试跑，和正式交给用户下载，其实是两个不同阶段。把应用想成一件准备售卖的商品，顺序一下就能分清：先在工坊里做出样品、自己试用，再贴上标签送去检验，通过后才摆上货架让顾客带走。

<!--more-->

## 先看清从工程到下载的路

从新建工程到用户下载，每一步产出的东西都不一样。在本地写好代码后，先在模拟器或真机上跑通，拿到的是供调试用的开发包；准备对外分发时，再用正式身份签名归档，得到的才是待上传的安装包。<!-- source: docs/research/ios-series-sources.md -->

![iOS 应用从本地开发、签名归档、上传处理到审核发布的路线，TestFlight 为可选测试。](ios-release-flow.svg)

安装包上传到 App Store Connect 后，不能立刻拿去提审，平台还要先完成后台处理。等状态走完处理阶段，这个构建才算真正进入后台，可以被后续步骤选用。<!-- source: docs/research/ios-series-sources.md -->

拿到已处理的构建后，可以按需安排 TestFlight 测试，请内部或外部人员提前试跑。这一步是可自行安排的验证环节，并非每款应用上架前都必须经过的门槛。<!-- source: docs/research/ios-series-sources.md -->

真正面向公众前，要在后台填妥商店页面资料，并把目标构建提交给正式审核。审核通过后，再按选定的发布方式上架，对应地区的用户才能在 App Store 搜到并下载。<!-- source: docs/research/ios-series-sources.md -->

## 两个后台，一个制作工具

新手常在几个网站和桌面软件间来回迷路，因为整条上架链路拆在三个地方：一个桌面工具，加两个职责不同的网页后台。

![Xcode 制作应用，Apple Developer 管理会员和签名资源，App Store Connect 管理测试与上架。](ios-release-tools.svg)

Xcode 是 Mac 上的制作工具，写代码、调试、签名和归档打包都在这里完成。刚起步时，免费账号就能用它学习开发，并通过 Personal Team 把应用装到自己设备上试跑。<!-- source: docs/research/ios-series-sources.md -->

Apple Developer 后台管的是会员资格和签名资源，包括证书、应用标识和描述文件。App Store Connect 后台则负责应用档案、构建管理、TestFlight 测试、审核与发布。<!-- source: docs/research/ios-series-sources.md -->

常规的商店分发需要加入 Apple Developer Program 会员计划。不过付费开通会员不会把 Xcode 换成“专业版”，也不会自动建好商店应用记录或完成上架，后续环节仍要逐项处理。<!-- source: docs/research/ios-series-sources.md -->

## 签名把身份、应用和设备连起来

模拟器直接跑在 Mac 上，通常不牵涉设备授权。一旦要把应用装到真机，系统就必须核对三件事：包是谁签的、对应哪个应用，以及眼前这台设备是否获准安装。<!-- source: docs/research/ios-series-sources.md -->

![开发证书与本机私钥配对，开发描述文件关联证书、App ID 和已登记设备，私钥不在描述文件中。](signing-chain.svg)

这套核对机制就是签名，由几个分工不同的部分配合完成。开发证书用来证明签名者身份，并且必须和保存在本机的私钥成对使用；单独拿到一份证书文件，不一定带着对应的私钥。<!-- source: docs/research/ios-series-sources.md -->

私钥只留在本机用来给安装包签名，并不包含在描述文件里。如果本机缺少对应私钥，靠重新下载描述文件无法修好签名报错（见 [Xcode 签名说明](https://help.apple.com/xcode/mac/current/en.lproj/dev8a2822e0b.html)）。

应用侧的身份由 App ID 标明，开发描述文件则把 App ID、开发证书和已登记测试设备的授权关系合在一处。这份设备名单只在开发签名阶段起作用，App Store 里的普通用户不需要提前登记设备。<!-- source: docs/research/ios-series-sources.md -->

Personal Team 是免费 Apple 账号在 Xcode 里用于自己设备测试的团队身份。用它安装测试应用时，对应的免费描述文件从签发起 7 天到期，之后需要重新构建并安装；到期的是这份描述文件，而不是 App Store 正式应用 7 天失效（见 [Apple 开发者账号说明](https://developer.apple.com/help/account/basics/about-your-developer-account)）。<!-- source: docs/research/ios-series-sources.md -->

日常开发在 Xcode 里打开自动签名，就能让工具代管开发描述文件，省去不少手工维护。但自动签名只负责管好签名资源，不能替代后面的正式提审流程。<!-- source: docs/research/ios-series-sources.md -->

## 同一个版本，可以有不同构建

把安装包传到后台前，先分清三个容易弄混的编号：Bundle ID、版本号和构建号。App Store Connect 靠这三项合在一起，才能唯一识别一个上传的构建。<!-- source: docs/research/ios-series-sources.md -->

![口袋清单的同一个 Bundle ID 下，版本 1.0.0 包含构建 1 和修复后的构建 2，正式更新使用新版本。](version-build.svg)

下面用虚构的教学例子“口袋清单”来演示，它不是实际已审核的产品。假设它的 Bundle ID 是 `com.example.pocketlist`，Xcode 工程里填的值必须和 App Store Connect 中登记的保持一致。<!-- source: docs/research/ios-series-sources.md -->

版本号是展示给用户的对外编号，比如首次准备发布的 1.0.0。构建号则用来区分同一版本里的不同安装包；只要重新归档上传，上传前就应把构建号往上递增。<!-- source: docs/research/ios-series-sources.md -->

按教学假设，口袋清单在 1.0.0 版本下先上传了构建 1；若随后修复问题再重新打包，再次上传就会成为同版本的构建 2。等以后发正式更新，再创建递增的新商店版本号并选用新构建。<!-- source: docs/research/ios-series-sources.md -->

Git 提交号只记录代码仓库里的历史状态，用来回溯改动，不能替代商店里的版本号或构建号。

## 上传之后，还要走过哪些状态

不少人以为 Xcode 提示上传完成，商店那边就会自动开始审核。其实上传前要先在 App Store Connect 建好应用记录（见 [App Store Connect 工作流](https://developer.apple.com/help/app-store-connect/get-started/app-store-connect-workflow/)），包传上去后还要先等后台处理完，才会出现在可选列表里。<!-- source: docs/research/ios-series-sources.md -->

![构建处理后准备资料并提交审核，被拒后修改重提，通过后按发布方式上架并核对目标地区可用状态。](review-release.svg)

构建处理完成后，可以先通过 TestFlight 分发测试。内部测试和外部测试规则不同：外部测试的首次构建需要审核，后续构建也可能再次审核，但这都不等于正式的 App Store 审核。<!-- source: docs/research/ios-series-sources.md -->

到了正式上架阶段，上传构建、准备商店资料、把构建加入待审提交，以及真正提交审核，都是彼此分开的操作。提交前还要确认审核所需的测试账号、后台服务或演示方式都能正常使用。<!-- source: docs/research/ios-series-sources.md -->

提交后状态变为 Waiting for Review，说明应用正在排队等待审查。审核没有固定时长，如果被拒，按审核反馈修改后再重新提交，重新进入审查队列。<!-- source: docs/research/ios-series-sources.md -->

审核通过后，应用未必马上对外开放，具体何时上架取决于你选的发布方式。三种常见方式的区别如下：<!-- source: docs/research/ios-series-sources.md -->

| 发布方式 | 审核通过后的状态 | 适用说明 |
| --- | --- | --- |
| 手动发布 | 进入 Pending Developer Release，等待开发者手动点击发布 | 适合需要配合公告或人工确认节奏的发布 |
| 通过后自动发布 | 审核通过后自动开始上架 | 适合没有固定时间点、希望尽快上架的发布 |
| 通过后且不早于指定时间发布 | 审核通过后，最早在指定时间上线，可能更晚 | 适合希望在某个时间点之后再开放的发布 |

等应用进入发布状态，也不要直接当成全球都能搜到，应到后台核对具体目标地区是否已显示为 Available。<!-- source: docs/research/ios-series-sources.md -->

## 第一次动手，先走最短的一段

刚入门时，不必第一天就把会员、证书和商店资料全部办齐。先把路切成三小段，用 Mac 和 Xcode 创建工程，在模拟器里把界面和基础功能跑起来，这样最容易拿到正反馈。<!-- source: docs/research/ios-series-sources.md -->

![先用 Mac 和 Xcode 跑通模拟器，再用免费账号做真机测试，确定分发后办理会员和商店资料。](first-run-route.svg)

程序在模拟器跑稳后，再用免费账号配合 Personal Team 做真机测试，验证实际设备上的表现。等确定要对外分发，再集中处理开发者计划会员资格和商店资料。<!-- source: docs/research/ios-series-sources.md -->

后面的系列文章会顺着这条路线逐步展开。你可以从[系列目录](/ios-app-release/)按顺序读，先看下一篇[账号与开发者计划](/posts/ios-developer-account/)，也可以直接按当下卡住的位置跳读：

- 初学整个上架流程：按系列顺序从头读，先搭好本地环境再走发布。
- 遇到真机安装、证书或描述文件报错：直接看第 03 篇。
- 构建已上传，卡在测试、审核或发布状态：从第 05 篇起往后读。
- 应用已上线，准备发新版或日常维护：看第 09 到 10 篇。

读完可以顺手自测一下：如果一个应用已经在真机上运行正常，又刚通过 Xcode 上传完成，离目标地区的用户在商店里下载到它，中间还隔着哪几步？

## 参考文档

- [About Your Developer Account（开发者账号基础）](https://developer.apple.com/help/account/basics/about-your-developer-account)
- [Program Enrollment（加入 Apple Developer Program）](https://developer.apple.com/help/account/membership/program-enrollment/)
- [Certificates Overview（证书概览）](https://developer.apple.com/help/account/certificates/certificates-overview)
- [Create a Development Provisioning Profile（创建开发描述文件）](https://developer.apple.com/help/account/provisioning-profiles/create-a-development-provisioning-profile)
- Xcode 帮助文档：[签名概览](https://help.apple.com/xcode/mac/current/en.lproj/dev1c7c2c67d.html)、[管理签名资产与私钥](https://help.apple.com/xcode/mac/current/en.lproj/dev8a2822e0b.html)、[归档与上传新构建](https://help.apple.com/xcode/mac/current/en.lproj/devba7f53ad4.html)
- [App Store Connect Workflow（App Store Connect 工作流）](https://developer.apple.com/help/app-store-connect/get-started/app-store-connect-workflow/)
- [Upload Builds（上传构建）](https://developer.apple.com/help/app-store-connect/manage-builds/upload-builds) 与 [Create a New Version（创建新版本）](https://developer.apple.com/help/app-store-connect/update-your-app/create-a-new-version)
- [TestFlight Overview（TestFlight 概览）](https://developer.apple.com/help/app-store-connect/test-a-beta-version/testflight-overview/) 与 [Invite External Testers（邀请外部测试者）](https://developer.apple.com/help/app-store-connect/test-a-beta-version/invite-external-testers/)
- [Overview of Submitting for Review（提交审核概览）](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/overview-of-submitting-for-review)
- [Select an App Store Version Release Option（选择发布方式）](https://developer.apple.com/help/app-store-connect/manage-your-apps-availability/select-an-app-store-version-release-option/)
- [App and Submission Statuses（应用与提交状态）](https://developer.apple.com/help/app-store-connect/reference/app-information/app-and-submission-statuses/)
