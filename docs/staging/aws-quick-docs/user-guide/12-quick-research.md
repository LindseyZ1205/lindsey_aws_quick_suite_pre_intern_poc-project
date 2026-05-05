# Amazon Quick Research 全面梳理 - Using Amazon Quick Research

> **原文链接：** https://docs.aws.amazon.com/quick/latest/userguide/using-amazon-quick-research.html（及其全部子页面）
> **文档类型：** User Guide
> **最后更新：** 2026-05-05

---

## 这一章讲什么

Quick Research 是 Quick 里的"深度研究"功能。你给它一个研究目标，选一堆数据源（网页、文件、企业知识库、第三方数据），它花 20-40 分钟跑一轮 AI 分析，输出一篇带引用的结构化研究报告。可以迭代修改、生成摘要、下载分享。

## 完整工作流程

```
1. Enter Research Objective（输入研究目标）
        ↓
2. Select Research Materials（选数据源）
   ├── Web Search（联网搜索）
   ├── File Upload（上传文件，最多 20 个，25MB/个）
   ├── Quick Assets（Spaces、Dashboards、Topics、Knowledge Bases、Action Connectors）
   └── Third-Party Data（FactSet、S&P Global、PubMed 等）
        ↓
3. Review & Finalize Research Plan（AI 生成研究计划，你审核/修改）
   ├── AI 提供改进建议（比如"你应该指定地理区域"、"加预算限制"）
   ├── 你可以输入修改意见："How should I change the plan?"
   └── 修改历史被追踪
        ↓
4. Start Researching（AI 执行研究，20-40 分钟）
   ├── 实时显示进度百分比
   ├── 显示当前正在执行的具体任务
   └── 显示每个任务使用的数据源
        ↓
5. View Research Report（查看报告）
   ├── 结构化报告，左侧 Topics 导航
   ├── 编号引用（点击看来源 + 原文片段）
   ├── "Understand the statement"（解释每个结论是怎么得出的）
   └── 右侧评论栏（400 字符，排队等 AI 深入调查）
        ↓
6. Iterate（迭代）
   ├── 添加评论 → AI 重新调查
   ├── 修改目标/数据源 → 重新跑
   └── 版本管理（Research Versions）
        ↓
7. Summarize & Share（摘要 + 分享）
   ├── Executive Summary（VP 调性，2 页，无引用）
   ├── General Share Out（商务调性，6 页，有引用）
   ├── Custom Summary（自定义，5000 字符描述你要什么样的摘要）
   ├── 下载 PDF / Word
   └── Share（带权限控制）
```

## 数据源详解

### Web Search（联网搜索）
- 搜索公开网页：学术论文、行业报告、新闻、网页内容
- **可以指定偏好网站和排除网站**（最多 3500 字符）
- 可以输入域名（`example.com`）或网站类型（`government websites`、`blogs`）
- 不保证一定用你指定的网站（付费墙、robots.txt 限制、相关性低都可能跳过）
- 搜索可能跨 Region 执行

### File Upload（上传文件）
- 最多 20 个文件，25MB/个
- 支持 .pdf, .txt, .doc, .xls, .csv
- 超过 20 个文件建议用 Space 组织

### Quick Assets（企业内部数据）
- **Space**（最多选 2 个）— 内部文档、报告、知识库
- **Dashboard**（最多选 2 个）— Quick Sight 的可视化数据
- **Topic**（最多选 2 个）— Quick Sight 的 Q&A Topic
- **Knowledge Base** — 通过 Data Access Integration 导入的外部数据（Confluence、Google Drive、SharePoint 等）
- **Integration（Action Connectors）** — **可以在研究过程中从外部系统拉取实时数据**

### Third-Party Data（第三方数据）

| 数据提供商 | 类型 | 内容 |
|---|---|---|
| **FactSet** | Premium（付费） | 股票价格、新闻、财报、基本面、分析师预期 |
| **IDC** | Premium | 科技市场情报 |
| **S&P Global Energy** | Premium | 大宗商品和能源市场数据，每 30 分钟刷新 |
| **S&P Global Market Intelligence** | Premium | Capital IQ 财务数据、市场数据、会议纪要 |
| **US Patents** | Public（免费） | 20 年美国专利数据 |
| **PubMed** | Public | 数百万篇生物医学和生命科学论文 |

AI 会根据相关性自动决定用哪些第三方数据源。

## 报告的关键能力

### Citations（引用溯源）
每个结论都有编号引用，点击显示：来源标题、URL、原文片段。

### Understand the Statement（结论解释）
点击图标，弹出解释窗口：
- 证据摘要（Evidence Summary）
- 结论推导过程（Breakdown of Conclusion）

### 摘要生成（Summarize）
三种摘要格式：
- **Executive Summary** — 给 VP 看的，2 页，无引用，高层决策导向
- **General Share Out** — 给团队看的，6 页，有引用，平衡深度和可读性
- **Custom** — 你自己描述要什么样的摘要（5000 字符）

### 与 Flows 结合自动化
Research 可以作为 Flow 的一个步骤：
- **标准化研究流程** — 创建可复用的研究工作流
- **定时自动研究** — 比如每周一早 8 点自动跑一次竞品分析
- **触发下游操作** — 研究完成后自动更新 Salesforce 记录、创建 Jira Task

---

## Mac 的核心问题：Quick Research 和本地用 Claude Code 做 Research 有什么区别？

### 先回答：能不能做数据分析？

**能，但有限。**

文档确认 Research 的数据源包括 **Action Connectors（Integration）**，原文：*"Quick Research can also fetch data through Quick action connectors, enabling it to pull live data from connected systems during the research process."*

这意味着 Research 过程中 AI 可以通过 Connector 去外部系统**拉实时数据**（比如从 Salesforce 拉销售数据、从 Jira 拉 ticket 状态）。但文档没有提到它能**自己写脚本跑计算**或**自己拉起数据库做 SQL 分析**。它能调 Dashboard 和 Topic 的数据，但那是 Quick Sight 已经算好的结果。

**所以 Research 的数据分析能力 = 聚合已有数据源的结果，不是自己动态写代码分析。**

### 诚实对比：Quick Research vs Claude Code + Tools

| 维度 | Quick Research | Claude Code + WebSearch + 文件 |
|---|---|---|
| **联网搜索** | 有，可指定/排除网站 | 有，WebSearch/WebFetch |
| **文件分析** | 上传 20 个文件，25MB/个 | 读本地文件系统，无限制 |
| **企业数据** | Spaces、Dashboard、Knowledge Base、Action Connector 实时拉取 | 需要自己配 MCP Tool 连数据库/API |
| **第三方金融数据** | FactSet、S&P Global、IDC 等（付费接入） | 没有（需要自己购买 API） |
| **计划审核** | AI 生成研究计划，你审核修改后再执行 | 你自己写 prompt 控制，或用 Plan Mode |
| **写脚本/跑代码** | **不能** | **核心能力** |
| **动态数据分析** | 只能聚合已有数据源的结果 | 可以写 Python 做任意分析 |
| **耗时** | 20-40 分钟（后台跑） | 取决于复杂度，通常几分钟 |
| **输出格式** | 结构化报告 + PDF/Word | Markdown / 任意格式 |
| **引用溯源** | 内置编号引用 + "Understand the statement" | 需要你在 prompt 里要求，或 post-process |
| **迭代** | 评论 → AI 重新调查 → 版本管理 | 直接对话迭代 |
| **摘要** | 一键生成 Executive / General / Custom 摘要 | 自己写 prompt |
| **分享** | 内置 Share（权限控制） | 导出文件手动分享 |
| **自动化** | Flow 集成，可定时跑 | 写脚本 + cron |

### Mac 说得对的部分

**Quick Research 的核心逻辑确实就是：联网搜索 + 找资料 + AI 综合成报告。** 这跟你用 Claude Code 做 research 没有本质技术区别：

1. 联网搜索 → Claude Code 有 WebSearch
2. 分析文件 → Claude Code 可以读任何文件
3. 综合成报告 → Claude Code 本来就擅长
4. 引用溯源 → 你让 Claude 做 post-process 也能实现

**而且 Claude Code 能做的事 Quick Research 做不到：**
- 写 Python 脚本动态分析数据
- 连数据库跑 SQL
- 处理任意格式的数据
- 灵活的多 Agent 编排

### 但 Quick Research 在企业协作场景下确实有 Claude Code 做不到的价值

**这些价值不在"技术能力"，在"协作和治理"：**

| 协作价值 | Quick Research | Claude Code |
|---|---|---|
| **研究报告作为 Artifact 共享** | 内置 Share，带权限控制。VP 点链接就能看报告，不需要装任何工具 | 导出 Markdown/PDF 手动传。对方需要知道在哪找文件 |
| **摘要按受众裁剪** | 一键生成 Executive Summary（2 页给 VP）和 General Share Out（6 页给团队） | 你需要自己写 prompt 或 post-process 生成不同版本 |
| **定时自动研究** | Flow 集成：每周一 8 点自动跑竞品分析 → 结果自动 Share 给团队 | 需要自己写脚本 + cron + 部署 + 维护 |
| **Research → 下游 Action** | 研究完成后自动更新 Salesforce、创建 Jira Task | 需要自己写集成代码 |
| **第三方金融数据** | FactSet、S&P Global 预置集成，点击接入 | 需要自己购买 API、写 adapter、处理认证 |
| **版本管理 + 修改历史** | 内置 Research Versions，追踪研究计划的演变 | 靠 git 或手动管理 |
| **Understand the Statement** | 内置 UI，点击任何结论看"这个结论是怎么得出的" | 需要 post-process Agent 做，没有 UI |
| **非 Tech 用户可用** | Business 人员自己操作，不需要 Tech 帮忙 | 需要会用 CLI |

### 总结：Quick Research 的定位

```
Quick Research ≠ 更强的 AI 研究能力
Quick Research = Claude Code 级别的研究能力 + 企业协作包装

具体来说：
├── 技术能力：弱于 Claude Code（不能写代码、不能动态分析）
├── 数据接入：强于 Claude Code（预置 40+ Connector + 第三方金融数据）
├── 分享协作：远强于 Claude Code（内置 Share、摘要、权限控制）
├── 自动化：强于 Claude Code（Flow 集成一键定时，不需要写脚本）
└── 受众：Business 用户（不需要 Tech 技能）
```

**Mac 的理解完全正确：** Quick Research 的输出就是一个 Artifact，跟 Claude 生成的 Artifact 没有本质区别。Quick 的价值在于：
1. 这个 Artifact 可以带权限 Share 给整个组织
2. 可以自动定时生成
3. 可以触发下游操作
4. 非 Tech 人员可以自己操作
5. 预置了金融/专利/医学等第三方数据源

如果你是一个人用、有技术能力、不需要分享给 50 个人看——Claude Code 完全够用，而且更灵活。Quick Research 的价值场景是：**一个团队里需要定期生成研究报告、分享给不同层级的人、并且触发后续流程的时候。**

## 待深入的问题

- Action Connector 在 Research 过程中拉实时数据的具体能力边界？能做多复杂的数据提取？
- 20-40 分钟的执行时间在实际中是否可接受？紧急研究场景怎么办？
- 第三方数据（FactSet、S&P Global）的定价？是包含在 Quick 订阅里还是额外付费？
- Research 的 AI 模型是什么？Bedrock 上的 Claude？还是其他模型？
- "Understand the Statement" 功能的准确度如何？是否真的能解释清楚结论推导？
