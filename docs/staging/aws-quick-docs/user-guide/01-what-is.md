# Amazon Quick 是什么 - What is Amazon Quick?

> **原文链接：** https://docs.aws.amazon.com/quick/latest/userguide/what-is.html
> **文档类型：** User Guide
> **最后更新：** 2026-05-05

## 这一章讲什么

这是 Amazon Quick 官方文档的开篇页，回答"Amazon Quick 到底是什么"。核心信息是：Amazon Quick 是从原来的 QuickSight 升级扩展而来的 **AI 驱动的商业智能平台**，包含六个集成子产品，覆盖从数据可视化到工作流自动化的全链路。这一章还介绍了定价模型、访问方式和用户角色划分。

## 核心概念

### Quick 的前世今生：从 QuickSight 到 Quick Suite

Amazon QuickSight 已经品牌升级为 Amazon Quick。原来的 QuickSight 变成了 Quick 生态中的一个子产品 **Amazon Quick Sight**（注意中间有空格了），专注数据可视化。所有现有的 QuickSight API、SDK 和集成保持不变，不需要改代码。

（Mac 老师层面：这是一次典型的 AWS 产品线整合，把 BI 工具扩展成了一个平台级产品，类似 SageMaker 从单一训练服务扩展成 SageMaker Suite 的路径。）

### Quick 的六大子产品

| 子产品 | 定位 | 一句话说明 |
|---|---|---|
| **Amazon Quick Sight** | 数据可视化 | 就是原来的 QuickSight，做 dashboard、报表、嵌入式分析 |
| **Amazon Quick Flows** | 工作流自动化 | 把数据分析流程串成自动化工作流 |
| **Amazon Quick Automate** | 流程优化 | 更高层的自动化，优化业务流程 |
| **Amazon Quick Index** | 数据发现 | 帮你找到散落在各处的数据资产 |
| **Amazon Quick Research** | 综合分析 | AI 驱动的深度研究分析 |
| **Apps** | Web 应用构建 | 在 Quick 里构建和发布交互式 Web 应用 |

Lindsey 可以这样理解：想象你在大学做一个数据分析项目。Quick Sight 是你画图表的工具（像 Tableau），Quick Flows 是你把"抓数据→清洗→画图→发邮件"这些步骤串起来自动跑的东西，Quick Index 是帮你找学校各个数据库里有什么数据的搜索引擎，Quick Research 是一个 AI 助手帮你做深度分析。

### SPICE 内存引擎

Quick 内置了 **SPICE**（Super-fast, Parallel, In-memory Calculation Engine）作为分析引擎。数据被加载到 SPICE 内存中后，查询速度非常快，不需要每次都去源数据库跑 query。

### AI Agent 能力

Quick 支持通过自然语言对话和 AI Agent 来完成分析任务。你可以用聊天的方式问问题，AI 会帮你生成可视化、跑分析、甚至创建自动化任务。这些 AI Agent 还可以通过浏览器扩展、Slack 和 Microsoft Office 插件嵌入到日常工具中。

## 关键机制 / 工作原理

### 账户体系：两种入口

Quick 有两种完全不同的账户入口，这点很重要：

1. **Standalone 账户**（quick.aws.com）：不需要 AWS 账户，用邮箱或社交登录就能注册。分 Free / Free Trial Plus / Paid Plus 三档。适合个人和小团队快速上手。
2. **AWS Console 账户**：通过 AWS 管理控制台访问，用 IAM Identity Center 或 IAM 认证，走标准 AWS 计费。适合企业级使用。

### 功能分层：Free/Plus vs Professional/Enterprise

| 功能 | Free/Plus | Professional/Enterprise |
|---|---|---|
| AI Chat、Agent、Spaces、Flows、Research、Apps、Extensions | 有 | 有 |
| Quick Sight dashboards、Quick Automate | **无** | 有 |
| API 访问、IAM 管理、AWS Console 管理 | **无** | 有 |

关键区别：Free/Plus 能用 AI 聊天和基础功能，但 **Quick Sight 的完整 dashboard 能力和 Quick Automate 只有企业级订阅才有**。API 访问也仅限企业级。

### 用户角色：三层权限

- **Reader**（读者）：消费数据，用 AI 聊天提问，看 dashboard，但不能创建数据集或 Agent
- **Author**（作者）：在 Reader 基础上，可以创建 dataset、dashboard、automation 和 Agent
- **Administrator**（管理员）：拥有全部权限，负责用户管理、成本监控和数据源维护

每种角色都有标准和 Pro 两种订阅类型，Pro 解锁更高级的工具。

### 安全机制

- 支持行级别安全控制（Row-Level Security）
- 数据静态加密和传输加密
- 与 IAM Identity Center 集成实现联邦登录和 SSO
- AI 的响应和可视化结果会遵守用户权限（这点很重要：不会因为用了 AI 就绕过权限控制）

## 实际用途 / 应用场景

对 Lindsey 来说，这是你实习期间要深入了解的产品全貌。Quick 本质上是 AWS 在"用 AI 让所有人都能做数据分析"这个方向上的平台级产品。在实际工作中：

- 企业用 Quick Sight 做内部数据 dashboard（销售报表、运营监控等）
- 用 Quick Flows 把重复性的数据分析任务自动化
- 用 AI Agent 让非技术人员也能通过自然语言提问获得数据洞察
- 通过 Embedded Analytics 把分析能力嵌入到客户自己的应用里

## 与其他 Quick Suite 子产品的关系

这一章是总览页，介绍了所有六个子产品的定位。后续文档会逐个深入每个子产品。这里最重要的理解是：**Quick 不是一个单一工具，而是一个平台**，Quick Sight 只是其中的可视化模块。

## Mac 老师的补充解读

（待 Mac 老师在 Q&A 中补充）

## 待深入的问题

- Quick Flows 和 Quick Automate 的具体区别是什么？文档里说一个是"workflow automation"一个是"process optimization"，但边界不太清晰
- SPICE 引擎的容量限制和定价模型是怎样的？不同订阅层级的 SPICE 配额差异
- Quick 和 Amazon Q Business 的集成具体能做什么？文档提到可以连接 Q Business 应用
- Apps 功能（构建 Web 应用）的技术栈和能力边界是什么？
- 各 Region 的可用性差异——是否所有子产品在所有 Region 都可用？
