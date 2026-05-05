# Amazon Quick Flows 全面梳理

> **原文链接：** https://docs.aws.amazon.com/quick/latest/userguide/using-amazon-quick-flows.html（及全部子页面）
> **文档类型：** User Guide
> **最后更新：** 2026-05-05

---

## 这一章讲什么

Quick Flows 是 Quick 里的"轻量级工作流编排工具"。你定义一串步骤（收集输入 → AI 处理 → 查数据 → 调外部系统 → 输出结果），然后一键运行或定时跑。不需要写代码，用自然语言描述就能创建。

---

## Quick Flows 到底是什么——三个类比帮你秒懂

### 给 Mac 的类比

**Flows ≈ 一个用自然语言定义的 LLM Agent Orchestration Pipeline，但没有代码层。**

你可以把它理解为：一个极简版的 Step Functions，但步骤不是 Lambda 函数，而是 LLM prompt + Action Connector。

```
Step Functions:   State → Lambda → Lambda → DynamoDB → SNS
Quick Flows:      User Input → AI Response → Quick Data → Action (Jira) → Output
```

区别在于：
- Step Functions 是给开发者的，用 JSON/ASL 定义，每个步骤是代码
- Quick Flows 是给 Business 用户的，用自然语言定义，每个步骤是一个 prompt

它**不是**可视化拖拽的 DAG 编辑器（不像 Airflow / n8n / Prefect）。它更像一个**线性的步骤列表**，步骤之间通过 `@引用` 传递数据。有一个 Reasoning Group 概念提供条件/循环/验证，但不是任意图结构。

### 给 Lindsey 的类比

**Flows ≈ 一个可以自动跑的 Prompt Chain。**

想象你在 ChatGPT 里做一件事，需要分好几步：
1. 先问用户"你要分析什么公司？"
2. 然后搜索这个公司的最新新闻
3. 再从公司内部数据库查这个公司的销售记录
4. 最后综合所有信息写一份 briefing

你每次都要手动一步一步聊。Quick Flows 让你把这个过程**定义成一个可复用的模板**——以后点一下就自动跑完，还能定时每周一自动跑。

### 最朴素的理解

**Flow = 一串步骤，每步是一个 prompt 或一个 action，步骤之间用 @引用 传数据。**

---

## Flow 的核心架构

### 五种步骤类型（Flow 的积木块）

```
┌─────────────────────────────────────────────────────────┐
│                    Quick Flow                           │
│                                                         │
│  ┌──────────────┐   步骤类型                             │
│  │ User Input   │   ← 收集用户输入（文本 / 文件）           │
│  └──────┬───────┘                                       │
│         ↓ @引用                                         │
│  ┌──────────────┐   AI Responses（6 种）                 │
│  │ AI Response  │   ← LLM 生成内容                       │
│  └──────┬───────┘                                       │
│         ↓ @引用                                         │
│  ┌──────────────┐   Data Insights（2 种）                │
│  │ Data Insight │   ← 从企业数据查信息                    │
│  └──────┬───────┘                                       │
│         ↓ @引用                                         │
│  ┌──────────────┐   Flow Logic（1 种）                   │
│  │ Reasoning    │   ← 条件 / 循环 / 验证                  │
│  │ Group        │                                       │
│  └──────┬───────┘                                       │
│         ↓ @引用                                         │
│  ┌──────────────┐   Actions（1 种）                      │
│  │ Action       │   ← 操作外部系统（Jira/Slack 等）        │
│  └──────────────┘                                       │
└─────────────────────────────────────────────────────────┘
```

### 详细拆解每种步骤

#### 1. User Input（用户输入）

| 步骤 | 作用 |
|---|---|
| **Text** | 收集用户的文本输入（公司名、问题描述等） |
| **Files** | 收集用户上传的文件（PDF、Excel 等） |

#### 2. AI Responses（AI 生成，6 种）

| 步骤 | 作用 | 背后是什么 |
|---|---|---|
| **Chat Agent** | 调用一个已配置的 Custom Agent 生成回答 | Agent 的 Persona + 知识源 + Action |
| **Research** | 调用 Quick Research 生成研究报告 | 完整的 Research 流程（20-40 分钟） |
| **Web Search** | 联网搜索后生成回答 | 搜索引擎 + LLM 综合 |
| **General Knowledge** | 直接调 Bedrock 模型生成回答 | **文档确认：底层是 Amazon Bedrock 模型** |
| **UI Agent**（Preview） | 在公开网页上自动操作（点击、填表、读数据） | 类似 Playwright/Selenium 的 AI 版 |
| **Create Image** | 根据文本生成图片 | Bedrock 图像模型 |

**关键发现：General Knowledge 步骤明确说了是调用 Amazon Bedrock 模型**，还能选"Fast responses"或"Versatility and performance"两种偏好，Quick 自动选模型。这证实了 Quick 的 AI 底层就是 Bedrock。

**UI Agent 是个亮点**——它可以在公开网页上自动导航、点击、填表、提取数据。但目前是 Preview，不支持需要登录的网站，可能被 CAPTCHA 阻挡。

#### 3. Data Insights（数据查询，2 种）

| 步骤 | 作用 |
|---|---|
| **Quick Data** | 从 Spaces 和 Knowledge Bases 查信息 |
| **Dashboards and Topics** | 从 Quick Sight 的 Dashboard 和 Topic 获取数据洞察（可返回图表） |

#### 4. Flow Logic（逻辑控制，1 种）

**Reasoning Group = Flow 里唯一的控制流结构。**

它不是传统的 if/else 分支或 for 循环，而是**用自然语言描述逻辑**：

| 能力 | 怎么用 | 例子 |
|---|---|---|
| **循环** | "对 @上一步的列表中的每个元素执行以下步骤" | 上一步返回 10 封邮件 → 逐个分析 |
| **条件** | "如果 @客户优先级 是 HIGH PRIORITY 才执行" | 只处理高优先级的 ticket |
| **验证** | "检查 @输入 是否包含必填字段" | 验证用户输入完整性 |

**限制：** 最多 50 次迭代，不能嵌套 Reasoning Group，不能在里面放 Research 步骤。

（Mac 老师层面：这就是用 LLM 做 runtime 的条件判断和循环控制，不是确定性的 if/else。AI 评估自然语言条件决定是否执行——这意味着它**不是 100% 可靠的**。和 Step Functions 的确定性分支完全不同。对于需要精确控制流的场景，这不够。）

#### 5. Actions（外部操作，1 种）

| 步骤 | 作用 |
|---|---|
| **Application Actions** | 读写外部系统（40+ Connector：Jira、Slack、Confluence、Salesforce 等） |

参数可以直接写在 prompt 里，也可以用 @引用 从上一步获取，也可以让 AI 动态推断。

### 步骤之间的数据传递：@引用

**这是 Flow 最核心的机制。** 步骤之间不是通过 API 返回值传递数据，而是通过 `@引用`：

```
Step 1: [User Input] 用户输入公司名

Step 2: [Web Search] prompt = "搜索 @Step1 的最新新闻和财务数据"
                      ↑ 这里的 @Step1 会被替换成用户输入的公司名

Step 3: [Quick Data] prompt = "从内部 CRM 查询 @Step1 的销售记录"

Step 4: [General Knowledge] prompt = "综合 @Step2 和 @Step3 写一份客户 briefing"
```

类似于 LangChain 里的 Chain，每个步骤的输出可以作为下一个步骤的 prompt 上下文。

---

## Flow 的计算在哪里跑？

**全部在 AWS 云端跑，不在本地。** 具体来说：

| 组件 | 运行环境 |
|---|---|
| **AI 步骤**（Chat Agent / General Knowledge / Web Search） | **Amazon Bedrock**（文档确认） |
| **Research 步骤** | Quick Research 服务（底层也是 Bedrock） |
| **Data Insight 步骤** | Quick Sight 的 SPICE 引擎 / 知识库索引 |
| **Action 步骤** | Quick 的 Action Connector 服务 → 调用外部 API |
| **Reasoning Group** | LLM 评估自然语言条件（Bedrock） |
| **UI Agent** | AWS 托管的浏览器自动化环境（类似 headless Chrome） |
| **Flow 编排引擎本身** | AWS 托管服务（类似轻量版 Step Functions） |

**用户不需要管任何基础设施。** 没有容器、没有 Lambda、没有服务器。你只管定义步骤，Quick 负责跑。

（Mac 老师层面：从架构上看，Flow 编排引擎应该是一个 AWS 内部的 serverless orchestrator，类似 Step Functions 但更轻量。每个步骤被翻译成一次 Bedrock API 调用或 Connector API 调用。Reasoning Group 的"循环"本质上是编排引擎多次调用同一组步骤，每次传入列表的下一个元素。这不是在一个容器里跑一个循环，而是编排层面的展开。）

---

## 创建 Flow 的四种方式

| 方式 | 适合谁 | 怎么操作 |
|---|---|---|
| **自然语言描述** | 所有人 | 写一段话描述你要什么 → Quick 自动生成 Flow |
| **空白 Flow 手动搭建** | 需要精细控制的人 | 在编辑器里一步步添加步骤、写 prompt、配连接 |
| **复制已有 Flow** | 想在别人的基础上改 | Duplicate → 修改 |
| **从对话中生成** | 已经在 Chat 里做过一次的人 | Chat 里完成任务 → 点 "Create Flow from conversation" → 自动转成 Flow |

第四种方式很有意思——你在 Chat 里手动做了一次"读邮件 → 搜索背景 → 写回复"，觉得以后还会重复做，直接把对话转成 Flow。

---

## 预置模板（Pre-built Flows）

| 模板 | 功能 |
|---|---|
| **Blog Post Generator** | 输入主题/受众/要点 → 生成博客文章 |
| **Email Composer** | 输入场景/收件人 → 生成邮件草稿 |
| **Data Summarizer** | 上传 CSV/表格 → 提取趋势和异常 |
| **Chart Creator** | 基于数据生成可视化图表 |
| **Meeting Summarizer** | 上传会议记录 → 提取讨论、决策、Action Items |
| **Project Status Reporter** | 输入指标/里程碑 → 生成项目状态报告 |

---

## 定时调度（Scheduling）

- 支持 daily / weekly / monthly 定时
- 可以设开始/结束日期和时区
- 每个用户最多 20 个 schedule，每个实例最多 10,000 个
- Schedule 是私有的，不能分享
- 跑完后邮件通知（成功/失败/需要输入/需要认证）
- 运行历史保留 30 天
- 目前仅 us-east-1、us-west-2、eu-west-1 支持

---

## 限制和配额

| 维度 | 限制 |
|---|---|
| 每用户最多 Flow 数 | 100 |
| 每实例最多 Flow 数 | 10,000 |
| 每个 Flow 最多步骤数 | **35 步** |
| Reasoning Group 最大迭代次数 | **50 次** |
| General Knowledge 输入 | 40,000 字符 |
| Quick Data 输入 | 15,000 字符 |
| General Knowledge 输出 | 40,000 字符 |
| Quick Data 输出 | 8,000 字符 |
| 文件上传 | General Knowledge: 5 个 / Quick Data: 20 个 |
| 总上下文限制 | 1M 字符（General Knowledge） |

---

## Flows vs Automate：轻 vs 重到底怎么理解？

| 维度 | Quick Flows（轻） | Quick Automate（重，下一章详讲） |
|---|---|---|
| **一句话定位** | "用自然语言串 AI 步骤的工作流" | "用可视化编辑器搭 RPA 自动化的平台" |
| **给谁用** | 所有用户（Free/Plus 都有） | 技术团队和 Power User（仅 Pro/Enterprise） |
| **创建方式** | 自然语言描述 / 从对话生成 | 可视化编辑器搭建 |
| **步骤类型** | AI prompt + Data + Action（以 LLM 为核心） | Agent + Process Flow + **Web Browser + Excel + Code + 异常处理** |
| **控制流** | Reasoning Group（自然语言条件，LLM 评估） | **确定性的 if/else、循环、异常处理、自定义代码** |
| **可靠性** | LLM 判断条件 → 不 100% 确定性 | 编程逻辑 → 确定性 |
| **能写代码吗** | 不能 | **能（Code action）** |
| **能操作浏览器吗** | UI Agent（Preview，只支持公开页面） | **Web Browser action（更完整的 RPA 能力）** |
| **能操作 Excel 吗** | 只能通过 AI 分析文件内容 | **有专门的 Excel action（读写单元格、公式）** |
| **部署和测试** | 没有正式的测试/部署流程 | **有测试环境 + 正式部署流程 + 导入导出** |
| **Human-in-the-loop** | 用户在 Run mode 里交互 | **正式的任务中心（Task Center）** |
| **类比** | Zapier / Make | Power Automate / UiPath |

**简单总结：**

```
Flows  = LLM 驱动的 Prompt Chain + 外部 Action（轻、快、不确定性）
Automate = 传统 RPA + AI Agent 增强（重、稳、确定性 + 代码能力）
```

**Flows 轻在哪：** 不能写代码，控制流靠 LLM 自然语言判断（有不确定性），步骤上限 35，适合"串几个 AI 步骤 + 调几个 API"的场景。

**Automate 重在哪：** 能写代码、能精细操作 Excel、能做浏览器 RPA、有异常处理、有测试/部署流水线。适合"需要稳定跑的、精确控制的、涉及遗留系统操作的"企业自动化场景。

---

## 和 Claude Code 的对比

| 维度 | Quick Flows | Claude Code |
|---|---|---|
| **本质** | 云端 LLM Orchestration 服务 | 本地 AI Agent |
| **定义方式** | 自然语言 / 可视化编辑器 | 写 prompt / 写代码 |
| **运行环境** | AWS 云端（Bedrock + 托管服务） | 你的本地机器 |
| **控制流** | Reasoning Group（LLM 评估） | Agent 自主决策 + 你写的代码逻辑 |
| **稳定性** | 每次运行结果一致（同一 Flow 同一输入） | Agent 行为有不确定性 |
| **可编程性** | 不能写代码 | **核心能力** |
| **外部集成** | 40+ 预置 Connector，点击配置 | MCP Tool / 自己写 API 调用 |
| **分享** | 内置 Share / Publish / Schedule | 需要自己部署 |
| **单次运行成本** | 包含在订阅里 + Agent Hours（$3/h） | 按 token 计费 |

**核心区别：Flow 是"固化了的 Agent 行为"。**

用 Claude Code 做事时，Agent 每次都要"想一想"怎么做。Flow 是你把"怎么做"定义好了，以后每次都按同样的步骤跑——更稳定、可预测，但灵活性更低。

类似于：
- Claude Code = 你有一个聪明的助手，每次告诉它要做什么
- Quick Flow = 你写了一个 SOP（标准操作程序），助手每次按 SOP 执行

---

## Mac 老师的补充解读

（待 Mac 老师在 Q&A 中补充）

## 待深入的问题

- Reasoning Group 的自然语言条件评估准确率如何？有没有 false positive/negative 的风险？
- UI Agent 目前是 Preview，正式版会支持登录页面吗？底层是什么技术（headless Chrome？）？
- Flow 的 Agent Hours 计费机制——每个步骤算多少时间？Research 步骤（20-40 分钟）的计费？
- 35 步上限在实际场景中够不够？复杂的业务流程需要多少步？
- General Knowledge 的"Fast responses"和"Versatility and performance"分别对应 Bedrock 的哪些模型？
