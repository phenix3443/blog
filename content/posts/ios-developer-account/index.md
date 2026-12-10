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

[系列目录](/ios-app-release/) · 官方规则核对：2026-12-06。

第一次进入 Apple 开发者网站，你会遇到“注册过”“付过年费”和“可以收款”三种状态。它们一步步解锁：免费注册用于在自己手机上测试，付过年费才能提交上架，办好收款才能销售收费应用。这一篇的目标是让你知道自己的身份是什么、资源在哪里管理，以及什么时候才需要付费。

<!--more-->

## 从一个 Apple 账号开始

先从账号说起：注册开发者直接用你平时登录 iPhone 的 Apple 账号。进入 [Apple Developer](https://developer.apple.com/account/)，按页面要求接受开发者协议，就能免费注册开发者。

注册之后，除了公开的文档和视频，还能下载系统测试版、在论坛发帖和提交反馈，也能在 Xcode 里用个人测试团队（Personal Team）把应用装到自己的手机上。[官方账号说明](https://developer.apple.com/help/account/basics/about-your-developer-account/)列出了这些区别。这个账号要对协议和应用负责，所以用自己的账号注册，密码只留在自己手里；以后和别人合作，就在后台邀请对方加入。

## 免费身份能走到哪一步

注册好之后，免费身份已经够你把应用装上自己的手机：你可以安装 Xcode、学习 Swift、运行模拟器，并把自己的测试应用装到个人设备。免费签名只适合自己开发测试，在时间和数量上都有具体限制。截至本文核对时，Apple 列出最多 10 个 App ID、3 台注册设备、每台最多 3 个此类测试应用；免费描述文件签发 7 天后到期，需要重新构建安装。7 天期限只针对免费账号装在自己手机上的测试版。具体口径见[个人测试团队说明](https://developer.apple.com/help/account/basics/about-your-developer-account/#enable-a-personal-team-in-xcode)。对初学者来说，先用免费身份跑通一个应用很合理。等你想让朋友用 TestFlight 试用，或者准备上架，再加入付费的 Apple Developer Program。

## 付费会员买到什么

加入这项付费计划，标准年费是 99 美元，部分地区按当地货币收费。付费后多出来的，主要是把应用交给别人安装（TestFlight 和上架），以及管理证书等签名资源。打开[计划注册页](https://developer.apple.com/help/account/membership/program-enrollment/)，按你的真实身份选择个人或组织，完成双重认证、身份核验、协议与付款。付款成功后，再确认会员状态已经有效，才算开通全部权限。

注册时要选个人还是组织：个人同样能卖收费应用；组织要有公司等法律实体和能代表它签约的人，并使用正式的组织名称。选个人的话，商店页面的卖家一栏会显示你的法定姓名，付款前要想清楚。

## “我只有一个人，为什么还有团队”

付费之后，你会在后台到处看到“团队”这个词。它指的是应用和签名资源归谁所有，一个人注册也算一个团队。Team ID 是 Apple 为会员身份分配的标识；Bundle ID 标识具体应用。

![四种编号像四样日常证件：Apple 账号像身份证，回答你是谁；Team ID 像工牌，回答你属于哪个团队；Bundle ID 像产品条码，回答是哪款应用；商店 Apple ID 像商品标签上的上架编号，回答商店里是哪条记录。](account-ids.svg)

| 名称 | 回答的问题 | 查看位置 |
|---|---|---|
| Apple 账号 | 谁在登录？ | Apple 账号设置 |
| Team ID | 哪个开发者身份拥有资源？ | Developer 账号的会员详细信息 |
| Bundle ID | 哪个应用？ | Xcode 与应用标识配置 |
| 商店数字 Apple ID | 哪条商店应用记录？ | App Store Connect 的应用信息 |

可对照 [Team ID 官方定义](https://developer.apple.com/help/glossary/team-id)。

## 两个后台分别管理什么

表里的编号分别在两个后台查看和管理：去 [Apple Developer 账号](https://developer.apple.com/account/)查看会员与签名资源；去 [App Store Connect](https://appstoreconnect.apple.com/)管理应用、构建（安装包）、TestFlight、价格、审核和销售。成员邀请与应用访问权限在 App Store Connect 的“用户和访问”中管理。个人开发者邀请的协作者只获得商店后台权限；组织的团队权限安排有所不同，按[官方角色说明](https://developer.apple.com/help/account/access/roles/)核对。如果别人的付费团队邀请你协助，用免费账号就能加入，能做什么由对方给你的角色决定。

## 注册完检查这些结果

注册完成后，花几分钟核对一下：能看到正确的会员身份与有效期，能找到 Team ID，能用同一个账号登录 App Store Connect。以后加入多个团队时，做应用前先确认当前选中的是哪个团队。把续费提醒放进日历，记录应用归属，协作者按职责分配权限。要卖收费应用，还要另外签收费协议、填好银行卡和税务信息，第 07 篇会接着讲。

---

[上一篇：00｜从零理解 iOS：一款 App 怎样走到用户手机上](/posts/ios-release-roadmap/) · [下一篇：02｜从空白工程到第一款应用：认识 Xcode 与 SwiftUI](/posts/ios-first-xcode-app/)
