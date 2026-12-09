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

想把自己写的 App 装到手机上，再让别人从 App Store 下载，是第一次做 iPhone 应用的人最先面对的目标。在苹果的发布体系里，装到自己手机上试用、发给别人测试，以及公开上架到 App Store，属于三个不同的阶段。哪怕应用已经在自己手机上跑起来了，换到别人手机上仍然装不上，商店里也还搜不到它。一开始分清这些阶段的边界，后面准备账号和安排步骤才不容易卡住。<!-- source: docs/research/ios-series-sources.md; content/series/ios-app-release/_index.md -->

这篇文章写给没有 iOS 开发经验的读者，用来在动手前先把整条路线看清。读完后，你会有一张从写代码到上架的阶段地图，分清不同软件和网站各自管什么，并了解苹果怎么确认应用是谁提交的、怎么区分同一款应用的不同版本，以及审核通过后怎么安排公开。这里不逐屏演示点击步骤，文末会给出最短的起步顺序和下一篇入口，方便你顺着系列往下读。<!-- source: content/series/ios-app-release/_index.md; content/posts/ios-release-roadmap/index.md -->

## 先看清从写代码到上架的路

把写好的代码变成可供下载的应用，起点都在 Xcode。Xcode 是苹果在 Mac 上提供的应用制作软件，写代码、在电脑上模拟运行、装到自己手机上试用，以及整理安装包，都在这里完成。应用成型后，你需要打包，也就是把这一版应用整理成可交付给苹果的安装包；接着再上传，把这份安装包发送到苹果服务器。打包和上传只是交出成品，离公开上架还有好几步。<!-- source: content/posts/ios-release-roadmap/index.md; docs/research/ios-series-sources.md -->

安装包传到苹果服务器后，后面的工作分成测试、填写商店资料、苹果审核和公开发布几个独立环节。如果想请朋友或同事先试用，可以用 TestFlight——这是苹果用来邀请别人试用未上架应用的工具，但它属于可选环节，不走这一步也能直接准备上架。无论装到自己手机试用还是交给苹果分发，中间都要经过签名这一关，用来表明应用是谁做的、有没有被改动，细节会在后面展开。<!-- source: content/posts/ios-release-roadmap/index.md; docs/research/ios-series-sources.md; consultation cs-d1eb40c98ae2b8435668d8a4 (unarchived) -->

![从写代码、签名打包、上传与处理到提交审核和公开发布，TestFlight 是可选测试路线。](ios-release-flow.svg)

## 两个网站，一个制作工具

整个上架过程主要围着三个地方转：电脑上的 Xcode 负责制作应用和产出安装包，另外两个苹果网站各自管不同的事。Apple Developer 网站管开发者会员资格和签名相关资料。App Store Connect 是苹果管理应用测试与公开上架的网站，上传安装包之前，你要先在这里建一条应用记录——也就是提前登记这款应用的基本信息，以后上传的安装包和商店资料都会归到这条记录下。<!-- source: content/posts/ios-release-roadmap/index.md; docs/research/ios-series-sources.md; consultation cs-d1eb40c98ae2b8435668d8a4 (unarchived) -->

![Xcode 制作应用，Apple Developer 管理会员和签名资料，App Store Connect 管理应用记录、测试和上架。](ios-release-tools.svg)

分清三个地方的分工后，就能判断什么时候才需要花钱加入会员。只用免费的 Apple 账号，就能在 Xcode 里写代码、在电脑上模拟运行，并把应用装到自己的 iPhone 上学习测试。只有准备把应用交给别人试用，或公开发布到 App Store 时，才需要开通付费的 Apple Developer Program 会员资格。付费拿到的是对外分发资格，不会把 Xcode 变成专业版，也不等于自动完成发布，资料和审核仍要按流程走完。<!-- source: docs/research/ios-series-sources.md; content/posts/ios-release-roadmap/index.md -->

## 谁给应用签名，谁来检查

把应用装到自己的 iPhone 或上传前，开发者先让 Xcode 给应用代码签名，供手机或苹果确认是谁签的、代码此后有没有被改动。签名要用私钥和数字证书：私钥是用于签名的秘密材料，数字证书把签名者与开发者身份关联起来。手机会拒绝缺少签名或签名无效的应用。上传后，苹果先核验开发者签名，确认提交者身份和代码有无改动，再用自己的身份重新签名，供用户下载。开发者签名供苹果接收上传的安装包时核验，苹果签名供用户下载应用时核验，苹果重签不会省掉对开发者签名的核验。<!-- source: consultation cs-d1eb40c98ae2b8435668d8a4 (unarchived); consultation cs-c06edf91861807495c17b624; https://developer.apple.com/documentation/xcode/using-the-latest-code-signature-format -->

光核验签名还不够，在自己的 iPhone 上试运行应用时，系统还会另查苹果的运行许可。这里用来试运行的手机，也就是文档和图里说的开发手机、开发设备或测试设备，并不是另一种手机。这份许可记录在描述文件里——它由苹果签发，写明谁能签哪款应用、允许装在哪些手机、能否使用推送通知等需要苹果另外授权的功能，以及有效期限。手机会检查描述文件是否来自苹果，并核对当前应用是否符合这些条件。核验签名、检查手机上的运行条件，以及后面的人工商店审核，这三道关各自负责不同的事，不能混为一谈。<!-- source: docs/research/ios-series-sources.md; consultation cs-c06edf91861807495c17b624; https://developer.apple.com/help/account/identifiers/enable-app-capabilities -->

![开发者让 Xcode 给代码签名，手机和苹果核验签名，开发手机另查苹果签发的描述文件。](signing-chain.svg)

刚开始接触这些文件时，不必自己手动去网页上逐个申请。打开 Xcode 的自动签名后，Xcode 会按需要帮你准备和管理证书与描述文件；把自己的 iPhone 连上电脑做开发测试时，它也会把这台设备登记进描述文件里。自动签名管到准备这些证书、描述文件和登记测试设备为止，但[苹果官方分发文档](https://developer.apple.com/documentation/xcode/distributing-your-app-for-beta-testing-and-releases)里提到的创建应用记录、补齐商店资料以及正式送审，仍然要另外在 App Store Connect 完成。<!-- source: consultation cs-d1eb40c98ae2b8435668d8a4 (unarchived); content/posts/ios-release-roadmap/index.md -->

用免费 Apple 账号装到自己手机上的应用，所用的描述文件有效期只有 7 天，到期后应用会打不开，并不是账号本身到期。打不开时，把手机连上 Mac，在 Xcode 里再运行一次，应用就会重新装上并重新计时。<!-- source: docs/research/ios-series-sources.md; consultation cs-c06edf91861807495c17b624; consultation cs-b618a355a896c89867390584; https://developer.apple.com/help/account/basics/about-your-developer-account/; https://developer.apple.com/documentation/xcode/running-your-app-on-simulated-or-physical-devices; https://developer.apple.com/documentation/technotes/tn3125-inside-code-signing-provisioning-profiles -->

## 同一个版本，可以有不同安装包

往 App Store Connect 上传安装包时，苹果必须知道它属于哪一款应用，这靠 Bundle ID 来识别。Bundle ID 是唯一识别这款应用的编号，可以照着 `com.你的名字.应用名` 来写（例如 `com.zhangsan.notes`），把其中的中文换成你自己的名字和应用名，用小写英文字母填写，中间用英文句点分隔。这个编号要全球唯一，不能与其他应用重复，提交后不能再改。你在 Xcode 里填的 Bundle ID，必须和 App Store Connect 应用记录里登记的完全对应；两边对不上，苹果就没办法把安装包归到这款应用下。<!-- source: docs/research/ios-series-sources.md; content/posts/ios-release-roadmap/index.md; consultation cs-d1eb40c98ae2b8435668d8a4 (unarchived) -->

确认是同一款应用后，还要再分清版本号和构建号。版本号给用户看，用来区分公开的产品版本；构建号则用来区分同一版本号下的不同安装包。拿虚构的教学例子“口袋清单”（Bundle ID 为 `com.example.pocketlist`）来说：第一次打包上传用版本号 `1.0.0`、构建号 `1`，改完问题重新打包，产品版本仍是 `1.0.0`，新安装包要改成构建号 `2`；等以后发布下一批新功能时，再把版本号升到 `1.1.0`。<!-- source: content/posts/ios-release-roadmap/index.md; docs/research/ios-series-sources.md -->

![口袋清单的版本 1.0.0 下有构建号 1 和 2，版本 1.1.0 下有自己的新安装包。](version-build.svg)

## 上传之后，还要经过哪些步骤

准备对外测试或上架时，要先在 App Store Connect 建好应用记录，再从 Xcode 上传安装包。上传后，App Store Connect 里这一版会先显示“处理中”，期间不用操作，等处理完才能选它去测试或提交审核。准备商店审核时，在 App Store Connect 打开这款应用的对应版本页面，找到 Build（安装包）区域，点击加号，才能从列表里选择处理好的安装包。选包只是决定这一版本送审哪份应用，之后还要准备资料并正式提交。<!-- source: docs/research/ios-series-sources.md; consultation cs-c06edf91861807495c17b624; https://developer.apple.com/help/app-store-connect/manage-builds/choose-a-build-to-submit -->

正式送审前，也可以先用 TestFlight 安排试用，它把测试者分成内部和外部两类。独自开发时，你自己就可以参加内部测试；要加别人，先在 App Store Connect 的“用户和访问”里邀请对方加入团队，授予管理员或开发者等相应权限，并允许访问这款应用。对方接受邀请后，用自己的 Apple 账号登录，就能参与管理，也能成为内部测试者。朋友如果只来试用、不参与应用管理，就按外部测试者邀请，不必给他们管理权限。每个版本号首次送外部测试的安装包都要审核，同版本后续包也可能再审。这与正式商店审核分开，没有固定时长；需要审核时，朋友要等通过后才能试用。<!-- source: docs/research/ios-series-sources.md; consultation cs-c06edf91861807495c17b624; consultation cs-b618a355a896c89867390584; https://developer.apple.com/testflight/; https://developer.apple.com/help/app-store-connect/test-a-beta-version/add-internal-testers/; https://developer.apple.com/help/app-store-connect/manage-your-team/overview-of-accounts-and-roles/; consultation cs-5dda17ede9fa722123172776; https://developer.apple.com/help/app-store-connect/test-a-beta-version/invite-external-testers/; https://developer.apple.com/help/glossary/testflight-app-review/ -->

正式送审时，同一个版本只能选定一个已处理好的安装包，哪怕此前传过多个构建号也是如此。还要补齐商店简介、截图和隐私说明：按实际情况填写应用收集哪些用户数据、用来做什么，并提供向用户说明数据处理方式的隐私政策网址。需要登录的应用，应提供有效的演示账号或功能完整的演示模式。若登录等功能依赖网上的服务器，审核期间也要让它能正常访问；不依赖服务器的应用无需另建一台。在网站里点击 Add for Review 只是把内容加入待提交清单，必须再点击 Submit for Review 才算交给审核员，状态随后进入 Waiting for Review（等待审核）。<!-- source: docs/research/ios-series-sources.md; consultation cs-c06edf91861807495c17b624; https://developer.apple.com/app-store/review/guidelines/ -->

![安装包处理完成后选包并准备资料，正式提交审核后等待结果，通过后按所选方式发布。](review-release.svg)

苹果审核没有固定时长，如果没有通过，按审核反馈修改后再重新提交即可。审核通过后，应用并不一定会立刻公开：何时上线取决于你提前选好的发布方式；如果选了手动发布，状态会停在 Pending Developer Release（等待开发者发布），直到你亲自点击发布才会上线。此外，用户能不能在商店里下载，还取决于你勾选了哪些国家或地区，审核通过不等于全球都能下载。<!-- source: docs/research/ios-series-sources.md -->

| 发布方式 | 审核通过后会发生什么 |
| --- | --- |
| 通过后手动发布 | 状态停在等待开发者发布，由你自己决定何时点击上线 |
| 通过后自动发布 | 审核通过后由苹果按流程自动向所选地区公开 |
| 通过且不早于指定时间发布 | 最早在你指定的时间上线，若审核较晚完成，实际公开时间可能更晚 |

## 第一次动手，先走最短的一段

第一次做 iPhone 应用，不必在还没写完界面时就把会员、商店资料和审核规则全部扛在肩上。把整条路线拆成“先跑通、再真机、最后管分发”三段，前期就能专注做好应用，等准备给别人用时再办会员和商店登记。如果现在就要动手，可以按下面这条最短路径推进：<!-- source: content/posts/ios-release-roadmap/index.md -->

1. 在 Mac 上打开 Xcode，新建一个存放应用代码和设置的项目，再在电脑上模拟手机运行，检查界面和基本功能。
2. 电脑上跑通后，用免费 Apple 账号通过 Xcode 装到自己的 iPhone 上，看应用在真实手机上的表现。
3. 确定要把应用交给别人安装或下载时，再集中办理 Apple Developer Program 会员资格，并到 App Store Connect 准备应用记录和商店资料。

这条路线图对应整个 [iOS 应用上架系列](/ios-app-release/)的几篇后续文章，每一篇负责拆开其中一个阶段的实操细节。你可以直接顺着下一篇去办账号，也可以按自己卡住的环节跳到对应主题阅读，跑通第一次发布后再看更新维护和自动化整理。各篇入口按顺序排在下面：<!-- source: content/series/ios-app-release/_index.md; content/posts/ios-release-roadmap/index.md -->

- [账号与 Apple Developer Program 准备](/posts/ios-developer-account/)：从免费 Apple 账号到开通开发者会员的衔接方式
- [证书、描述文件与签名机制](/posts/ios-signing-explained/)：拆开讲签名身份、描述文件和自动签名背后做了什么
- [打包上传与 TestFlight 测试](/posts/ios-testflight-upload/)：把安装包传到 App Store Connect，并安排内部与外部测试
- [App Store 审核与上线发布](/posts/ios-app-review-release/)：整理商店资料、提交审核，以及选择发布方式和发售地区
- [上线后的版本更新与维护](/posts/ios-app-updates-maintenance/)：发布新版本、继续迭代和日常维护要留意的事
- [把重复的发布步骤交给自动化](/posts/ios-release-automation/)：当你已经跑通手动流程后，再整理自动化发布方案

## 参考文档

- [Xcode 分发测试版与正式版指南](https://developer.apple.com/documentation/xcode/distributing-your-app-for-beta-testing-and-releases)
- [最新代码签名格式说明](https://developer.apple.com/documentation/xcode/using-the-latest-code-signature-format)
- [TN3125：代码签名中的描述文件机制](https://developer.apple.com/documentation/technotes/tn3125-inside-code-signing-provisioning-profiles)
- [Code Signing Guide：签名身份与流程（归档概念文档）](https://developer.apple.com/library/archive/documentation/Security/Conceptual/CodeSigningGuide/Procedures/Procedures.html)
- [Xcode 帮助：管理分发证书与描述文件](https://help.apple.com/xcode/mac/current/en.lproj/devff5ececf8.html)
- [将应用分发到开发设备](https://developer.apple.com/documentation/xcode/distributing-apps-to-your-development-devices)
- [开发者账号帮助：编辑、下载或删除描述文件](https://developer.apple.com/help/account/provisioning-profiles/edit-download-or-delete-profiles/)
- [开发者账号帮助：个人团队（Personal Team）与账号说明](https://developer.apple.com/help/account/basics/about-your-developer-account/)
- [App Store Connect 帮助：创建新应用记录](https://developer.apple.com/help/app-store-connect/create-an-app-record/add-a-new-app/)
- [App Store Connect 帮助：上传与处理安装包](https://developer.apple.com/help/app-store-connect/manage-builds/upload-builds/)
- [App Store Connect 帮助：选择要送审的安装包](https://developer.apple.com/help/app-store-connect/manage-builds/choose-a-build-to-submit)
- [App Store Connect 帮助：提交应用审核](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/submit-an-app/)
