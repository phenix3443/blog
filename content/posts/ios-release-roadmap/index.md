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

先在本地开发：用 Mac 上的开发软件 Xcode 写代码，把应用装到自己的 iPhone 上试用并修改问题。准备交给别人下载时，在 Xcode 里给应用完成签名并归档。归档就是把这一版应用整理保存，供后续上传，产出能装进手机的安装包。<!-- source: docs/research/ios-series-sources.md -->

打包归档后，把安装包上传到 App Store Connect，这是苹果管理应用测试和上架的网站。上传就是把电脑里的安装文件发到苹果服务器。<!-- source: docs/research/ios-series-sources.md -->

安装包发上去不能立刻提交审核，苹果服务器会先自动检查和整理。等苹果服务器处理完，这一版安装包就会出现在 App Store Connect 的可选列表里，供后面的步骤选用。<!-- source: docs/research/ios-series-sources.md -->

接着可以按需用 TestFlight 提前试跑。TestFlight 是苹果提供的测试工具，方便邀请内部成员或外部用户提前试用；它是可选步骤，不是每款应用上架前都必须走的环节。<!-- source: docs/research/ios-series-sources.md -->

准备面向公众开放前，要在 App Store Connect 填好商店页面资料，并把选好的安装包提交苹果审核。App Store 按国家或地区分别上架，审核通过并发布后，对应国家或地区商店的用户就能搜到并下载（见 [管理应用上架地区](https://developer.apple.com/help/app-store-connect/manage-your-apps-availability/manage-availability-for-your-app-on-the-app-store)）。<!-- source: docs/research/ios-series-sources.md -->

![从本地开发、签名归档、上传与处理到提交审核和发布下载，TestFlight 是可选测试路线。](ios-release-flow.svg)

## 两个后台，一个制作工具

新手常在几个网站和电脑软件间迷路，因为整条上架流程拆在三个地方：一个装在 Mac 上的制作软件，加两个职责不同的苹果网页后台。

Xcode 是 Mac 上制作应用的软件，写代码、排查运行问题、打包成安装文件都在这里完成。刚起步时，用免费 Apple 账号（就是平时登录 iPhone 的 Apple ID）就能学开发，并把应用装到自己的手机上试跑。<!-- source: docs/research/ios-series-sources.md -->

Apple Developer 是苹果管理开发者会员资格的网站。要开通付费会员，或者设置允许给哪款应用签名、允许哪些测试手机安装，都要在这个网站完成。<!-- source: docs/research/ios-series-sources.md -->

App Store Connect 是管理应用上架的网站，用来给应用建立应用记录（也就是在 App Store Connect 登记的资料记录）；管理上传的安装包、安排 TestFlight 测试、提交审核和发布也都在这里完成。<!-- source: docs/research/ios-series-sources.md -->

想把应用放到 App Store 让别人下载，需要加入苹果付费的开发者会员计划 Apple Developer Program。但开通会员不会把 Xcode 换成“专业版”，也不会自动建好应用记录或完成上架，后续步骤仍要逐项处理。<!-- source: docs/research/ios-series-sources.md -->

![Xcode 制作应用，Apple Developer 管理会员和开发测试许可，App Store Connect 管理应用记录、测试和上架。](ios-release-tools.svg)

## 签名把身份、应用和设备连起来

在 Mac 上，可以先用模拟器试跑应用。模拟器是在电脑上模拟手机运行环境的工具，通常不牵涉设备授权。可一旦要把应用装到自己的 iPhone 上，手机系统和苹果就会核对三件事：安装包是谁签的、对应哪款应用、这台手机是否获准安装。<!-- source: docs/research/ios-series-sources.md -->

这套核对机制叫签名，可以按盖章来理解：开发者亲手给安装包盖下专属印记，苹果出具印章证明这个印记归谁所有，再附上一份授权书，写明这枚印章能给哪款应用盖、允许装到哪几台手机上。

Xcode 在制作和打包应用的过程中就会完成签名。装到手机时，手机系统会核验签名与授权；上传安装包时，苹果服务器也会自动检查。这些自动核验只确认来源和授权无误，并不等于人工上架审核（见 [Xcode 应用分发说明](https://developer.apple.com/documentation/xcode/distributing-your-app-for-beta-testing-and-releases.md)）。

对应到具体术语，真正用来生成签名的秘密数据叫私钥，保存在本机电脑里；苹果颁发的开发证书则像身份证明，用来建立身份信任（见 [代码签名证书说明](https://developer.apple.com/documentation/technotes/tn3161-inside-code-signing-certificates.md)）。两者必须成对使用，电脑上缺少对应私钥时，单有证书文件无法签名。<!-- source: docs/research/ios-series-sources.md -->

应用这边的身份由两个关联编号标明：Bundle ID 是你在 Xcode 里给应用设置的唯一编号，App ID 则是在 Apple Developer 网站登记、与它对应的应用身份。登记时填的 Bundle ID 要和 Xcode 一致，但完整 App ID 前面还带一段苹果分配的前缀（见 [注册 App ID](https://developer.apple.com/help/account/identifiers/register-an-app-id)）。

前面比喻里的授权书叫开发描述文件，它把 App ID、开发证书和已登记测试设备的名单合在一处，规定授权范围（见 [描述文件说明](https://developer.apple.com/documentation/technotes/tn3125-inside-code-signing-provisioning-profiles.md)）。这份设备名单只用于开发测试，App Store 用户不需要提前登记设备。<!-- source: docs/research/ios-series-sources.md -->

要注意，私钥并不包含在描述文件里。如果当前电脑缺少对应私钥，只重新下载描述文件无法修好签名报错（见 [Xcode 签名说明](https://help.apple.com/xcode/mac/current/en.lproj/dev8a2822e0b.html)）。<!-- source: docs/research/ios-series-sources.md -->

![开发证书和私钥配对签名，开发描述文件关联应用身份、证书和获准测试的手机。](signing-chain.svg)

用免费 Apple 账号把应用装到自己手机上时，Xcode 会使用一个叫 Personal Team 的个人测试身份。这样装上去的测试版到期后会打不开，需要用 Xcode 重新制作并安装。准确地说，到期的是免费描述文件，期限从签发起算 7 天；上架到 App Store 的正式应用不受这项 7 天限制影响（见 [Apple 开发者账号说明](https://developer.apple.com/help/account/basics/about-your-developer-account)）。<!-- source: docs/research/ios-series-sources.md -->

日常开发时，可以在 Xcode 里打开自动签名，由 Xcode 自动创建和更新这些开发描述文件，省去不少手工配置。但自动签名只负责处理签名文件，不能替代后面的正式提交审核流程。<!-- source: docs/research/ios-series-sources.md -->

## 同一个版本，可以有不同安装包

把安装包传到 App Store Connect 前，要分清三个编号：前面说过的 Bundle ID 识别应用，版本号给用户看，构建号区分同一版本下的不同安装包。每次打包产出的安装包也叫做一个构建，App Store Connect 靠这三项合在一起识别你上传的每个构建。<!-- source: docs/research/ios-series-sources.md -->

下面用虚构的教学例子“口袋清单”来演示，它不是实际审核过的产品。假设它的 Bundle ID 是 `com.example.pocketlist`，Xcode 里填的编号必须和 App Store Connect 应用记录里登记的一致。<!-- source: docs/research/ios-series-sources.md -->

版本号展示在商店页面上，比如首次准备发布的 `1.0.0`。如果发现问题要重新打包再传，版本号可以不变，但上传前必须把构建号往上增加。<!-- source: docs/research/ios-series-sources.md -->

按这个例子，口袋清单在 `1.0.0` 版本下先传了 1 号构建；修完问题重打再传，就成了同版本的 2 号构建。以后发正式更新时，再把商店版本号调大，例如从 `1.0.0` 升到 `1.1.0`，并选用新的构建。<!-- source: docs/research/ios-series-sources.md -->

![口袋清单用 Bundle ID 识别应用，版本 1.0.0 下以构建号 1 和 2 区分安装包，正式更新升到 1.1.0。](version-build.svg)

## 上传之后，还要经过哪些步骤

不少人以为 Xcode 提示上传完成，苹果就会自动开始审核。其实上传前要先在 App Store Connect 建好应用记录（见 [App Store Connect 工作流](https://developer.apple.com/help/app-store-connect/get-started/app-store-connect-workflow/)）；安装包传上去后，还要等苹果服务器处理完，这一版构建才会出现在 App Store Connect 的可选列表里。<!-- source: docs/research/ios-series-sources.md -->

构建处理完成后，可以先通过 TestFlight 邀请人试跑：内部测试面向团队成员，外部测试面向团队以外的邀请用户。向外部发放的测试版也须符合苹果规范，因此外部测试的首次构建需要审核，后续构建也可能再次审核，但这都不等于正式的 App Store 上架审核（见 [App 审核指南](https://developer.apple.com/app-store/review/guidelines/)）。<!-- source: docs/research/ios-series-sources.md -->

到了正式上架阶段，上传安装包、填好商店资料、把构建选入这次待审提交，以及点击提交审核，都是分开的操作。如果应用有登录功能，必须提供专门的审核测试账号，因为审核员不会用开发者本人的账号，需要登录才能检查功能；配套联网服务或演示方式也要保持可用（见 [提交审核前检查](https://developer.apple.com/help/app-review/before-submitting-for-review/complete-review/)）。<!-- source: docs/research/ios-series-sources.md -->

App Store Connect 会用“状态”标明当前进度。提交后状态变为 Waiting for Review（等待审核），表示应用已进入审核队列，正在排队审查。审核没有固定时长；如果被拒，你会通过邮件收到状态通知，再到 App Store Connect 查看具体反馈，按反馈修改后重新提交排队（见 [回复审核消息](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/reply-to-app-review-messages/)）。<!-- source: docs/research/ios-series-sources.md -->

审核通过后，应用未必立刻对外开放，具体何时上架取决于你选的发布方式。三种常见方式的区别如下：<!-- source: docs/research/ios-series-sources.md -->

| 发布方式 | 审核通过后的状态 | 适用说明 |
| --- | --- | --- |
| 手动发布 | 进入 Pending Developer Release（等待开发者手动发布），等你在 App Store Connect 点击发布 | 适合需要配合公告或人工确认节奏的发布 |
| 通过后自动发布 | 审核通过后自动开始上架 | 适合没有固定时间点、希望尽快上架的发布 |
| 通过后且不早于指定时间发布 | 审核通过后，最早在指定时间上线，可能更晚 | 适合希望在某个时间点之后再开放的发布 |

应用开始发布后，也不要直接当成全球都能搜到。App Store 按国家或地区设置可用性，用户看到的是其 Apple ID 所属国家或地区的商店，不等同于人当前所在位置，上线后应到 App Store Connect 核对目标地区是否已显示为 Available（已上线可下载）。<!-- source: docs/research/ios-series-sources.md -->

![构建处理完成后准备待审提交、排队和正式审核，被拒后修改再排队，通过后发布并核对目标地区可用性。](review-release.svg)

## 第一次动手，先走最短的一段

刚入门时，不必第一天就把会员、证书和商店资料全部办齐。先把路分成三小步，按顺序走完最短的一段：<!-- source: docs/research/ios-series-sources.md -->

1. 用 Mac 和 Xcode 新建工程（存放代码和设置的应用项目），在电脑的模拟器里让界面和基本功能正常运转，先看到应用在电脑上运行起来。
2. 模拟器运行稳定后，用免费 Apple 账号配合 Personal Team 装到自己的 iPhone 上，看应用在真实手机上的表现。
3. 确定要把应用交给别人安装或下载时，再集中办理 Apple Developer Program 会员资格，并到 App Store Connect 准备应用记录和商店资料。

后面的系列文章会顺着这条路线逐步展开。你可以从[系列目录](/ios-app-release/)按顺序读，先看下一篇[《注册开发者账号：免费、付费、个人和团队怎么选》](/posts/ios-developer-account/)，也可以按当下卡住的位置直接跳读：

- 初学整个上架流程：按系列顺序从头读，先在自己电脑上把应用跑起来再走发布。
- 遇到自己手机安装、证书或描述文件出错：直接看第 03 篇[《签名到底在做什么：证书、私钥、应用标识与描述文件》](/posts/ios-signing-explained/)。
- 安装包已上传，卡在测试、审核或发布状态：从第 05 篇[《上传与 TestFlight：把测试版交给别人安装》](/posts/ios-testflight-upload/)读到第 08 篇[《首次提交审核：从准备资料到真正公开下载》](/posts/ios-app-review-release/)。
- 应用已上线，准备发新版或日常维护：看第 09 篇[《上架以后怎么更新：版本、数据迁移、逐步发布与故障处理》](/posts/ios-app-updates-maintenance/)和第 10 篇[《把发布流程自动化：Xcode、Fastlane、API 密钥和 CI 怎样配合》](/posts/ios-release-automation/)。

读完可以顺手自测一下：如果一个应用已经在自己的 iPhone 上运行正常，又刚通过 Xcode 上传完成，离目标地区的用户在 App Store 下载到它，中间还隔着哪几步？

## 参考文档

- [About Your Developer Account（开发者账号基础）](https://developer.apple.com/help/account/basics/about-your-developer-account)
- [Program Enrollment（加入 Apple Developer Program）](https://developer.apple.com/help/account/membership/program-enrollment/)
- [Register an App ID（注册 App ID）](https://developer.apple.com/help/account/identifiers/register-an-app-id)
- [Certificates Overview（证书概览）](https://developer.apple.com/help/account/certificates/certificates-overview)
- [Create a Development Provisioning Profile（创建开发描述文件）](https://developer.apple.com/help/account/provisioning-profiles/create-a-development-provisioning-profile)
- [TN3161：代码签名证书说明](https://developer.apple.com/documentation/technotes/tn3161-inside-code-signing-certificates.md) 与 [TN3125：描述文件说明](https://developer.apple.com/documentation/technotes/tn3125-inside-code-signing-provisioning-profiles.md)
- Xcode 帮助文档：[签名概览](https://help.apple.com/xcode/mac/current/en.lproj/dev1c7c2c67d.html)、[管理签名文件与私钥](https://help.apple.com/xcode/mac/current/en.lproj/dev8a2822e0b.html)、[打包并上传新安装包](https://help.apple.com/xcode/mac/current/en.lproj/devba7f53ad4.html)、[应用分发说明](https://developer.apple.com/documentation/xcode/distributing-your-app-for-beta-testing-and-releases.md)
- [App Store Connect Workflow（App Store Connect 工作流）](https://developer.apple.com/help/app-store-connect/get-started/app-store-connect-workflow/)
- [Upload Builds（上传安装包）](https://developer.apple.com/help/app-store-connect/manage-builds/upload-builds) 与 [Create a New Version（创建新版本）](https://developer.apple.com/help/app-store-connect/update-your-app/create-a-new-version)
- [TestFlight Overview（TestFlight 概览）](https://developer.apple.com/help/app-store-connect/test-a-beta-version/testflight-overview/) 与 [Invite External Testers（邀请外部测试者）](https://developer.apple.com/help/app-store-connect/test-a-beta-version/invite-external-testers/)
- [App Review Guidelines（App 审核指南）](https://developer.apple.com/app-store/review/guidelines/) 与 [Complete Review Information（提交审核前检查）](https://developer.apple.com/help/app-review/before-submitting-for-review/complete-review/)
- [Overview of Submitting for Review（提交审核概览）](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/overview-of-submitting-for-review) 与 [Reply to App Review Messages（回复审核消息）](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/reply-to-app-review-messages/)
- [Select an App Store Version Release Option（选择发布方式）](https://developer.apple.com/help/app-store-connect/manage-your-apps-availability/select-an-app-store-version-release-option/) 与 [Manage Availability for Your App on the App Store（管理应用上架地区）](https://developer.apple.com/help/app-store-connect/manage-your-apps-availability/manage-availability-for-your-app-on-the-app-store)
- [App and Submission Statuses（应用与提交状态）](https://developer.apple.com/help/app-store-connect/reference/app-information/app-and-submission-statuses/)
