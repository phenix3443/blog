---
title: "iOS 从零到上架 10｜把发布流程自动化：Xcode、Fastlane、API 密钥和 CI 怎样配合"
description: "用清楚的阶段组织 iOS 自动发布，比较 Fastlane、ASC CLI 与 EAS，解释团队和个人 API 密钥，以及自动化仍需人工判断的边界。"
slug: ios-release-automation
date: 2026-12-06T12:10:00+08:00
draft: false
capitalize_titles: false
comment: false
toc: true
reward: false
math: false
series: [ios-app-release]
categories: [软件工程]
tags: ["ios", "fastlane", "ci", "app-store-connect"]
---

[系列目录](/ios-app-release/) · 官方规则核对：2026-12-06。第一次上架手工点击，有助于认识后台。第二次仍然从聊天记录找密码、猜电脑上保存的哪个安装包最新、重新粘贴中英文介绍，就容易出错了。自动化的价值，是让已经理解的步骤可以重复执行，并把目标和结果记录下来。

<!--more-->

## 先分配工具职责

把手工步骤写成程序文件（脚本），交给本地电脑或 CI 运行前，先分清工具职责。

| 工具 | 主要职责 |
| --- | --- |
| Xcode / xcodebuild | 将代码变成可运行的 App（编译）、测试、打包保存（归档）并配合签名验证发布身份 |
| Fastlane | 将构建、上传、资料和提审串成可执行步骤 |
| ASC CLI | 通过命令行查询或操作 App Store Connect，安排资料更新、提审等商店步骤 |
| EAS | 提供云构建、提交与相关工作流，也支持用 Xcode 开发的工程 |
| 持续集成（CI） | 例如提交代码后，在配置好的 Mac 上自动执行这些步骤 |

[Fastlane](https://docs.fastlane.tools/)、[ASC CLI](https://github.com/rorkai/App-Store-Connect-CLI) 和 [EAS](https://docs.expo.dev/build/introduction/)有能力重叠，不是必须全部安装。ASC CLI Skills 和 Expo（EAS 的提供方）官方技能，是教 AI 助手操作这些工具的说明。一个项目用一个文件或命令统一安排发布。已有 Xcode + Fastlane 路径通过验证，就继续用；需要云端 Mac 环境或多人协作时，再比较 EAS 等方案的实际成本与适配。文档说支持、配置能解析和真实上传成功，是三种不同证据。

## API 密钥解决什么

选定执行工具后，访问后台时网页用账号登录，自动化工具则用 App Store Connect API 密钥获得授权。它包含下载的 `.p8` 私钥文件以及对应标识，但不替代第 03 篇讲的应用签名材料。

团队 API 密钥配置需要密钥标识（Key ID）、签发者标识（Issuer ID）与私钥。团队密钥可按角色限制操作，但不能只限定某一个 App，会作用于账号下所有应用；个人 API 密钥不设置 Issuer ID，其访问取决于所属用户的权限和应用范围。应核对个人密钥的实际角色与应用范围。它还有不能管理相关签名资源等限制，见[官方 API 密钥文档](https://developer.apple.com/documentation/appstoreconnectapi/creating-api-keys-for-app-store-connect-api)。私钥只提供一次下载机会，应在生成时安全保存；丢失后不能从 Apple 再次下载同一份私钥，需要按权限重新生成并更新配置。Team ID 和 Issuer ID 不能互填。请求返回 `401` 时，先检查密钥类型、标识与授权，不要立刻删除重建所有密钥。

## 凭据放在哪里

拿到密钥等凭据后，先定好安全保存方式：公开仓库只放变量名称和占位示例。私钥、证书导出密码及审核登录使用本地受保护文件或 CI 的秘密存储，不打进客户端包，不写进日志。本地 `.p8` 文件可以限制为仅所有者读写，例如 `chmod 600`。CI 在临时目录安全创建文件，使用临时钥匙串并在任务结束时清理。base64 只用于方便传输，编码后的密钥同样存于受保护文件或秘密存储。Fastlane 的依赖版本通过 `Gemfile` 与锁文件固定；命令统一经 `bundle exec fastlane` 执行，避免本地与 CI 偷偷用了不同版本。签名与 CI 配置可参考[官方 GitHub 指南](https://docs.fastlane.tools/best-practices/continuous-integration/github/)。

## 把一个大按钮拆成六个阶段

凭据存好、环境固定后，把发布任务按顺序拆成六个阶段执行。

```text
查询状态 → 检查与构建 → 上传 → 等待处理
                              ↓
回读提交结果 ← 提审预检与提交 ← 更新商店资料
```

每个阶段都带明确应用、版本和构建号。上传使用本次生成的产物，关联使用明确构建 ID 或号码，不用“最新一个”猜测；并行构建和失败重试时，“最新”可能根本不是你刚验收的那份。先在项目 `Fastfile` 中实现并验证相应 lane（可执行步骤），再运行下面这些自定义命令：

```bash
bundle exec fastlane ios status
bundle exec fastlane ios build
bundle exec fastlane ios upload
bundle exec fastlane ios metadata
bundle exec fastlane ios submit
```

构建可调用 `build_app`，上传测试版可用 `upload_to_testflight`，资料与提交可用 `upload_to_app_store`，参数职责见 [deliver 文档](https://docs.fastlane.tools/actions/deliver/)。

## 防止自动化替你重复提审

步骤能重复执行后，先核对后台当前进度：写入前先读版本状态。正在审核、已批准或已发布时，应按允许的操作和原授权处理，不要自动撤回或改写。构建、资料更新、提审与自动公开发布也要独立设置，不能默认“脚本跑完就全公开”。提交后再查 Apple 返回的实际状态和构建关联。日志显示命令退出码 0 时，成功只报告到已经验证的阶段。

中英文文案和截图按语言目录管理，截图再分设备类别。公开资料与私密审核信息分开，更新时复用同一来源，减少网页与脚本各改一套的问题。

## 哪些事情仍要人判断

脚本接管执行与状态核验后，账号首次验证、法律协议、税务声明和某些权限授权，可能仍需本人或网页处理；真机体验和截图也需要验收。建立自己的发布流程时，依次留下只读鉴权、签名构建、上传处理、资料更新和实际提审证据；不要为了补一条测试记录撤回正在审核的应用。这些证据连成一条发布记录，记清应用归属、代码提交、产物版本、测试环境、Apple 接收情况和当前可下载状态。

---

[上一篇：09｜上架以后怎么更新：版本、数据迁移、逐步发布与故障处理](/posts/ios-app-updates-maintenance/)
