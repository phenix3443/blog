---
title: "iOS 从零到上架 07｜收费之前：买断、内购、协议、税务和小型企业计划"
description: "分清开发者年费、App 买断与内购，理解收费协议、银行税务资料、地区定价和小型企业计划，避免把账号地区当作税务身份。"
slug: ios-pricing-tax-agreements
date: 2026-12-06T12:07:00+08:00
draft: false
capitalize_titles: false
comment: false
toc: true
reward: false
math: false
series: [ios-app-release]
categories: [软件工程]
tags: ["ios", "app-store", "pricing", "payments"]
---

[系列目录](/ios-app-release/) · 官方规则核对：2026-12-06。



打算让自己的 App 在 App Store 上收费时，除了应用本身，还要把收费相关的手续理清。收费还要签协议、填税表和收款银行资料。本文讲会员费与销售收入、付款方式、收费手续、佣金优惠、定价和销售地区。

<!--more-->

## 三笔钱不是一回事

规划收费之前，先把会员费、销售收入和后续维护这三笔钱分开：开发者会员费支付给 Apple，用于维持会员权益。用户购买 App 的钱来自销售；Apple 按适用条款结算，可能扣佣金、税款和其他调整。你还可能承担服务器、支持与持续维护成本。一个会员可管理多款应用，共用一份年费；各应用的销售与维护费用按适用条款处理。

## 用户在哪一步付款

| 方式 | 用户体验 | 需要考虑什么 |
|---|---|---|
| 付费下载 | 下载前购买 App | 商店定价与收费协议 |
| 免费下载、购买永久功能 | 安装后解锁 | 设置可购买的永久功能，核实付款、恢复已购功能 |
| 订阅 | 按周期获得服务 | 续费、取消、权益变化与持续服务 |

这里的“买断”还要说明是下载即付费，还是安装后购买永久解锁。两者商店配置、代码和测试不同。选好付款方式，还要按所售内容和地区核对并遵守[审核指南的支付部分](https://developer.apple.com/app-store/review/guidelines/#payments)：数字内容、实体服务适用规则不同，引导用户到 App 外付款也有专门的支付要求。

## 收费需要单独处理协议

免费应用可以在相应开发者协议下分发；提供收费应用或内购时，还要接受适用的付费应用协议，并完成后台要求的税务与银行资料。在 App Store Connect 网站的“商务”等入口查看协议状态。协议由账号持有人签署，个人账号的持有人就是你本人。核对[签署与更新协议说明](https://developer.apple.com/help/app-store-connect/manage-agreements/sign-and-update-agreements/)，确认负责签署的人和状态。资料填完后，核对协议、税表和银行账户均为 Active（有效），并核对 Apple 的结算要求。

## 为什么中国开发者也看到美国税表

Apple 的收费合同要求开发者提供相应美国税务表格；账号注册地区和税务身份不是同一个问题。美国以外的个人可能被引导到 W-8BEN，其他主体或情形可能需要不同表格，由后台问题与真实情况决定。

Apple 的[税务资料说明](https://developer.apple.com/help/app-store-connect/manage-tax-information/provide-tax-information/)解释了表格要求。身份、税号、税收协定减免资格及税收居民所在地的报税义务，按身份证明和税务材料判断，必要时咨询税务专业人士。协定条款、税率和“无关联账号”均须如实填写；关联账号指有所有权或控制关系的开发者账号。收款银行信息也应对应注册的个人或法律实体，按[银行资料要求](https://developer.apple.com/help/app-store-connect/manage-banking-information/enter-banking-information/)填写并检查验证状态。

## 小型企业计划为什么值得了解

App Store Small Business Program 为符合条件并获准参加的开发者，对适用的付费应用和内购交易提供 15% 佣金安排。计划以开发者及关联开发者账号的收益等条件判断资格，需要单独申请并获准参加。

当前官方门槛为上一日历年相关收益不超过 100 万美元，并计入关联开发者账号等要求；新开发者也有相应资格条件。这里的收益按扣除 Apple 佣金及部分税项和调整后的口径计算，不能直接替换成用户支付总额；申请、超过门槛后的处理及应用转移影响，都应看[官方计划页面](https://developer.apple.com/app-store/small-business-program/)。

没有收入的开发者也应按该页核对新开发者条件，真实披露关联情况并提交申请。提交后等确认，不能先把收入预测全部按 15% 计算。不同地区或特定协议还可能适用其他条款。

## 定价和地区分别选择

定价时，在后台选择可用的美元价格点（如想卖 6 美元），并核对其他地区的换算与税费。用户支付价格不等于你的最终到账金额；不要只用价格乘以 85% 就当财务结算结果。选择销售地区时，也要看当地合规要求。中国大陆的应用可用性可能涉及 ICP 备案及特定类别材料，按[应用信息要求](https://developer.apple.com/help/app-store-connect/reference/app-information/app-information/)核对。

向欧盟分发时，还要按真实情况申报《数字服务法》（DSA）交易者身份。个人开发者也可能属于交易者；相关地址、电话和邮箱经验证后会展示给欧盟商店用户，不要与仅供审核使用的联系人混淆。先阅读 [Apple 的欧盟交易者要求](https://developer.apple.com/help/app-store-connect/manage-compliance-information/manage-european-union-digital-services-act-trader-requirements/)，不要仅凭“我是个人”就代替事实判断。



---

[上一篇：06｜准备商店资料：截图、多语言、隐私与审核账号](/posts/ios-store-listing-privacy/) · [下一篇：08｜首次提交审核：从准备资料到真正公开下载](/posts/ios-app-review-release/)
