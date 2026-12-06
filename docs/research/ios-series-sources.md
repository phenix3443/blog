# iOS 零基础博客：官方事实核对

核对日期：2026-12-06。只读调研，未访问或更改任何开发者账号。以下为概念与规则清单，不是实机执行记录；页面入口与最低提交要求应在实际操作时再次核对。

## 1. 免费注册与付费会员

大部分 Apple 开发文档、示例、视频无需登录。免费注册后可下载 Xcode 和系统测试版、参与论坛、反馈问题，并在 Xcode 使用 Personal Team 给自己的设备装测试应用。当前官方列明：最多 10 个 App ID、3 台注册设备；每台最多装 3 个这类测试 App；免费描述文件签发后 7 天到期，届时需重新构建安装。这些限制不是 App Store 正式应用的使用期限。

来源：[Developer account overview](https://developer.apple.com/help/account/basics/about-your-developer-account)。

Apple Developer Program 标准年费为 99 美元，支持地区会按当地货币收费，实际价格以注册页为准。加入会员主要增加高级能力、签名管理和正式分发，不会把 Xcode 换成另一个“专业版”。个人与组织都可以加入，组织须具备能与 Apple 签约的法律实体资格；个人账号不是只能发免费 App。

来源：[Enrollment](https://developer.apple.com/help/account/membership/program-enrollment/)。

## 2. 身份、应用与后台

Team ID 是 Apple 分配给开发者计划会员的 10 字符标识，在开发者账号的 Membership details 查看。它代表会员归属，不是 App 名称、Bundle ID 或 API 密钥的 Issuer ID。

来源：[Team ID](https://developer.apple.com/help/glossary/team-id)。

Bundle ID 是应用在系统中的唯一标识，Xcode 和 App Store Connect 必须一致；上传构建后不能随意改成另一个值当作同一应用。App Store Connect 还会生成数字 Apple ID；SKU 是开发者自定的内部管理编号，不展示给用户。更新版本应沿用同一应用记录。

来源：[App and compliance information](https://developer.apple.com/help/app-store-connect/reference/app-information/app-and-compliance-information)、[Create a new version](https://developer.apple.com/help/app-store-connect/update-your-app/create-a-new-version)。

## 3. 签名材料

开发证书用于在 Apple 设备运行开发版本，分发证书用于分发或上传。开发描述文件把 App ID、开发证书和注册设备等授权关系组合起来；启用 Xcode 自动签名时，Xcode 可以管理开发描述文件。不能把 API 密钥当代码签名证书，也不要把“证书文件”误认为一定包含私钥；项目迁移需保留合法授权的签名私钥与证书。

来源：[Certificates overview](https://developer.apple.com/help/account/certificates/certificates-overview)、[Create a development provisioning profile](https://developer.apple.com/help/account/provisioning-profiles/create-a-development-provisioning-profile)。

## 4. 真机测试与开发者模式

通过 Xcode 将开发版装入真机，需要配对、信任及设备允许调试。支持开发者模式的系统中，入口在“设置 → 隐私与安全 → 开发者模式”，开启后需重启、再次确认并可能输入设备密码。该入口通常要先发起配对才显示。开发者模式针对 Xcode/开发签名安装，不应写成“所有使用 App 的人都要开”；老系统也不应强找同一个开关。

来源：[Enabling Developer Mode on a device](https://developer.apple.com/documentation/xcode/enabling-developer-mode-on-a-device)。

## 5. 构建、版本与上传

一个构建由 Bundle ID、版本号和构建号的组合识别。版本号可理解为用户看到的产品版本，构建号区别同一版本的不同打包结果。上传时 Apple 从包中读取标识与版本来关联商店记录；上传后仍需 Apple 处理，不能把“上传成功”写成“已上架”。再次上传应增加构建号；正式更新须创建递增的商店版本并选择新构建。

来源：[Upload builds](https://developer.apple.com/help/app-store-connect/manage-builds/upload-builds)、[Create a new version](https://developer.apple.com/help/app-store-connect/update-your-app/create-a-new-version)。

## 6. TestFlight

内部测试面向有相应应用访问权限的 App Store Connect 用户，外部测试面向邀请的测试者；当前限额为最多 100 名内部、10,000 名外部测试者。每个构建测试有效期为 90 天。首次外部测试构建需要通过 TestFlight 的审核，后续构建也可能要求审核，不应保证“一次过了以后永远免审”。这与正式 App Store 审核是不同阶段。

来源：[TestFlight overview](https://developer.apple.com/help/app-store-connect/test-a-beta-version/testflight-overview/)、[TestFlight](https://developer.apple.com/testflight/)。

## 7. 审核与公开发布

提交前应提供审核所需的有效演示账号或功能完整的演示模式，以及需要的后台、硬件和说明；不能假设审核员有开发者本人的账号或本地服务器。App Review 会审核每个提交版本，上传、准备资料、加入待审提交、真正提交审核是不同操作。不能承诺固定审核时长。

来源：[App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)、[Provide information for a complete review](https://developer.apple.com/help/app-review/before-submitting-for-review/complete-review/)、[Overview of submitting for review](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/overview-of-submitting-for-review)。

审核通过后可以手动发布、自动发布，或审核通过且不早于指定日期发布。Pending Developer Release 表示仍需开发者发布；Waiting for Review 只是已排队。还要核验各地区 Available 状态，不能只看到绿色就声称全球均可下载。

来源：[Select an App Store version release option](https://developer.apple.com/help/app-store-connect/manage-your-apps-availability/select-an-app-store-version-release-option/)、[App and submission statuses](https://developer.apple.com/help/app-store-connect/reference/app-information/app-and-submission-statuses/)。

## 8. 更新与维护

更新沿用原应用记录，创建新版本、上传新构建、补充更新说明后再审核。App Store 不能直接回退已发布旧版本，出问题通常需修复并提交新版本。分阶段发布只适用于更新，按 7 天逐步扩大自动更新人群，但用户随时仍可手动下载；因此暂停分阶段发布不是彻底撤销或阻止所有人安装。

来源：[Create a new version](https://developer.apple.com/help/app-store-connect/update-your-app/create-a-new-version)、[Release a version update in phases](https://developer.apple.com/help/app-store-connect/update-your-app/release-a-version-update-in-phases)。

普通 Apple Developer Program 会员到期后，应用不再供下载，不能提交新应用和更新，也失去部分签名管理能力；已安装用户的 App 不会仅因该会员到期立刻全部失效。不要将企业内部分发的证书与运行期限规则混入普通 App Store 应用。

来源：[Program Renewal](https://developer.apple.com/help/account/membership/renewal)。

## 写作风险

- “审核通过”“Ready for Distribution”“某地区 Available”不是同一检查，截图或自动化只验证到哪就写到哪。
- API、证书、私钥、描述文件、Team ID、Issuer ID 各有职责；比喻后必须还原真实对应关系。
- 不在博客展示真实审核联系方式、服务器管理密码、API 私钥、设备 UDID 或真实用户数据。
- 不固定承诺 SDK 最低版本、截图尺寸、审核时长、税收待遇与地区合规；这些需要当前专题官方来源。99 美元价格须同时注明地区币种差异。
- 上述文档按官方最新页面核对，真实设备操作、签名和提审并未由本次只读调研再次执行，不把说明性流程写成实测教程。

## 商业化、隐私与自动化补充来源

- [税务资料](https://developer.apple.com/help/app-store-connect/manage-tax-information/provide-tax-information/)、[银行资料](https://developer.apple.com/help/app-store-connect/manage-banking-information/enter-banking-information/)：按真实主体回答，不将美国税表要求等同于美国税务居民身份，不替读者确定具体税率。
- [小型企业计划](https://developer.apple.com/app-store/small-business-program/)：核对收益及关联账号口径、申请与批准，不将优惠当作自动生效。
- [欧盟交易者要求](https://developer.apple.com/help/app-store-connect/manage-compliance-information/manage-european-union-digital-services-act-trader-requirements/)：交易者声明与公开联系方式，区别于私密审核联系人。
- [隐私标签](https://developer.apple.com/app-store/app-privacy-details/)、[隐私清单](https://developer.apple.com/documentation/bundleresources/adding-a-privacy-manifest-to-your-app-or-third-party-sdk)：按真实数据流及 API 使用填写，示例代码不等于完整提审工程。
- [出口合规](https://developer.apple.com/help/app-store-connect/manage-app-information/overview-of-export-compliance/)：按实际加密情况回答，不提供通用豁免结论。
- [API 密钥](https://developer.apple.com/documentation/appstoreconnectapi/creating-api-keys-for-app-store-connect-api)：区分团队和个人密钥，团队密钥不能按单一 App 隔离，私钥仅下载一次。
- [Fastlane](https://docs.fastlane.tools/)、[ASC CLI](https://github.com/rorkai/App-Store-Connect-CLI)、[EAS Build](https://docs.expo.dev/build/introduction/)：说明能力分工，不以文档支持声称项目全链路实测。

## 验证范围

文章按从身份到更新的 11 篇组织，使用虚构的口袋清单作教学例子。SwiftUI 片段在本机 Apple 工具链做过模拟器目标的类型检查；这不替代真机运行、签名和审核。站点构建、内外链接与桌面/手机排版单独验收，不操作或公开实际开发者账号的凭据、联系方式及演示密码。
