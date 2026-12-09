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

## 先看清从写代码到上架的路

对照前面的比喻，三步正好对应真实的上架流程：“样品”是在自己手机上能运行的版本，“贴标签送检”是准备好资料并提交苹果审核，“摆上货架”则是在 App Store 上架。

具体走起来，先用 Mac 上的开发软件 Xcode 写代码，把应用装到自己的 iPhone 上试用并修改问题。准备交给别人下载时，再打包成安装包，也就是能装进手机的程序文件。<!-- source: docs/research/ios-series-sources.md -->

![从写代码、自己手机试用到打包、上传、苹果审核和商店下载，邀请试用是可选步骤。](ios-release-flow.svg)

打包完成后，要把安装包上传到 App Store Connect，也就是苹果管理应用测试和上架的网页后台。上传指的就是把电脑里的安装文件发到苹果服务器。<!-- source: docs/research/ios-series-sources.md -->

安装包发上去不能立刻提交审核，苹果服务器会先自动检查和整理它，这一步叫后台处理。等后台处理完，这一版安装包才算进入后台，供后面的步骤选用。<!-- source: docs/research/ios-series-sources.md -->

接着可以按需用 TestFlight 提前试跑。TestFlight 是苹果提供的测试工具，方便邀请内部成员或外部用户提前试用；它属于可选步骤，不是每款应用上架前都必须走的环节。<!-- source: docs/research/ios-series-sources.md -->

准备面向公众开放前，要在后台填好商店页面资料，并把选好的安装包提交苹果审核。审核通过后，再按选定的方式发布，对应地区的用户就能在 App Store 搜到并下载。<!-- source: docs/research/ios-series-sources.md -->

## 两个后台，一个制作工具

新手常在几个网站和电脑软件间迷路，因为整条上架流程拆在三个地方：一个装在 Mac 上的制作软件，加两个职责不同的网页后台。

![Xcode 用来写代码和打包，Apple Developer 管会员和开发授权，App Store Connect 管测试与上架。](ios-release-tools.svg)

Xcode 是 Mac 上制作应用的软件，写代码、查找并修正运行问题、把程序打包成安装文件，都在这里完成。刚起步时，免费 Apple 账号就能用它学开发，并把应用装到自己的 iPhone 上试跑。<!-- source: docs/research/ios-series-sources.md -->

Apple Developer 是苹果管理开发者会员资格和开发授权的网页后台。当你准备开通官方会员，或处理身份授权相关的设置时，都要到这个网站操作。<!-- source: docs/research/ios-series-sources.md -->

App Store Connect 则是管应用上架的网页后台，负责建立应用档案、管理上传的安装包、安排 TestFlight 测试，以及提交审核和发布。<!-- source: docs/research/ios-series-sources.md -->

想把应用放到 App Store 让别人下载，需要加入苹果付费的开发者会员计划 Apple Developer Program。但开通会员不会把 Xcode 换成“专业版”，也不会自动建好商店档案或完成上架，后续步骤仍要逐项处理。<!-- source: docs/research/ios-series-sources.md -->

## 签名把身份、应用和设备连起来

在 Mac 上，可以先用模拟器试跑应用；模拟器是在电脑上模拟手机运行环境的工具，通常不牵涉设备授权。可一旦要把应用装到自己的 iPhone 上，系统就必须核对三件事：安装包是谁签的、对应哪款应用、这台手机是否获准安装。<!-- source: docs/research/ios-series-sources.md -->

这套核对机制叫签名，相当于给安装包加上可核验的身份标记。用来证明开发者身份的凭证叫开发证书，它必须和一份叫私钥的秘密数据成对使用，才能给安装包签名。<!-- source: docs/research/ios-series-sources.md -->

应用这边的身份由 App ID 标明，用来在苹果后台区分不同应用。开发描述文件则是一份授权文件，把 App ID、开发证书和已登记测试设备的名单合在一处。这份设备名单只在开发测试时生效，App Store 里的普通用户不需要提前登记设备。<!-- source: docs/research/ios-series-sources.md -->

单拿一份开发证书文件，不一定带着对应的私钥；私钥用来给安装包签名，并不包含在描述文件里。如果当前电脑缺少对应私钥，只重新下载描述文件无法修好签名出错（见 [Xcode 签名说明](https://help.apple.com/xcode/mac/current/en.lproj/dev8a2822e0b.html)）。<!-- source: docs/research/ios-series-sources.md -->

![开发证书和私钥配对签名，开发描述文件把应用身份、证书和获准测试的手机关联起来。](signing-chain.svg)

Personal Team 是免费 Apple 账号在 Xcode 里给自己设备测试时用的团队身份。用它安装测试应用时，对应的免费描述文件从签发起 7 天到期，之后需要重新制作并安装测试版本；到期的是这份描述文件，而不是 App Store 正式应用 7 天失效（见 [Apple 开发者账号说明](https://developer.apple.com/help/account/basics/about-your-developer-account)）。<!-- source: docs/research/ios-series-sources.md -->

日常开发时，在 Xcode 里打开自动签名，就能让软件代管这些开发描述文件，省去不少手工维护。但自动签名只负责管理签名文件，不能替代后面的正式提交审核流程。<!-- source: docs/research/ios-series-sources.md -->

## 同一个版本，可以有不同安装包

把安装包传到后台前，要先分清三个编号：Bundle ID 是系统识别这款应用的唯一编号，版本号是给用户看的对外编号，构建号用来区分同一版本下的不同安装包。后台靠这三项合在一起，才能唯一认出你上传的每一个安装包。<!-- source: docs/research/ios-series-sources.md -->

![口袋清单用 Bundle ID 识别应用，版本 1.0.0 下的安装包以构建号 1 和 2 区分，正式更新使用新版本。](version-build.svg)

下面用虚构的教学例子“口袋清单”来演示，它不是实际审核过的产品。假设它的 Bundle ID 是 `com.example.pocketlist`，Xcode 项目里填的编号必须和 App Store Connect 中登记的保持一致。<!-- source: docs/research/ios-series-sources.md -->

版本号展示在商店页面上，比如首次准备发布的 1.0.0。如果发现问题需要重新打包再传，版本号可以不变，但上传前要把构建号往上增加，用来区分这一版本里的不同安装包。<!-- source: docs/research/ios-series-sources.md -->

按这个教学例子，口袋清单在 1.0.0 版本下先上传了编号为 1 的安装包；如果随后修复问题重新打包，再次上传就会成为同版本的 2 号安装包。等以后发正式更新，再创建更大的新商店版本号并选用新安装包。<!-- source: docs/research/ios-series-sources.md -->

## 上传之后，还要经过哪些步骤

不少人以为 Xcode 提示上传完成，苹果就会自动开始审核。其实上传前要先在 App Store Connect 建好应用记录，也就是给这款应用建立后台档案（见 [App Store Connect 工作流](https://developer.apple.com/help/app-store-connect/get-started/app-store-connect-workflow/)）；安装包传上去后还要等后台处理完，才会出现在可选列表里。<!-- source: docs/research/ios-series-sources.md -->

![安装包处理完成后准备资料并提交苹果审核，被拒后修改再提交，通过后发布并核对目标地区是否可下载。](review-release.svg)

安装包处理完成后，可以先通过 TestFlight 邀请人试跑。其中内部测试面向团队内部成员，外部测试面向团队以外的邀请用户；外部测试的首次安装包需要苹果审核，后续安装包也可能再次审核，但这都不等于正式的 App Store 上架审核。<!-- source: docs/research/ios-series-sources.md -->

到了正式上架阶段，上传安装包、准备商店资料、把安装包加入这次待审核的提交，以及真正提交苹果审核，都是分开的操作。提交前还要确认审核测试账号（供审核人员登录并检查功能的账号）、配套的联网服务或演示方式都能正常使用。<!-- source: docs/research/ios-series-sources.md -->

后台会用“状态”显示应用当前进行到哪一步。提交后状态变为 Waiting for Review（等待审核），说明应用正在排队等待审查。审核没有固定时长；如果被拒，按审核反馈修改后再重新提交，重新排队审查。<!-- source: docs/research/ios-series-sources.md -->

审核通过后，应用未必马上对外开放，具体何时上架取决于你选的发布方式。三种常见方式的区别如下：<!-- source: docs/research/ios-series-sources.md -->

| 发布方式 | 审核通过后的状态 | 适用说明 |
| --- | --- | --- |
| 手动发布 | 进入 Pending Developer Release（等待开发者手动发布），等你在后台点击发布 | 适合需要配合公告或人工确认节奏的发布 |
| 通过后自动发布 | 审核通过后自动开始上架 | 适合没有固定时间点、希望尽快上架的发布 |
| 通过后且不早于指定时间发布 | 审核通过后，最早在指定时间上线，可能更晚 | 适合希望在某个时间点之后再开放的发布 |

等应用开始发布，也不要直接当成全球都能搜到，应到后台核对目标地区是否已显示为 Available（已上线可下载）。<!-- source: docs/research/ios-series-sources.md -->

## 第一次动手，先走最短的一段

刚入门时，不必第一天就把会员、证书和商店资料全部办齐。先把路切成三小段：先用 Mac 和 Xcode 新建工程（也就是创建存放代码和设置的应用项目），在电脑上的模拟器里让界面和基本功能正常运行，这样最容易拿到正反馈。<!-- source: docs/research/ios-series-sources.md -->

![先在电脑模拟的手机里运行应用，再用免费账号装到自己的 iPhone 测试，确定要交给别人时办理会员和商店资料。](first-run-route.svg)

程序在模拟器里运行稳定后，再用免费账号配合前面提到的 Personal Team 装到自己的 iPhone 上测试，看看实际手机上的表现。等确定要把应用交给别人安装或下载，再集中办理开发者会员资格和商店资料。<!-- source: docs/research/ios-series-sources.md -->

后面的系列文章会顺着这条路线逐步展开。你可以从[系列目录](/ios-app-release/)按顺序读，先看下一篇[账号与开发者计划](/posts/ios-developer-account/)，也可以按当下卡住的位置直接跳读：

- 初学整个上架流程：按系列顺序从头读，先在自己电脑上把应用跑起来再走发布。
- 遇到自己手机安装、证书或描述文件出错：直接看第 03 篇。
- 安装包已上传，卡在测试、审核或发布状态：从第 05 篇起往后读。
- 应用已上线，准备发新版或日常维护：看第 09 到 10 篇。

读完可以顺手自测一下：如果一个应用已经在自己的 iPhone 上运行正常，又刚通过 Xcode 上传完成，离目标地区的用户在商店里下载到它，中间还隔着哪几步？

## 参考文档

- [About Your Developer Account（开发者账号基础）](https://developer.apple.com/help/account/basics/about-your-developer-account)
- [Program Enrollment（加入 Apple Developer Program）](https://developer.apple.com/help/account/membership/program-enrollment/)
- [Certificates Overview（证书概览）](https://developer.apple.com/help/account/certificates/certificates-overview)
- [Create a Development Provisioning Profile（创建开发描述文件）](https://developer.apple.com/help/account/provisioning-profiles/create-a-development-provisioning-profile)
- Xcode 帮助文档：[签名概览](https://help.apple.com/xcode/mac/current/en.lproj/dev1c7c2c67d.html)、[管理签名文件与私钥](https://help.apple.com/xcode/mac/current/en.lproj/dev8a2822e0b.html)、[打包并上传新安装包](https://help.apple.com/xcode/mac/current/en.lproj/devba7f53ad4.html)
- [App Store Connect Workflow（App Store Connect 工作流）](https://developer.apple.com/help/app-store-connect/get-started/app-store-connect-workflow/)
- [Upload Builds（上传安装包）](https://developer.apple.com/help/app-store-connect/manage-builds/upload-builds) 与 [Create a New Version（创建新版本）](https://developer.apple.com/help/app-store-connect/update-your-app/create-a-new-version)
- [TestFlight Overview（TestFlight 概览）](https://developer.apple.com/help/app-store-connect/test-a-beta-version/testflight-overview/) 与 [Invite External Testers（邀请外部测试者）](https://developer.apple.com/help/app-store-connect/test-a-beta-version/invite-external-testers/)
- [Overview of Submitting for Review（提交审核概览）](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/overview-of-submitting-for-review)
- [Select an App Store Version Release Option（选择发布方式）](https://developer.apple.com/help/app-store-connect/manage-your-apps-availability/select-an-app-store-version-release-option/)
- [App and Submission Statuses（应用与提交状态）](https://developer.apple.com/help/app-store-connect/reference/app-information/app-and-submission-statuses/)
