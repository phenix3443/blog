---
title: "iOS 从零到上架 02｜从空白工程到第一款应用：认识 Xcode 与 SwiftUI"
description: "在 Xcode 创建 SwiftUI 应用，理解工程、Target、Scheme、模拟器和最低系统版本，并做一个可验证的本地计数实验。"
slug: ios-first-xcode-app
date: 2026-12-06T12:02:00+08:00
draft: false
capitalize_titles: false
comment: false
toc: true
reward: false
math: false
series: [ios-app-release]
categories: [软件工程]
tags: ["ios", "xcode", "swiftui", "swift"]
---

[系列目录](/ios-app-release/) · 官方规则核对：2026-12-06。

第 01 篇讲清了开发者账号怎么选，用免费身份就能在 Mac 上安装开发工具 Xcode 开始学习。本系列以清单应用“口袋清单”为背景，本篇只做其中的“完成事项计数”实验来熟悉工具。你会用自带的虚拟 iPhone 模拟器跑起界面，实现点击按钮累加、重新计数，重启应用后仍保留数字。

<!--more-->

## 创建工程时怎么填

从 Mac App Store 或 Apple 官方渠道安装兼容当前 Mac 系统的 Xcode，用它创建存放代码和设置的工程。首次启动安装 iOS 平台支持和模拟器运行环境。选择新建项目中的 iOS App 模板；不同 Xcode 版本可能先显示“App”，再让你选择模板。产品名可以填 `PocketList`，界面选择 SwiftUI、语言选择 Swift。数据存储 Storage 选 None，云同步 Host in CloudKit 保持未勾选。组织标识可自拟 `cn.zhangsan`，把 `zhangsan` 换成自己的名字，与产品名组成应用唯一标识 Bundle ID，真机运行时按 Xcode 重名提示修改。具体按钮布局以[创建 Xcode 项目文档](https://developer.apple.com/documentation/xcode/creating-an-xcode-project-for-an-app)和当前安装版本为准。

## 只认识五个位置

建好后，左侧蓝色工程图标管理文件，点它找 TARGETS；顶部选方案和设备，中央改代码，底部看日志。

| 位置或名词 | 现在需要知道什么 |
|---|---|
| 工程（Project） | 组织源文件和配置 |
| 构建目标（Target） | 把代码变成应用叫构建；选 PocketList，测试包检查代码 |
| 构建方案（Scheme） | 设置构建、运行和测试；本次用默认 PocketList |
| 运行设备 | 这次在模拟器还是实际 iPhone 上执行 |
| 编辑区与调试区 | 改代码、看错误和运行日志 |

工程设置中的 Deployment Target 是最低支持版本。软件开发工具包（SDK）随 Xcode 安装，提供生成应用所需功能。新工具也能支持旧系统；系统功能接口（API）的支持版本看 Xcode 提示，计数实验用默认设置。

## 做一个可重复的小实验

认清编辑区和运行设备后，就可以动手把模板改成计数界面，先保留模板生成的应用入口文件。找到包含 `ContentView` 的 Swift 文件，将该视图替换为：

```swift
import SwiftUI

struct ContentView: View {
    @AppStorage("completedCount") private var count = 0

    var body: some View {
        VStack(spacing: 20) {
            Text("今天完成了 \(count) 件事")
                .font(.title2)

            Button("完成一件") {
                count += 1
            }
            .buttonStyle(.borderedProminent)

            Button("重新计数") {
                count = 0
            }
        }
        .padding()
    }
}
```

`ContentView` 描述屏幕内容。`VStack` 将内容纵向排列，按钮后面的代码在点击时执行。`@AppStorage` 把这个小数值保存在用户偏好中，重新启动应用仍可读取；它适合这个实验。替换完成后，在顶部选择一个已安装的 iPhone 模拟器，然后点击运行。第一次启动可能需要下载运行环境或等待模拟器开机，先看 Xcode 是否报告具体错误，不要反复点击运行。

## 怎样判断真的做对了

点击三次“完成一件”，应看到数字 3。停止运行，再重新运行同一个模拟器中的应用，数字应保留。点击“重新计数”，应回到 0。如果点击无反应，先确认模拟器里前台运行的是刚构建的应用。如果数字重启后变回 0，检查是否用了 `@State`、换了 Bundle ID、清除了模拟器数据，或者实际上启动了另一台模拟器。卸载应用后本地数据通常会被移除。[运行到模拟器或真机](https://developer.apple.com/documentation/xcode/running-your-app-on-simulated-or-physical-devices)是排查工具差异的官方入口。

## 从实验走到可用产品，还差什么

完整口袋清单至少还需要添加事项、完成与撤销、删除、空列表提示、持久化和失败处理。计数实验只教会我们“界面读取数据，操作改变数据，再把必要数据保存下来”。如果你已有网页产品，也可以选择 Capacitor 等方式共用界面，但仍需要 iOS 工程、签名、真机测试和审核。原生 SwiftUI、跨平台框架和网页外壳是实现路线。无论选哪条路线，先用 Git 保存能运行的代码，再逐步增加功能。

---

[上一篇：01｜注册开发者账号：免费、付费、个人和团队怎么选](/posts/ios-developer-account/) · [下一篇：03｜签名到底在做什么：证书、私钥、应用标识与描述文件](/posts/ios-signing-explained/)
