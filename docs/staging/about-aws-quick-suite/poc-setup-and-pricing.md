# Amazon Quick POC 环境搭建与成本分析

> **最后更新：** 2026-05-05
> **背景：** Mac 和 Lindsey 要在 AWS Console 中用 IAM User 登录 Quick 做 POC

---

## 1. 注册页面应该选哪个 Authentication Method？

截图中有四个选项，**选第一个：Password-based or Single-Sign On (Recommended)**。

**为什么选这个：**

| 选项 | 适用场景 | 是否支持 IAM User |
|---|---|---|
| **Password-based or SSO (Recommended)** | 在 Quick 内管理用户，或通过 SAML/OpenID Connect 联邦 IAM 用户 | **是** — IAM User 通过 IAM Federation 登录 |
| IAM Identity Center | 需要已启用 AWS IAM Identity Center（原 SSO）的组织 | 不直接支持 IAM User，需要 Identity Center |
| Single-Sign On Only | 只允许 SAML/OIDC 联邦用户，不能在 Quick 内创建用户 | 需要先配置好 IdP |
| Active Directory | 需要 AD 环境 | 不适用 |

**选第一个的理由：**
- 它是最灵活的选项，支持在 Quick 内直接创建/管理用户
- 同时支持 IAM Federation（IAM User 可以通过联邦方式登录）
- POC 阶段不需要搞 Identity Center 或 AD 这些企业级基础设施
- 注册后可以直接邀请 IAM User，最快能跑起来

**其他设置建议（截图中的选项）：**
- **Region:** US East (N. Virginia) — 没问题，Quick 在 us-east-1 功能最全
- **Encryption:** Use AWS-managed key (Default) — POC 用默认就行，不需要自带 KMS Key
- **Account name:** 当前填的 `lindsey-zhang-1205` 可以用

---

## 2. IAM User 登录 Quick 的具体步骤

### 前置条件

签注册页面的 IAM User 需要有足够的 IAM 权限。至少需要以下权限：

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "quicksight:CreateAccountSubscription",
                "quicksight:Subscribe",
                "quicksight:CreateUser",
                "quicksight:CreateGroup",
                "quicksight:RegisterUser",
                "quicksight:DescribeAccountSubscription",
                "quicksight:ListUsers",
                "quicksight:GetDashboard",
                "quicksight:*"
            ],
            "Resource": "*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "ds:DescribeDirectories",
                "ds:AuthorizeApplication",
                "ds:UnauthorizeApplication",
                "ds:CheckAlias",
                "ds:CreateAlias",
                "ds:CreateIdentityPoolDirectory",
                "ds:DeleteDirectory",
                "ds:DescribeTrusts"
            ],
            "Resource": "*"
        },
        {
            "Effect": "Allow",
            "Action": "iam:CreateServiceLinkedRole",
            "Resource": "arn:aws:iam::*:role/aws-service-role/quicksight.amazonaws.com/AWSServiceRoleForQuickSight"
        }
    ]
}
```

> **POC 简化建议：** 如果你是 admin IAM User，直接给 `quicksight:*` 权限即可。正式环境再收紧。注意 API 命名空间仍然是 `quicksight`（没改成 `quick`），因为 API 保持了向后兼容。

### 登录流程

1. 用 IAM User 登录 AWS Console
2. 搜索 "Quick" 进入服务页面
3. 完成注册（就是截图里这个页面），选 "Password-based or SSO"
4. 创建账户后，进入 Quick 管理界面
5. 在 Quick 内可以直接创建用户，或通过 IAM Federation 邀请其他 IAM User

---

## 3. POC 成本分析

### 30 天免费试用（重要！）

通过 AWS Console 注册时，**自带 30 天免费试用，最多 25 个用户**。这意味着：

> **POC 阶段如果控制在 30 天内，基本不花钱。**

### 试用期结束后的定价

| 层级 | 用户费 | 基础设施费 | 总费用（1 人） | 总费用（2 人） |
|---|---|---|---|---|
| **Professional** | $20/user/月 | $250/account/月 | **$270/月** | **$290/月** |
| **Enterprise** | $40/user/月 | $250/account/月 | **$290/月** | **$330/月** |

#### 费用拆解

**固定成本：$250/月 基础设施费（Infrastructure Fee）**
- 这是 **每个 Quick 账户** 的固定费用，不管几个用户都要交
- 这是最大的成本项
- 包含 SPICE 存储的基础配额

**用户订阅费：**
- Reader: 比 Author 便宜（具体价格需确认，可能 $5-10/月）
- Author (Professional): $20/月
- Author (Enterprise): $40/月

**按量计费的部分：**
- **Agent Hours:** $3/agent hour，按秒计费 — 这是 AI 功能的费用，类似 Bedrock 按用量计费的思路
- **SPICE 超额存储:** Enterprise 层级 $5/GB/月（超出配额后）
- **Index 存储超额:** $5/GB/月

### POC 成本评估

| 场景 | 预估月费 | 评价 |
|---|---|---|
| **30 天内试用** | **$0** | 最佳方案，先用试用期探索 |
| 试用结束后 1 人 Professional | ~$270/月 | $250 基础设施费是大头 |
| 试用结束后 1 人 Enterprise | ~$290/月 | 比 Pro 多 $20，多了 dashboard 创建和治理功能 |
| 只用 Free/Plus (quick.aws.com) | $0 或 $20/月 | 但**不支持 IAM 登录**，功能受限 |

### 成本结论

**好消息：**
- 30 天免费试用足够做 POC 了
- Agent Hours 按秒计费（$3/hour），POC 用量不会很大，几美元级别
- 没有 Bedrock 那种按 token 的计费，AI 部分已经包在订阅里 + Agent Hours 里了

**坏消息：**
- 试用期结束后，**$250/月的基础设施费是刚性成本**，1 个人用也要交
- 这不是"几百 $ per user"的问题，是"几百 $ per account"的问题
- Professional 和 Enterprise 的最低门槛都是 $270+/月

### 建议的 POC 策略

1. **现在：** 用 AWS Console 注册，选 Professional 或 Enterprise（试用期都一样免费）
2. **30 天内：** 集中探索所有功能，完成 POC 评估
3. **30 天后：** 如果还需要继续用，评估是否值得 $270+/月的投入
4. **如果只需要 AI Chat 和基础功能：** 考虑用 quick.aws.com 的 Free 计划（不走 AWS Console），$0

---

## 4. 其他注意事项

- **API 命名空间：** 虽然产品改名叫 Quick，但 API/CLI 的命名空间仍然是 `quicksight`（如 `aws quicksight list-users`）
- **Region 选择：** 注册时选的 Region 决定了 SPICE 数据存储位置，us-east-1 是最安全的选择
- **取消订阅：** 试用期内可以随时取消，不会产生费用。在 Quick 管理控制台或 AWS 账单页面操作
