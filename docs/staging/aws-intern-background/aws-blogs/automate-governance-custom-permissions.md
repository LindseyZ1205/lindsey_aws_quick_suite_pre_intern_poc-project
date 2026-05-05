---
title: "博客精读 — Automate governance of Amazon Quick Suite features using custom permissions"
tier: "Tier 2"
original_url: "https://aws.amazon.com/blogs/business-intelligence/automate-governance-of-amazon-quick-suite-features-using-custom-permissions/"
publish_date: "2026-01"
---

# 博客精读 — Automate Governance of Custom Permissions

> 原文链接: <https://aws.amazon.com/blogs/business-intelligence/automate-governance-of-amazon-quick-suite-features-using-custom-permissions/>
> 发布日期: 2026 年 1 月 | AWS Business Intelligence Blog

---

## 一、为什么要读这篇博客

这篇博客和 Lindsey 的实习方向有两个重要交集：

1. **Pain Point 1 (Permission-Aware Inference)** — 但要注意区分：本文讲的是 **Feature-level permissions**（某用户能不能使用 Chat Agent / Research 等 AI 功能），而 Pain Point 1 关心的是 **Data-level permissions**（AI 在回答问题时能看到哪些数据）。两者是不同层次的权限管控，但底层 API 体系同属 Quick Suite 权限系统。

2. **Pain Point 5 (Agent Action Safety)** — 本文的 EventBridge + Lambda 自动化模式可以用来实现"Agent 做了某个动作后，自动触发安全检查 / 回滚"的安全门机制。

3. **可复用架构模式** — CloudFormation 一键部署 → EventBridge 监听事件 → Lambda 调 Quick Suite API，这条链路是 POC 项目中经常用到的 serverless 自动化骨架。

---

## 二、核心概念 — Custom Permissions 是什么

### 2.1 定义

Custom Permissions（自定义权限配置文件）是 Quick Suite Enterprise 版的一项管理功能，允许管理员精细控制用户能使用哪些 Quick Suite 功能。

**关键点：这是功能级别的开关（feature toggle），不是数据访问控制。**

### 2.2 三层权限层级

```
┌──────────────────────────────────────────────┐
│            Account Level（账户级）             │  ← 全局默认策略
│  对整个 AWS 账户下所有 Quick Suite 用户生效      │
├──────────────────────────────────────────────┤
│            Role Level（角色级）                │  ← 覆盖 Account Level
│  针对 Admin / Author / Reader 三种角色分别设置  │
├──────────────────────────────────────────────┤
│            User Level（用户级）                │  ← 覆盖 Role Level
│  针对特定用户的例外设置                         │
└──────────────────────────────────────────────┘
```

**优先级规则：** User Level > Role Level > Account Level

这意味着你可以在 Account Level 禁用某些 AI 功能（如 Chat Agents），但给特定的高级用户在 User Level 重新开启。

### 2.3 可控制的功能分类（Parent Capabilities）

| 父级能力 | 说明 | 与 AI 相关性 |
|----------|------|-------------|
| Chat Agents | 聊天代理（AI 对话助手） | 直接相关 |
| Research | AI 研究工具 | 直接相关 |
| Flows | 自动化工作流（包含 Bedrock 模型调用、UI Agent 等） | 直接相关 |
| Actions | 操作连接器 | 间接相关 |
| Automate | 自动化功能 | 间接相关 |
| Analyses | 分析功能（含 AI 辅助编辑、AI 计算） | 部分相关 |
| Dashboards | 仪表盘（含 Executive Summary 生成） | 部分相关 |
| Topics | Q 主题（自然语言查询入口） | 直接相关 |
| Scenarios | 数据场景模拟 | 间接相关 |
| Spaces | 协作空间 | 不直接相关 |
| Stories | 数据故事 | 部分相关 |
| Knowledge Base | 知识库 | 直接相关 |
| Extensions | 扩展 | 不直接相关 |

**重要的细粒度 AI 功能开关：**
- Create Chat Agents / Share Chat Agents
- Use Bedrock models for output refinement（Flows 下属）
- Enable UI agent to perform browser tasks（Flows 下属）
- Edit Visual with AI / Build Calculation with AI（Analyses 下属）
- Create Executive Summary（Dashboards 下属）
- Use internet to enhance results（独立功能）

### 2.4 相关 API

管理员需要以下 IAM 权限来操作 Custom Permissions：

```
quicksight:CreateCustomPermissions
quicksight:UpdateCustomPermissions
quicksight:DeleteCustomPermissions
quicksight:DescribeCustomPermissions
quicksight:ListCustomPermissions
quicksight:UpdateAccountCustomPermissions
quicksight:DescribeAccountCustomPermissions
quicksight:DeleteAccountCustomPermissions
```

CLI 示例 — 给某个角色应用 Custom Permissions：

```bash
aws quicksight update-role-custom-permission \
  --role AUTHOR \
  --aws-account-id 123456789012 \
  --namespace default \
  --custom-permissions-name "restrict-ai-features" \
  --region us-east-1
```

CLI 示例 — 给整个账户应用 Custom Permissions：

```bash
aws quicksight update-account-custom-permission \
  --aws-account-id 123456789012 \
  --custom-permissions-name "restrict-ai-features" \
  --region us-east-1
```

---

## 三、架构全景 — 自动化治理方案

### 3.1 解决的问题

在企业多账户环境中，当新的 Quick Suite 订阅被创建时，如何自动应用安全策略（Custom Permissions），确保新账户不会"裸奔"上线？

### 3.2 架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                         AWS Account                              │
│                                                                  │
│  ┌──────────────────┐     ┌───────────────────┐                 │
│  │  Quick Suite      │     │   CloudTrail      │                 │
│  │  Subscription     │────▶│   (API 审计日志)    │                 │
│  │  被创建           │     │                   │                 │
│  └──────────────────┘     └─────────┬─────────┘                 │
│                                      │                           │
│                                      │ API 事件                   │
│                                      ▼                           │
│                           ┌───────────────────┐                  │
│                           │  EventBridge      │                  │
│                           │  Rule             │                  │
│                           │                   │                  │
│                           │  匹配事件:         │                  │
│                           │  CreateAccount-   │                  │
│                           │  Subscription     │                  │
│                           └─────────┬─────────┘                  │
│                                      │                           │
│                                      │ 触发                      │
│                                      ▼                           │
│                           ┌───────────────────┐                  │
│                           │  Lambda Function  │                  │
│                           │                   │                  │
│                           │  1. 创建 Custom   │                  │
│                           │     Permissions   │                  │
│                           │     Profile       │                  │
│                           │                   │                  │
│                           │  2. 调用 Update-  │                  │
│                           │     AccountCustom │                  │
│                           │     Permission    │                  │
│                           │     API           │                  │
│                           └───────────────────┘                  │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐    │
│  │  CloudFormation Stack（一键部署上述全部资源）                │    │
│  └──────────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────────┘
```

### 3.3 各组件职责

| 组件 | 作用 | 类比（Lindsey 已知的概念） |
|------|------|--------------------------|
| **CloudTrail** | 记录所有 AWS API 调用。当有人调用 `CreateAccountSubscription` 时产生事件 | 类似 Python 的 logging，但是 AWS 级别的全局审计日志 |
| **EventBridge** | 事件总线 + 规则引擎。监听特定模式的事件并路由到目标 | 类似消息队列 + if/else 路由器。可以理解为"AWS 的 cron + webhook 合体" |
| **Lambda** | 无服务器函数。收到事件后执行业务逻辑 | 就是一个 Python 函数，AWS 帮你管理运行环境 |
| **CloudFormation** | 基础设施即代码。把以上组件的配置写成 YAML/JSON 模板，一键部署 | 类似 Docker Compose，但针对的是 AWS 资源而非容器 |

### 3.4 EventBridge 规则模式（推测）

博客使用的事件模式大致为：

```json
{
  "source": ["aws.quicksight"],
  "detail-type": ["AWS API Call via CloudTrail"],
  "detail": {
    "eventSource": ["quicksight.amazonaws.com"],
    "eventName": ["CreateAccountSubscription"]
  }
}
```

**解读：** 当 CloudTrail 捕获到 `quicksight.amazonaws.com` 服务的 `CreateAccountSubscription` API 调用时，EventBridge 会触发绑定的 Lambda 函数。

### 3.5 Lambda 函数逻辑（推测）

```python
import boto3
import json

def lambda_handler(event, context):
    """
    当新的 Quick Suite 订阅创建时，自动应用 Custom Permissions
    禁用 AI 功能（Chat Agents, Research, Flows 等）
    """
    client = boto3.client('quicksight')

    # 从 event 中提取账户 ID
    account_id = event['detail']['requestParameters']['accountId']

    # Step 1: 创建 Custom Permissions Profile
    client.create_custom_permissions(
        AwsAccountId=account_id,
        CustomPermissionsName='restrict-ai-features',
        Capabilities={
            'DenyedCapabilities': [
                'ChatAgents',
                'Research',
                'Flows',
                # ... 其他需要禁用的 AI 功能
            ]
        }
    )

    # Step 2: 将 Custom Permissions 应用到账户级别
    client.update_account_custom_permission(
        AwsAccountId=account_id,
        CustomPermissionsName='restrict-ai-features'
    )

    return {
        'statusCode': 200,
        'body': json.dumps('Custom permissions applied successfully')
    }
```

> 注意：以上代码为基于博客描述和 API 文档的推测重建，具体参数名可能略有差异，请以原文为准。

---

## 四、Feature Permissions vs Data Permissions — 关键区分

这是理解 Lindsey 实习 Pain Point 1 最重要的概念区分：

| 维度 | Feature-level Permissions（本文） | Data-level Permissions（Pain Point 1） |
|------|----------------------------------|---------------------------------------|
| 控制什么 | 用户能不能使用某个功能（如 Chat Agent） | AI 在回答问题时能看到哪些数据 |
| 实现机制 | Custom Permissions Profile | Row-Level Security (RLS), Column-Level Security (CLS) |
| 粒度 | 功能开关：开 / 关 | 数据行/列：哪些行、哪些列对谁可见 |
| 举例 | "张三不能使用 Chat Agent" | "Chat Agent 回答张三的问题时，只能看到华东区的销售数据" |
| API | `CreateCustomPermissions`, `UpdateRoleCustomPermission` | Dataset-level RLS/CLS 配置 |
| 与 AI 安全的关系 | 准入门控 — 谁能用 AI | 推理安全 — AI 用什么数据回答 |

**类比：** Feature Permission 像是门卡（有卡才能进实验室），Data Permission 像是实验室里的柜子锁（进了实验室也只能打开属于你的柜子）。

---

## 五、对 POC 项目的启发

### 5.1 EventBridge + Lambda 模式的通用性

本文展示的 `事件源 → EventBridge Rule → Lambda → AWS API` 模式可以改造为：

**Agent Action Safety Gate 方案：**
```
Agent 执行动作
    → CloudTrail 记录 API 调用
        → EventBridge Rule 匹配高危操作
            → Lambda 执行安全检查
                → 如果违规：回滚 / 通知 / 阻断
```

例如：如果 Agent 试图分享一个 dashboard 给外部用户，EventBridge 可以捕获 `UpdateDashboardPermissions` 事件，Lambda 检查目标用户是否为内部员工，不是则自动撤销权限。

### 5.2 CloudFormation 一键部署

博客将整个方案打包为 CloudFormation Stack，这意味着：
- POC 项目也可以用 CloudFormation / SAM / CDK 打包
- 方便在不同环境（dev / staging / prod）快速复现
- 这是 AWS 内部项目的标准交付方式

### 5.3 Custom Permissions 作为 AI 安全的第一道防线

在设计 Permission-Aware Inference 之前，先确保用户有权使用 AI 功能本身。这是权限检查的两步流程：

```
用户请求 → [Step 1] Feature Permission 检查 → [Step 2] Data Permission 检查 → AI 回答
            "你能用 Chat Agent 吗？"         "你能看哪些数据？"
```

---

## 六、关键术语速查

| 术语 | 解释 |
|------|------|
| **CloudTrail** | AWS 的全局 API 审计服务。所有对 AWS 的 API 调用都会被记录，类似安全摄像头 |
| **EventBridge** | AWS 的事件总线服务。可以设置规则监听特定事件并路由到目标（Lambda、SNS 等） |
| **EventBridge Rule** | 事件匹配规则，用 JSON 模式定义"我关心什么样的事件" |
| **Lambda** | 无服务器计算。上传一个函数（Python/Node.js），AWS 负责运行环境，按调用次数计费 |
| **CloudFormation** | 基础设施即代码服务。用 YAML/JSON 描述要创建哪些 AWS 资源，一键部署/销毁 |
| **Custom Permissions** | Quick Suite 的功能级权限控制。控制用户能否使用某些功能（而非数据访问） |
| **RLS (Row-Level Security)** | 行级安全。控制用户能看到数据集中的哪些行 |
| **CLS (Column-Level Security)** | 列级安全。控制用户能看到数据集中的哪些列 |
| **SPICE** | Quick Suite 的内存计算引擎，用于缓存数据实现高速查询 |
| **Namespace** | Quick Suite 中的逻辑隔离单元，默认为 `default` |

---

## 七、相关阅读

- 前置博客（手动配置版）: [Establishing enterprise governance in Amazon Quick Suite using custom permissions](https://aws.amazon.com/blogs/business-intelligence/establishing-enterprise-governance-in-amazon-quick-suite-using-custom-permissions/)
- 官方文档: [Creating a custom permissions profile](https://docs.aws.amazon.com/quicksuite/latest/userguide/create-custom-permisions-profile.html)
- CloudFormation 资源: [AWS::QuickSight::CustomPermissions](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-quicksight-custompermissions.html)
- EventBridge + CloudTrail 联动指南: [Create EventBridge rule to automate responses to CloudTrail API](https://repost.aws/knowledge-center/automate-eventbridge-rule-cloudtrail-api)
