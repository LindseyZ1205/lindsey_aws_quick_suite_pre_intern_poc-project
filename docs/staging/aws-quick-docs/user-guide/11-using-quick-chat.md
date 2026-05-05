# Amazon Quick Chat 使用指南 - Using Amazon Quick chat

> **原文链接：** https://docs.aws.amazon.com/quick/latest/userguide/using-quick-chat.html
> **文档类型：** User Guide
> **最后更新：** 2026-05-05

## 这一章讲什么

这是 Quick Chat 的**完整使用手册**，详细介绍了 Chat 界面里所有能做的事情。Quick Chat 不只是一个聊天框——它是整个 Quick 平台的统一交互入口，可以问问题、调数据、执行 Action、跑 Flow、上传文件、生成文档和可视化。

## 核心概念

### Chat 是 Quick 的"主界面"

Quick Chat 不是一个附属功能，**它就是用户使用 Quick 的主要方式**。几乎所有操作都可以通过 Chat 完成：
- 提问 → 从知识库和数据集获取答案
- 执行 Action → 在第三方系统（Slack、Jira、Confluence 等）里做操作
- 跑 Flow → 启动自动化工作流
- 上传文件 → 分析文档内容
- 生成内容 → 创建报告、邮件草稿、代码、图表等

### Agent Picker（选择 Agent）

Chat 顶部可以切换不同的 Agent：
- **My Assistant**（系统 Agent）— 默认给所有用户，动态访问用户有权限的所有资源
- **Custom Agents** — 由 Author/Admin 创建的专用 Agent，绑定了特定知识源和 Action

用户也可以设置一个 **默认 Agent**，每次打开 Quick 自动使用。

## 关键机制 / 工作原理

### 数据范围控制（Data Scoping）

这是 Chat 最重要的机制之一——**你可以精确控制 Agent 回答问题时用什么数据**。

**无预设知识的 Agent（系统 Agent 或 Unbounded Agent）有三种模式：**

| 模式 | 含义 |
|---|---|
| **All data and apps** | 用所有可用的 Spaces、Dashboards、Datasets、Topics、Knowledge Bases、Action + LLM 知识 |
| **General knowledge** | 只用 LLM 知识，不查任何 Quick 资源 |
| **Specific data and apps** | 手动选择特定的 Space、Dashboard、Dataset 或 Action |

**有预设知识的 Agent（Bounded Agent）有两种模式：**

| 模式 | 含义 |
|---|---|
| **Pre-defined knowledge** | 只用 Agent 绑定的资源 + LLM 知识（不可更改） |
| **Additional data and apps** | 在预设基础上，临时附加额外资源 |

Lindsey 可以这样理解：就像 ChatGPT 里你可以选"搜索网络"或"不搜索"，Quick 里你可以选"用哪些数据源回答我的问题"。

### 和 Dataset 聊天

可以直接用自然语言查询你的数据集（不需要写 SQL）。

**支持的数据集类型：**
- SPICE 数据集（上限 2TB / 20 亿行）
- Direct Query 数据集（目前只支持 Amazon Redshift、Athena、Aurora PostgreSQL、Amazon S3 Tables）

**重要限制：** 其他数据源的 Direct Query 暂不支持在 Chat 里用。

### Web Search（联网搜索）

Quick Chat 内置联网搜索能力：
- **自动联网** — Chat 会同时搜索你的数据源和互联网，综合回答
- Web 内容会标注引用来源
- Admin 可以关闭此功能
- 用户可以通过点击地球图标临时关闭联网搜索

### 文件上传

可以直接拖拽文件到 Chat 里进行分析。

| 限制项 | 数值 |
|---|---|
| 单次上传数量 | 最多 20 个文件 |
| 图片大小 | 10 MB（.jpeg, .png） |
| 表格大小 | 10 MB（.csv, .xls, .xlsx） |
| 其他格式 | 50 MB |
| 总解析字符数 | 665,000 字符 |
| 文件保留时间 | 90 天（随对话一起删除） |

**支持的格式：** Word、Excel、PowerPoint、PDF、图片、CSV、TXT、RTF、Markdown、Outlook(.msg)、JSON、YAML、XML、VTT、代码文件

超出限制怎么办？上传到 Space 里作为持久化知识源。

### Actions（在 Chat 里操作第三方系统）

直接在 Chat 里执行外部操作，比如：
- 用 Outlook 发邮件
- 创建 PagerDuty 事件
- 在 Confluence 里创建页面
- 在 Jira 里创建 Issue

操作前系统会检查你是否有权限。

### Flows（在 Chat 里跑工作流）

可以直接在对话中运行 Flow。比如你经常要写产品发布说明，可以创建一个 Flow：输入草稿 → AI 审查内容/风格/语法 → 输出精修版。

在同一个对话里可以同时和 Agent 聊天 + 运行 Flow。

### Memory（记忆 / 个性化）

**Quick Chat 有记忆能力**，会记住你的偏好和上下文：
- 回答风格和格式偏好（"我喜欢表格格式的报告"）
- 常用的 Dashboard、Space、集成
- 你的角色和职责
- 常见任务和工作流

关键特性：
- **记忆是个人的**，不会跟其他用户共享
- 用户可以在 **Preferences → Memories** 里查看、搜索、删除记忆
- 不支持使用 KMS Customer Managed Key 的账户

（Mac 老师层面：这个 Memory 机制和 Claude 的 Memory、ChatGPT 的 Memory 类似——对话级别的上下文之外，维护一个持久化的用户偏好层。从隐私合规角度，它给了用户完全的查看和删除控制权。）

### Source Citations（来源引用）

每个回答都带**编号引用**，可以点击查看：
- 来源标题
- URL
- 原文片段

底部有 **Sources** 汇总，可以用来 fact-check。

### Explanations（解释回答逻辑）

和 Dashboard/Dataset 聊天时，每个回答带 **Explanation**，展示 AI 是怎么得出答案的：

| 组件 | 内容 |
|---|---|
| **Found data in** | 数据来自哪个 Dashboard / Sheet / Dataset |
| **Filters** | 用了哪些 Dashboard 过滤条件 |
| **Assumptions** | AI 做了哪些假设（LLM 推理或数据推断） |
| **Calculation explained** | 自然语言 + 数学公式展示计算过程 |
| **Generated SQL** | 实际执行的 SQL 查询（仅 Dataset） |

这个特性非常重要——**它解决了"AI 给了一个数字但我不知道怎么来的"的信任问题**。

### Artifact Panel（生成内容面板）

AI 生成的内容（合同、邮件草稿、表格、图表、代码等）会存在 Artifact Panel 里。

**支持下载为：** TXT、CSV、代码文件、Word、Excel、PowerPoint、PDF、信息图

目前**不支持**保存 Artifact 到 Space。

### Contextual Awareness（上下文感知）

Chat 是**上下文感知的**——如果你正在看一个 Dashboard，Chat 自动把这个 Dashboard 作为知识源。如果你在对话中导航到另一个资源，Chat 会问你"要不要切换到这个资源的上下文？"

### 对话管理

- 对话保存 **90 天**
- 可以在左侧导航栏查看历史对话
- 可以按 Agent 过滤对话历史
- **不支持**搜索、重命名、分享对话

## 实际用途 / 应用场景

对 Lindsey 的 POC 来说，Chat 是用户体验的核心。重点验证的场景：

1. **Data Scoping** — 选择不同的 Space / Dashboard 后，回答质量是否有差异
2. **Action 调用** — 在 Chat 里执行 Confluence / Slack 操作是否顺畅
3. **文件上传分析** — 上传 CSV / Excel 后的分析能力如何
4. **Explanation** — SQL 生成和计算解释是否准确可信
5. **Memory** — 偏好记忆是否真的有用

## 与其他 Quick Suite 子产品的关系

Chat 是所有子产品的**统一交互层**：
- **Quick Sight** — 在 Chat 里查 Dashboard 和 Dataset，带 Explanation
- **Quick Flows** — 在 Chat 里直接运行 Flow
- **Actions（Connector）** — 在 Chat 里操作第三方系统
- **Knowledge Base / Index** — Chat 的数据源
- **Spaces** — Chat 的知识范围
- **Custom Agents** — Chat 的"人设"和能力边界

## Explanation 深入：AI 是怎么得出答案的

> 原文链接：https://docs.aws.amazon.com/quick/latest/userguide/chat-explanations.html

Explanation 是 Quick Chat 的核心信任机制。当你和 Dashboard 或 Dataset 聊天时，每个包含数字结论的回答都带一个 "Explanation" 按钮。

### 和 Dashboard 聊天时的 Explanation

**组件：**
- **Found data in** — 答案来自哪个 Dashboard 的哪个 Sheet
- **Filters** — 用了哪些 Dashboard 过滤条件
- **Assumptions** — AI 做了哪些假设（关键！）
- **Calculation explained** — 自然语言 + 数学公式展示计算

**真实场景示例（文档原文）：**

你打开一个 "Test Drive Conversion" Dashboard，问"哪些电动车型满意度很高但转化率低？"

AI 的 Assumption 显示：它把"电动车型"定义为名字以 "E"（electric）或 "SE"（sport electric）结尾的车型。

问题：这种定义不够准确。你纠正它："use the vehicle fuel type for identifying electric cars"。AI 更新了 Assumption，用 fuel type = electric 来筛选。

**关键洞察：** Explanation 让你能看到 AI 的"思考过程"，发现它的假设是否合理，然后纠正它。这比"给你一个答案但不告诉你怎么算的"要可靠得多。

### 和 Dataset 聊天时的 Explanation

比 Dashboard 多了一项：**Generated SQL** — 直接展示 AI 生成的 SQL 查询。

比如你问"no-show rate 是多少，哪个车型最严重？"，Explanation 会展示：
- AI 怎么定义"no-show rate"（Assumptions）
- 计算公式（Calculation explained）
- 实际执行的 SQL（Generated SQL）

你可以直接验证 SQL 是否正确，不需要自己重新写一遍去核对。

---

## Quick Chat vs Claude / Claude Code：到底有啥区别？

> 这是 Mac 提出的核心对比问题。

### 能力对比表

| 维度 | Quick Chat | Claude（Web/API） | Claude Code |
|---|---|---|---|
| **核心定位** | 企业数据分析 + 跨系统操作的 AI 助手 | 通用 AI 对话助手 | 开发者的 AI 编程助手 |
| **文件上传** | 20 个文件，665K 字符上限 | 单个文件，~200K token 上下文 | 读本地文件系统，无数量限制 |
| **数据分析** | 直连 SPICE/Redshift/Athena，生成 SQL 并执行 | 只能分析上传的文件内容 | 写 Python 脚本，用 pandas 等库分析 |
| **可视化** | 直接生成交互式 Dashboard | 生成 Artifact（静态代码/图表） | 生成代码文件，需要自己运行 |
| **Action/Tool** | 40+ 预置企业 Connector（Slack、Jira、Confluence…） | 无（除非通过 MCP） | MCP Tool（开发者自己配置） |
| **权限管理** | RLS/CLS，企业级，尊重源系统权限 | 无 | 无 |
| **Explanation** | 展示 SQL、假设、计算过程、数据来源 | 无（Chain-of-thought 需要 extended thinking） | 无 |
| **Memory** | 持久化用户偏好，可查看和删除 | Memory 功能（类似） | Project memory（CLAUDE.md） |
| **协作** | 多用户共享 Agent、Space、Dashboard | 无 | 无（单用户 CLI） |
| **编程能力** | 不能写代码执行（生成 Artifact 但不运行） | Artifact 可以运行前端代码 | **核心能力**，可以写+执行任意代码 |
| **自动化** | Flows（自然语言串工作流） | 无 | 写脚本实现 |
| **成本模式** | $20-40/user/月 + $250 基础费 | 按 token / 按订阅 | 按 token |

### 核心区别：不是技术能力差异，是受众差异

> Mac 的挑战（2026-05-05）：连数据库不就是一个 SQLAlchemy Tool 吗？Explanation 不就是 post-processing 让多个小 Agent 溯源验证吗？Claude Code 都能做。

**Mac 说得对。** 从技术能力上看，Claude Code + MCP Tool 可以完全复刻 Quick Chat 的所有核心能力：

| Quick 做的事 | Claude Code 怎么做 | 难度 |
|---|---|---|
| 连数据库跑 SQL | SQLAlchemy engine + execute SQL | 很简单 |
| 自动获取 schema | `inspector.get_columns()` | 很简单 |
| Explanation（展示 SQL、假设、计算） | Post-processing：把 SQL 和结果交给另一个 Agent 做溯源解读 | 中等，但完全可行 |
| 生成可视化 | matplotlib / plotly / streamlit | 更灵活 |
| 跨系统操作 | MCP Tool / 写 API 调用脚本 | 中等 |
| Knowledge Base / RAG | 自建 Bedrock KB + OpenSearch，或用 LlamaIndex | 稍复杂 |

**那 Quick 的真正价值在哪？不在技术能力，在以下三点：**

**1. 受众不同：Quick 是给不会写代码的人用的**

Mac 能用 Claude Code 连数据库、写 post-processing pipeline、搞 MCP Tool。但一个市场部的 VP 不会。Quick 把这些能力**打包成点击界面**，让非 Tech 人员也能"连数据库问问题"。

这不是技术创新，是**用户体验的降维**。类似 Tableau 和 pandas 的关系——pandas 什么都能做，但 Tableau 让不会 Python 的人也能做数据分析。

**2. 规模化治理：1 个人用 Claude Code 没问题，500 人用就需要 Quick**

- Mac 用 Claude Code 连数据库，他知道哪些数据能看、哪些不能看
- 但一个 500 人的组织，你不可能给每个人配一个 Claude Code + SQLAlchemy
- 你需要 RLS/CLS 确保"销售只看自己区域的数据""实习生看不到薪资表"
- 这是 Quick 的 governance 层的价值——**不是让一个人更强，是让一群人安全地用**

**3. 运维成本：Quick 是托管的，Claude Code 方案要自己维护**

用 Claude Code 搭同等能力的方案，你需要：
- 维护数据库连接和凭证管理
- 自建 RAG pipeline 的向量数据库和同步任务
- 写和维护各个系统的 MCP Tool
- 部署 Web UI 给非 Tech 用户

Quick 把这些都托管了。对于愿意付 $250/月的企业，这省的是运维人力成本。

### 修正后的定位

```
对 Tech 个人/小团队：
  Claude Code + MCP Tool > Quick
  （更灵活、更强大、更便宜、完全可编程）

对 500 人企业里的非 Tech 用户：
  Quick > Claude Code
  （零代码、自带治理、托管运维、开箱即用）
```

**Quick 不是技术上做了什么 Claude Code 做不到的事。Quick 是把 Claude Code 级别的能力，包装成了 Business 用户能直接用的产品。** 这和 Tableau vs pandas、Zapier vs 写脚本、Confluence vs 本地 Markdown 是同一个逻辑。

### 所以 POC 要验证的核心问题变了

不是"Quick 能不能做到"（技术上都能做到），而是：
1. **Quick 的打包体验够不够好？** — Business 用户真的能上手吗？还是配置太复杂反而还需要 Tech 帮忙？
2. **$250/月 + 运维省力 vs 自建的灵活性 + 免费** — 哪个 ROI 更高？
3. **治理层是不是刚需？** — 如果只是 2-3 人的 POC 团队，治理层没有意义。如果是 50+ 人的部门，Quick 的权限管理才开始有价值。

## Mac 老师的补充解读

（待 Mac 老师在 Q&A 中补充）

## 待深入的问题

- Memory 的存储机制是什么？是向量化的还是结构化的？容量上限？
- Explanation 里的 Generated SQL 准确率如何？复杂查询场景下是否可靠？
- Direct Query 只支持 Redshift/Athena/Aurora PG/S3 Tables，其他数据源什么时候支持？
- Web Search 的搜索引擎是什么？Bing？Google？AWS 自建？
- Artifact 不能存到 Space 是临时限制还是设计决定？
- 665,000 字符的文件解析上限在实际场景中够不够用？
- Quick 的 AI 底层是什么模型？是否就是 Bedrock 上的 Claude/Titan？
