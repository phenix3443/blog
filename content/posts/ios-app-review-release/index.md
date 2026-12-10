---
title: "iOS 从零到上架 08｜首次提交审核：从准备资料到真正公开下载"
description: "按步骤选择构建、提交 App Review、理解审核状态并处理驳回，区分等待审核、审核通过、手动发布和地区实际可用。"
slug: ios-app-review-release
date: 2026-12-06T12:08:00+08:00
draft: false
capitalize_titles: false
comment: false
toc: true
reward: false
math: false
series: [ios-app-release]
categories: [软件工程]
tags: ["ios", "app-review", "app-store-connect", "release"]
---

[系列目录](/ios-app-release/) · 官方规则核对：2026-12-06。

想让别人从商店下载应用，把安装包（也叫“构建”）和截图传到苹果管理后台 App Store Connect 后，还要提交审核。何时上线，取决于是否真正提交、审核结果和发布方式。

这一篇沿着一个明确版本走完审核流程。

<!--more-->

## 提交之前先固定目标

传好安装包后，先写发布记录：

```text
应用：口袋清单
版本：1.0.0
构建：3
代码：本次验证过的 Git 提交
环境：正式服务，或无需联网的本地模式
```

这些只是示例，不是真实提交记录。对外版本号和每次打包的构建号要与测试包一致。否则就可能测了构建 3，却给审核选了还有问题的构建 2。

确认核心路径已真机验证，商店介绍对应实际能力；如果应用依赖服务器，从外部网络实际测一次，确保苹果审核人员能正常访问服务。

## 最后检查四组内容

定好版本后，第一组是程序：图标、启动、关键功能、设备适配、崩溃与数据保存。第二组是商店资料：截图、语言、分级、支持网址、隐私和版权。第三组是审核条件：联系人、登录、必要配置和操作说明。第四组是业务条件：价格、地区、协议与合规问题。

提交时后台会提示填报出口合规（对外分发时的加密申报），要按应用和第三方代码库的实际加密情况回答。是否豁免、是否需要文件，按 [Apple 出口合规说明](https://developer.apple.com/help/app-store-connect/manage-app-information/overview-of-export-compliance/)核对，不能为了消除提示一律选择“没有加密”。

后台显示的必填校验只是其中一部分。它能发现空字段，通常不能替你判断演示密码实际能不能登录，或第一张截图是不是放错语言。

可按[正式提交流程](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/submit-an-app/)操作，检查版本是否已关联正确构建，并完成实际“提交审核”，不要只停在保存资料或加入待提交列表。

## 选好审核通过后的动作

提交时还要选发布方式：手动发布、审核通过后自动发布，或通过且不早于指定日期发布。首次上线想再做一次确认，可以选择手动发布，但要记得审核通过后还有一步。

“指定日期”不能保证 Apple 一定在那之前完成审核。发布选项的含义见[官方发布方式说明](https://developer.apple.com/help/app-store-connect/manage-your-apps-availability/select-an-app-store-version-release-option/)。

## 看懂状态，才知道还缺什么

提交后按后台状态看审核进度：

| 后台状态示例 | 当前含义 | 接下来关注什么 |
| --- | --- | --- |
| Prepare for Submission | 仍在准备 | 缺项与构建关联 |
| Waiting for Review | 已提交并等待审核 | 通知与审核条件是否持续有效 |
| In Review | 正在审核 | 是否收到问题或补充要求 |
| Rejected | 本次有未通过项 | 具体条款、说明与复现 |
| Pending Developer Release | 已通过，等开发者发布 | 按原定计划执行发布 |
| Ready for Distribution | 版本达到可分发状态 | 各地区可用性和实际商店页面 |

后台措辞会变化，以上不是所有可能状态。查[应用与提交状态说明](https://developer.apple.com/help/app-store-connect/reference/app-information/app-and-submission-statuses/)，同时检查地区是否显示 Available，以及商店链接是否能实际提供下载。搜索结果可能另有索引延迟，搜不到不必然等于无法下载。

## 收到驳回不要先重传相同的包

收到 Rejected 后，先判断是资料问题、功能缺陷、访问条件还是政策理解差异。资料错误可能只需改资料；代码问题通常要修复、增加构建号、重新测试上传。

回复审核团队时，给出事实和路径：在哪个页面、点击什么、预期是什么、已做哪些修正。认为有误解时先澄清；确有争议可按官方渠道申诉。不要承诺自己没有验证的功能。

网页外壳同样要提供完整、适合移动设备的功能，不能因为使用了 Capacitor 就保证通过。Apple 有最低功能与完整性要求；参考[审核说明](https://developer.apple.com/app-store/review/guidelines/#minimum-functionality)判断产品价值，而不是把“能加载网址”当作充分条件。

## 怎样认定首次上架完成

发布后，核对正式版本、目标地区、价格和真实下载页面；安装商店分发版本，再走一次最关键的使用路径。若你的账号已购买过应用，页面可能显示重新下载，不能单凭这个界面判断新用户看到的价格。

记录通过、发布和实际可用的时间。支持渠道、演示服务与必要监控继续保持运转。用户安装应用后，下一件事就是准备可靠更新。

---

[上一篇：07｜收费之前：买断、内购、协议、税务和小型企业计划](/posts/ios-pricing-tax-agreements/) · [下一篇：09｜上架以后怎么更新：版本、数据迁移、逐步发布与故障处理](/posts/ios-app-updates-maintenance/)
