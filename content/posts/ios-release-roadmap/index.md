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

想把自己写的 App 装到手机上，再让别人从 App Store 下载，要分几段走。自己手机能运行、安装包已上传、审核通过和地区可下载，各算各的进度。前一步完成，还不等于商店能搜到。<!-- source: docs/research/ios-series-sources.md -->

把这些阶段混在一起，切换软件和后台时容易搞混。本文先讲清完整路线和工具分工。注册、打包和提交的具体操作，留给系列后文逐篇展开。

## 先看清从写代码到上架的路

整个流程的前半段都在 Mac 电脑上完成。你要先在苹果官方的开发软件 Xcode 里写好应用，并在电脑模拟画面或自己的 iPhone 上运行，确认功能正常。准备向外分发时，也在 Xcode 里做签名并打包，签名是用来核验安装包来源的标记。打包完成后，再直接从 Xcode 把这一版安装包上传到苹果后台。<!-- source: docs/research/ios-series-sources.md -->

安装包传上去后，后续动作转到苹果的网页后台。苹果会先处理安装包，处理完才能在后台选用。之后补齐商店资料、选好安装包并正式提交审核，通过后再按设定方式开放下载。上架前若想找人试测，可以选走 TestFlight——这是苹果官方的提前试用工具，跳过它也能直接送审。<!-- source: docs/research/ios-series-sources.md -->

![从本地开发、签名打包、上传与处理到提交审核和发布下载，TestFlight 是可选测试路线。](ios-release-flow.svg)

把整条路比作卖商品，分界会更清楚。样品是在自己手机上能跑的版本，送检是提交给苹果审核，摆上货架是在 App Store 上架。三者顺序不能跳。

## 两个后台，一个制作工具

上架要用到一个软件和两个后台，各自解决不同问题。Xcode 运行在 Mac 上，负责写代码、本地试用、打包和上传。商店资料和审核进度不归它管。<!-- source: docs/research/ios-series-sources.md -->

两个网页后台分工明确，一个管账号资质，一个管具体应用。Apple Developer 是苹果的开发者网站，负责管理会员资格和签名所需的授权资源。App Store Connect 则是应用管理后台，新建应用资料记录、接收上传的安装包、安排 TestFlight 试用、提交审核和发布都在这里完成。操作前先分清办哪一类事，就不容易找错入口。<!-- source: docs/research/ios-series-sources.md -->

![Xcode 制作应用，Apple Developer 管理会员和签名设置，App Store Connect 管理应用记录、测试和上架。](ios-release-tools.svg)

不是从写第一行代码起就要办会员。平时学习或在自己手机上试用，用免费的 Apple 账号登录 Xcode 就够了。只有准备通过 App Store 公开分发给别人下载时，才需要加入 Apple Developer Program。<!-- source: docs/research/ios-series-sources.md -->

Apple Developer Program 是开发者会员计划，不是 Xcode 专业版。开通会员只是拿到公开分发的资格，不等于完成上架。应用依然要经过打包、填资料和审核才会出现在商店。<!-- source: docs/research/ios-series-sources.md -->

## 签名为什么影响安装和上传

iPhone 不会运行来源不明的安装包，系统安装前会先核验它由谁制作，这个机制就是签名。不过，装到具体设备或发往商店还需要对应授权，签名不是包办所有许可的印章。来源核验与相应授权同时满足，安装包才能落地。用 Xcode 开发时，它可以自动处理签名资源，省去手动配置。<!-- source: docs/research/ios-series-sources.md -->

自动签名只处理配置，不改变后续环节。手机试用和分发上传分属不同路径，自动签名也不等于正式审核。具体原理见[签名原理篇](/posts/ios-signing-explained/)。<!-- source: docs/research/ios-series-sources.md -->

![Xcode 签名标记安装包来源，手机试用与分发上传还需各自对应的授权。](signing-chain.svg)

免费 Apple 账号个人设备测试的授权，自签发起 7 天到期。过期后要在 Xcode 里重新制作安装才能继续用。这只针对免费测试授权，从 App Store 下载的应用不受影响。<!-- source: docs/research/ios-series-sources.md -->

## 应用编号、版本号和安装包编号

打包上传前要分清三个编号，它们分别回答哪个应用、对外哪个版本以及同版本是哪次打包。其中 Bundle ID 是唯一的应用编号，专门用来让苹果认出这款应用。它在 Xcode 与 App Store Connect 里必须完全一致，不然传上去的安装包会对不上号。同一条应用记录完成首次上传后，不能随意更换 Bundle ID，动工前要提前定好。<!-- source: docs/research/ios-series-sources.md -->

另外两个编号管版本和安装包。版本号展示给商店用户看，构建号用来区分同一版本下每次打包的结果。同一版本改完重传时，构建号要往上递增。<!-- source: docs/research/ios-series-sources.md -->

![Bundle ID 识别应用，版本号区分对外版本，构建号区分同一版本下的安装包。](version-build.svg)

拿假设的应用“口袋清单”举例，它的 Bundle ID 设为 `com.example.pocketlist`。发版本 1.0.0 时，第一次上传是构建号 1，改完重传加到构建号 2。后续更新若换用版本 1.1.0，再接着编排新的构建号。<!-- source: content/posts/ios-release-roadmap/index.md -->

## 上传、审核和发布是三件事

把安装包传到 App Store Connect，只算完成交付，还不等于送审。苹果收到后要先在后台处理安装包，处理完成才能在页面里选用。之后还要补齐必需的商店资料、选定这一版安装包并正式提交，应用才进入审核队列。只放进待审草稿并不算送审，苹果审核团队不会因此开始检查。<!-- source: docs/research/ios-series-sources.md -->

TestFlight 试用分内部和外部两种，前者面向有权限的团队成员，后者面向外部受邀者。外部测试首个安装包需审核，后续也可能需要。但它不代替正式的 App Store 审核。<!-- source: docs/research/ios-series-sources.md -->

正式审核时，审核员须能完整访问应用功能。涉及登录的应用，通常要提供有效演示账号及必要说明。审核期间，应用依赖的联网服务也要保持可用。<!-- source: docs/research/ios-series-sources.md -->

苹果审核没有固定时长，被拒后按后台的具体反馈改完再重新提交。就算收到审核通过的通知，应用也未必马上出现在商店里。具体何时对外开放下载，取决于你在 App Store Connect 里提前选定的发布方式。后台提供三种发布方式，对应不同的上线节奏，提交审核前最好一并确认好。<!-- source: docs/research/ios-series-sources.md -->

| 发布方式 | 审核通过后的行为 | 常见用途 |
| --- | --- | --- |
| 手动发布 | 通过后不会自动上架，需要开发者回到后台手动触发发布 | 想自己决定上线时刻，比如配合公告一起开放 |
| 审核后自动发布 | 审核通过后自动进入上架流程 | 希望过审后尽快开放下载 |
| 审核后且不早于指定时间自动发布 | 审核通过后，最早在指定时间上线，可能更晚 | 有计划发布日期，提前送审留出审核余量 |

![安装包处理完成后选包并准备资料，提交排队和正式审核，被拒后修改再排队，通过后发布并核对目标地区可用性。](review-release.svg)

完成发布，不等于全球商店都可下载。App Store 按国家或地区管理上架，用户访问哪个商店取决于 Apple 账号地区，而非物理所在地。上线后要按目标地区核对可用性。<!-- source: docs/research/ios-series-sources.md -->

## 第一次动手，先走最短的一段

第一次接触 iOS 上架，不必一开始就把会员、商店资料和审核规则全部摊开。前半段只解决“应用能不能正常跑通”，后半段才处理对外分发的资质和手续。先在本地验证好应用，再推进公开上架，可以省去不少来回折腾。按下面三步顺序起步，每一步只解决眼前这一关。

1. 准备好 Mac 并安装 Xcode，先在电脑模拟手机画面里把应用跑起来，确认界面和基本功能正常。
2. 用免费的 Apple 账号登录 Xcode，把应用装到自己的 iPhone 上真机试用，验证在真实手机上的操作体验。
3. 确定要面向其他人公开分发后，再加入 Apple Developer Program，并在 App Store Connect 里准备应用资料、打包上传和送审。

这条路线的关键环节，本系列都拆成了独立分篇。你可以按当前阶段直接挑对应文章看。准备按顺序动手时，先从下一篇开发者账号开始。

- 系列目录：[iOS App 上架系列](/ios-app-release/)
- 下一篇：[开发者账号与会员准备](/posts/ios-developer-account/)
- 签名机制：[签名原理篇](/posts/ios-signing-explained/)
- 打包与测试：[上传安装包与 TestFlight 试用](/posts/ios-testflight-upload/)
- 审核与上架：[提交审核与正式发布](/posts/ios-app-review-release/)

## 参考文档

- [Xcode 分发与测试流程](https://developer.apple.com/documentation/xcode/distributing-your-app-for-beta-testing-and-releases.md)
- [Xcode 自动签名管理](https://help.apple.com/xcode/mac/current/en.lproj/devff5ececf8.html)
- [Apple 开发者账号与会员说明](https://developer.apple.com/help/account/basics/about-your-developer-account)
- [App Store Connect 工作流程](https://developer.apple.com/help/app-store-connect/get-started/app-store-connect-workflow/)
- [分发前应用编号与版本配置](https://developer.apple.com/documentation/xcode/preparing-your-app-for-distribution.md)
- [上传与处理安装包](https://developer.apple.com/help/app-store-connect/manage-builds/upload-builds)
- [TestFlight 外部测试邀请与审核](https://developer.apple.com/help/app-store-connect/test-a-beta-version/invite-external-testers)
- [提交应用进行审核](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/submit-an-app)
- [App Store 审核指南](https://developer.apple.com/app-store/review/guidelines/)
- [选择 App Store 版本发布方式](https://developer.apple.com/help/app-store-connect/manage-your-apps-availability/select-an-app-store-version-release-option)
- [应用与提交状态参考](https://developer.apple.com/help/app-store-connect/reference/app-information/app-and-submission-statuses/)
- [管理应用在各国家或地区的可用性](https://developer.apple.com/help/app-store-connect/manage-your-apps-availability/manage-availability-for-your-app-on-the-app-store)
