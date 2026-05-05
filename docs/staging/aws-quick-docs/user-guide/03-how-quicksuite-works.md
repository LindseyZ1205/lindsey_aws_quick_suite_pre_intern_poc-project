# Amazon Quick 的工作原理 - How Amazon Quick works

> **原文链接：** https://docs.aws.amazon.com/quick/latest/userguide/how-quicksuite-works.html
> **文档类型：** User Guide
> **最后更新：** 2026-05-05

## 这一章讲什么

这一章是 Quick 平台的**架构总览**，详细介绍了六大子产品各自的工作原理和能力范围。如果说 "What is Quick" 告诉你"有什么"，这一章告诉你"每个东西怎么用、能干什么"。

## 核心概念

### Quick 的六大能力模块

Quick 不是一个单一工具，而是六个集成能力的组合：

| 模块 | 核心能力 | 对标理解 |
|---|---|---|
| **Quick Sight** | 交互式数据可视化和 BI | 类似 Tableau / Power BI |
| **Quick Flows** | 智能工作流自动化 | 类似 Step Functions + AI |
| **Quick Automate** | 业务流程自动化 | 类似简化版的 RPA |
| **Quick Index** | 数据发现和编目 | 类似 AWS Glue Data Catalog 的发现层 |
| **Quick Research** | AI 驱动的综合分析 | 类似 Deep Research / Perplexity |
| **Apps** | 构建交互式 Web 应用 | 类似 Retool / Streamlit |

## 关键机制 / 工作原理

### 1. Quick Sight — BI 可视化

这是 Quick 最成熟的模块（就是原来的 QuickSight）。典型工作流：

```
1. 创建 Analysis
2. 添加 Dataset（新建或复用已有的）
3. 选字段 → Quick Sight 自动推荐最佳图表（AutoGraph）
4. 添加更多图表、表格、ML Insight
5. 在 Sheet 上排列布局
6. 发布为 Dashboard 分享给团队
```

**能做什么：**
- 连接各种数据源（数据库、数据仓库、云服务）
- 数据准备和转换
- ML Insights（预测、异常检测）
- **Embedded Analytics** — 把分析能力嵌入到你自己的应用和网站里
- 跨组织分享 Dashboard

（Mac 老师层面：Embedded Analytics 是 Quick Sight 的一个非常重要的能力，很多 SaaS 产品用它来给最终客户提供分析功能，而不是让客户自己去 Quick Sight 控制台。API 走 `quicksight:GenerateEmbedUrlForRegisteredUser` 等接口。）

### 2. Quick Research — 深度研究

AI 驱动的大规模文档分析能力。核心场景：

- **批量文档分析** — 同时分析数百篇文档/报告/数据集，识别趋势和模式
- **自然语言探索** — 用自然语言查询跨多个数据源的复杂关系
- **智能摘要** — 从大量文档集中生成全面的摘要和洞察
- **关联发现** — AI 帮你发现人工分析难以察觉的信息关联

**典型用途：** 市场研究、竞争分析、合规审查、战略规划

Lindsey 可以这样理解：想象你要写一篇文献综述，需要读 200 篇论文。Quick Research 就是帮你快速扫描所有论文、找出关键趋势和关联的 AI 助手。

### 3. Quick Flows 和 Quick Automate — 工作流自动化

这两个模块负责把手动操作变成自动化流程，但定位不同：

**Quick Flows（交互式智能工作流）：**
- 结合 AI 处理 + 结构化自动化步骤
- 适合复杂的、需要 AI 参与决策的业务流程
- 用户可以用自然语言触发和交互

**Quick Automate（流程自动化工具）：**
- 更偏向传统 RPA（机器人流程自动化）
- 处理常见的、重复性的业务任务
- 通过 Action Connector 连接外部系统

**两者共同点：**
- 都支持与外部系统集成（通过 Action Connector）
- 都支持自然语言交互
- 都保持人类监督和控制（Human-in-the-loop）

**区别（简单理解）：**
- Flows = AI + 自动化（更智能、更灵活）
- Automate = 纯自动化（更简单、更直接）

（Mac 老师层面：这个区分和 Step Functions vs EventBridge Pipes 的关系有点类似——一个处理复杂编排，一个处理简单的点对点自动化。但 Quick 的这两个模块更偏业务用户层面，不需要写代码。）

### 4. Custom Agents — 自定义 AI 代理

Quick 允许你创建定制化的 AI Agent，关键能力：

- **领域专家** — 连接特定的 dataset、topic 和知识库，让 Agent 具备领域知识
- **任务自动化** — 通过对话界面自动执行分析任务和工作流
- **自助分析** — 让非技术用户用自然语言提问，替代传统 BI 工具的学习曲线
- **外部集成** — Agent 可以连接外部系统执行数据分析之外的操作

**配置维度：** 目标（Goals）、知识源（Knowledge Sources）、连接工具（Connected Tools）

Lindsey 可以这样理解：就像你在 ChatGPT 里创建一个 Custom GPT，但这个 Agent 可以直接查你公司的数据库、看你的 Dashboard、甚至触发自动化流程。

### 5. Spaces 和 Folders — 协作与组织

**Spaces（空间）：**
- 团队级别的协作工作区
- 聚合数据、Dashboard、知识库和上传文件
- AI Agent 的回答可以基于 Space 里的数据（Context Grounding）
- 每个团队可以有自己的 Space

**Folders（文件夹）：**
- 分析资产的层级组织结构
- 支持个人文件夹和共享文件夹
- Shared Restricted Folders 确保敏感资产只在指定范围内共享

类比：Space 像是 Slack 的 Channel（团队协作），Folder 像是 Google Drive 的文件夹（资产整理）。

### 6. Apps — 构建 Web 应用

这是 Quick 里最"新"的能力，允许你用自然语言描述需求，Quick 自动生成 Web 应用。

**关键能力：**
- **自然语言建应用** — 描述你要什么，Quick 生成可运行的应用（几分钟）
- **数据连接** — 应用可以连接数据源并操作业务系统
- **内置存储** — 应用有自己的持久化数据存储
- **嵌入 Quick Sight** — 可以直接在应用里嵌入 Quick Sight 的可视化
- **AI 推理** — 应用可以调用 AI 推理能力
- **发布分享** — 通过 URL 发布和分享应用

（Mac 老师层面：这个和 AWS 最近推的 App Studio、以及 Anthropic 的 Artifacts 思路类似——用 AI 生成应用，降低开发门槛。技术上应该是前端代码生成 + 后端 serverless 托管。）

### 7. Governance 和 Administration — 治理与管理

**身份与访问：**
- IAM Identity Center、IAM、其他 IdP 集成
- Row-Level Security（RLS）— 同一个 Dashboard，不同用户看到不同行的数据
- Column-Level Security（CLS）— 控制哪些列对哪些用户可见

**网络安全：**
- VPC 连接控制
- 网络安全配置

**监控审计：**
- 审计日志
- 用户活动追踪
- 系统使用量监控

**资源管理：**
- SPICE 容量管理
- 用户订阅管理
- 功能访问控制
- 品牌定制（白标）

## 实际用途 / 应用场景

对 Lindsey 的 POC 来说，最可能用到的模块优先级：

1. **Quick Sight** — 最核心，做 Dashboard 和数据可视化
2. **Custom Agents** — AI 对话式分析，POC 的亮点功能
3. **Quick Flows** — 自动化工作流，展示 AI + 自动化能力
4. **Apps** — 快速构建演示应用
5. **Quick Research** — 如果 POC 涉及文档分析场景
6. **Quick Index / Automate** — 进阶功能，POC 阶段可以先了解

## 与其他 Quick Suite 子产品的关系

这一章就是在讲所有子产品之间的关系。核心架构理解：

```
                    ┌──────────────────────────────────┐
                    │     Amazon Quick 平台             │
                    │                                  │
                    │  ┌─────────┐  ┌──────────────┐  │
                    │  │ Spaces  │  │ Custom Agents│  │
                    │  │ Folders │  │    (AI)      │  │
                    │  └────┬────┘  └──────┬───────┘  │
                    │       │              │           │
  ┌─────────┐      │  ┌────┴──────────────┴────┐     │
  │ 数据源   │─────►│  │      Quick Sight       │     │
  │ DB/S3/  │      │  │    (BI 可视化引擎)      │     │
  │ SaaS    │      │  │     SPICE 内存引擎      │     │
  └─────────┘      │  └────────────────────────┘     │
                    │       │              │           │
                    │  ┌────┴────┐  ┌─────┴────────┐ │
                    │  │ Flows   │  │  Research     │ │
                    │  │Automate │  │  Index        │ │
                    │  └─────────┘  └──────────────┘ │
                    │              │                   │
                    │         ┌────┴────┐             │
                    │         │  Apps   │             │
                    │         └─────────┘             │
                    │                                  │
                    │  Governance & Administration     │
                    └──────────────────────────────────┘
```

**关键关系：**
- Quick Sight 是数据基座，其他模块都可以消费它的数据和可视化
- Spaces 是协作层，横跨所有模块
- Custom Agents 是 AI 交互层，可以调用所有模块的能力
- Apps 可以嵌入 Quick Sight 的 visual
- Governance 覆盖全平台

## Mac 老师的补充解读

（待 Mac 老师在 Q&A 中补充）

## 待深入的问题

- Quick Flows 和 Quick Automate 的具体技术实现差异？底层是否复用了 Step Functions / EventBridge？
- Custom Agent 的知识库是怎么实现的？是否用了 Bedrock Knowledge Base / RAG？
- Apps 生成的应用底层技术栈是什么？前端框架？后端运行时？
- Embedded Analytics 的具体集成方式和限制？
- Row-Level Security 的性能影响？大规模数据下的表现？
