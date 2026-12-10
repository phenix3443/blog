---
title: "iOS 从零到上架 01｜注册开发者账号：免费、付费、个人和团队怎么选"
description: "讲清 Apple 账号、免费开发者、付费会员、个人与组织、Team ID，以及 Apple Developer 和 App Store Connect 的分工。"
slug: ios-developer-account
date: 2026-12-06T12:01:00+08:00
draft: false
capitalize_titles: false
comment: false
toc: true
reward: false
math: false
series: [ios-app-release]
categories: [软件工程]
tags: ["ios", "apple-developer", "app-store-connect"]
---

[系列目录](/ios-app-release/)

想学习 iOS 开发、把应用装到手机上，可以先免费注册开发者账号；让别人试用或上架需付年费，销售还需办理收费协议和收款手续。这篇说明何时付费、个人与组织怎么选，以及去哪管理账号和应用；免费额度与会员要求于 2026-12-06 核对。

<!--more-->

## 从一个 Apple 账号开始

注册时可用手机上的 Apple 账号登录。进入 [Apple Developer](https://developer.apple.com/account/)，按页面要求接受开发者协议，就能免费注册。多数文档、示例和视频公开可看；注册后可下载 Xcode 和系统测试版，提前测试应用，也能在论坛发帖、提交反馈，并在开发工具 Xcode 中使用个人测试团队（Personal Team），即你的开发测试空间，详见[官方账号说明](https://developer.apple.com/help/account/basics/about-your-developer-account/)。

## 免费身份能走到哪一步

免费注册后开始试做，你可以安装 Xcode、学习 Swift、运行模拟器，并把自己的测试应用装到个人设备。装到手机前，Xcode 为应用签名，证明它来自你的账号。个人免费测试限注册 10 个 App ID（供签名识别一个或一组应用）、3 台设备，同时每台限装 3 个免费签名应用。Xcode 用证书证明签名者身份，生成的描述文件指定应用可运行的设备；免费文件签发 7 天后到期，需重新生成安装包并安装，详见[个人测试团队说明](https://developer.apple.com/help/account/basics/about-your-developer-account/#enable-a-personal-team-in-xcode)。先免费试做，要用苹果的测试版分发服务 TestFlight 邀请别人试用或上架时，再加入付费计划 Apple Developer Program。

## 付费会员买到什么

准备邀请别人试用或上架，就需开通会员：年费 99 美元，从会员激活日起算，部分地区以当地货币收费，注册页显示实际费用。付费后可正式分发应用、管理上述签名文件，使用 TestFlight 等服务。打开[计划注册页](https://developer.apple.com/help/account/membership/program-enrollment/)，按实际情况选择个人或组织，完成双重认证、身份核验、协议与付款；购买处理完成后，在 Apple Developer 账号的“会员详细信息”查看有效期。付款前还要考虑商店显示的姓名：个人注册公开法定姓名；组织注册显示法律主体名称，通常需法人资格和验证材料，申请人须获授权代表组织签约，由苹果核验，证明要求见上面的注册页。

## “我只有一个人，为什么还有团队”

加入个人或组织会员，应用和签名文件都归团队名下，团队可以只有一个人；个人测试团队供免费测试。Apple 用 Team ID 标识会员团队，Bundle ID 标识应用；App ID 由前缀和 Bundle ID 组成，前缀通常是团队编号，签名时据此关联团队与应用。

| 名称 | 回答的问题 | 查看位置 |
| --- | --- | --- |
| Apple 账号 | 谁在登录？ | Apple 账号设置 |
| Team ID | 应用及签名文件归哪个团队？ | Apple Developer 账号 → 会员详细信息 |
| Bundle ID | 哪个应用？ | Xcode 与应用标识配置 |
| 商店数字 Apple ID（应用资料页编号） | 哪个应用的商店资料页？ | App Store Connect 的应用信息 |

可对照 [Team ID 官方定义](https://developer.apple.com/help/glossary/team-id)。

## 两个后台分别管理什么

知道应用归哪个团队后，去 [Apple Developer 账号](https://developer.apple.com/account/)查看会员及签名文件；去商店后台 [App Store Connect](https://appstoreconnect.apple.com/) 管理应用、安装包、TestFlight、价格、审核和销售，也在“用户和访问”中邀请成员、分配应用权限。请人协作时，个人会员自己管理签名文件、请人协助管理商店；组织还可授权成员管理签名文件，详见[官方角色说明](https://developer.apple.com/help/account/access/roles/)。协作者用自己的 Apple 账号接受邀请即可，按获准的权限操作应用和文件。

## 注册完检查这些结果

完成注册后，确认会员类型与有效期、找到 Team ID，并用同一账号登录 App Store Connect，选中应用所属团队。随后把续费提醒放进日历，在应用的说明文档中记下所属团队，有协作者时按职责分配权限。准备销售时，再填写收款所需的账号信息、银行卡和税务资料，办理收费协议与收款手续，第 07 篇接着讲。

---

[上一篇：00｜从零理解 iOS：一款 App 怎样走到用户手机上](/posts/ios-release-roadmap/) · [下一篇：02｜从空白工程到第一款应用：认识 Xcode 与 SwiftUI](/posts/ios-first-xcode-app/)
