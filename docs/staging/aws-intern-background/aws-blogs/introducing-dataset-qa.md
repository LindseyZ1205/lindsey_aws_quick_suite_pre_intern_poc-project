---
title: "Blog 解读 - Introducing Dataset Q&A: Expanding natural language querying for structured datasets in Amazon Quick"
tier: "Tier 1"
original_url: "https://aws.amazon.com/blogs/machine-learning/introducing-dataset-qa-expanding-natural-language-querying-for-structured-datasets-in-amazon-quick/"
publish_date: "2026-05-04"
---

# Blog 解读: Dataset Q&A — 在 Amazon Quick 中用自然语言查询结构化数据

> 原文链接: [Introducing Dataset Q&A: Expanding natural language querying for structured datasets in Amazon Quick](https://aws.amazon.com/blogs/machine-learning/introducing-dataset-qa-expanding-natural-language-querying-for-structured-datasets-in-amazon-quick/)
>
> 发布日期: 2026-05-04 | 作者: Surendran Raju, Emily Zhu, Koushik Muthanna Koravanda Ganapathy, Priya Mysore


## 一、这篇 Blog 讲了什么

这是一篇 **产品发布公告 (Launch Blog)**。Amazon Quick (QuickSight 的新品牌名) 推出了第三种自然语言查询模式: **Dataset Q&A**。

### 背景: Quick 的三种自然语言查询模式

在理解 Dataset Q&A 之前, 需要先搞清楚 Quick 已有的两种模式:

| 模式 | 查询范围 | 需要预配置? | 适用场景 |
|---|---|---|---|
| **Dashboard Q&A** | 只能问已发布 dashboard 中可视化的数据 | 是 (author 需要先建好 dashboard) | 在已有 dashboard 的边界内探索 |
| **Topic Q&A** | 可以问 author 预先 curate 的一组字段 | 是 (author 需要配置 topic, 定义字段别名/同义词) | 对特定数据领域的结构化探索 |
| **Dataset Q&A** (新) | 直接查询底层 dataset 的任意字段 | **否** (零配置即可开始) | 探索性分析, 超出现有 dashboard 边界的 ad-hoc 查询 |

**核心价值**: 业务用户有一个问题但现有 dashboard 无法回答 -> 以前要提工单给分析师写 SQL -> 现在可以直接用自然语言问 Dataset Q&A, 系统自动生成 SQL 并执行。

### 技术实现要点

1. **Text-to-SQL Pipeline**: 用户输入自然语言问题 -> 系统生成 SQL -> 在完整数据集上执行 (不采样) -> 返回聚合结果。这里的"不采样"是一个重要卖点, 意味着查询结果基于全量数据 (博客中的例子处理了 185 万行自行车出行数据)。

2. **语义消歧 (Semantic Disambiguation)**: 这是真正的技术难点。LLM 需要解决**词汇歧义**问题 -- 比如用户说 "volume", 可能指行数、收入还是出货量? 系统通过以下方式解决:
   - **语义图 (Semantic Graph)**: 搜索所有结构化资产 (dashboards, datasets, topics) 之间的关系来定位正确的数据源
   - **数据采样探查**: 在生成 SQL 之前, 先 peek 数据样本值和分布
   - **作者提供的字段描述**: 利用 author 写的业务上下文来消歧

3. **Dataset Enrichment**: 一种新的机制, 允许 author 上传 YAML/JSON/纯文本文件来为 dataset 添加业务上下文 (字段描述、字段间关系、自定义指令)。这些上下文一次定义, 所有用户都受益。这本质上是一种 **prompt grounding** 的手段。

4. **Chat Explainability**: 对每个中间步骤提供透明的解释 -- 生成的 SQL、agent 做的假设、应用的 filter、面向非技术人员的自然语言解释。

5. **多数据源路由**: 当用户在 knowledge picker 中选择了多个 dataset 时, 系统能根据问题语义自动将查询路由到最相关的 dataset。还支持通过 **Spaces** 将 datasets + 文档 + dashboards 组合在一起, 实现跨资产分析。

6. **支持的数据源**: Amazon Athena, Amazon Redshift, Amazon Aurora PostgreSQL, Amazon S3 Tables (仅 direct query 模式)。


## 二、关键术语解释

给 Lindsey 的快速参考:

- **SPICE**: Quick 的内存计算引擎 (Super-fast, Parallel, In-memory Calculation Engine)。数据被导入到 SPICE 中进行快速查询, 类似于把数据缓存到内存里。与之对应的是 **Direct Query** 模式, 即实时连接到底层数据库执行查询。
- **RLS (Row-Level Security)**: 行级安全。根据用户身份只显示该用户有权看到的行。比如销售经理只能看自己区域的销售数据。
- **CLS (Column-Level Security)**: 列级安全。根据用户身份隐藏某些敏感列。比如普通用户看不到薪资列。
- **Text-to-SQL**: 将自然语言转换为 SQL 查询的技术。这是当前 LLM 应用的热门方向, 但在企业场景中需要处理复杂的 schema、安全约束和歧义消解。
- **Agentic System**: 博客中提到 Quick 的系统是 "agentic" 的, 意思是它不仅仅是简单的 LLM 调用, 而是一个多步骤的 agent 流程 -- 先理解问题, 再搜索合适的数据源, 再生成 SQL, 再解释结果。
- **Window Function**: SQL 中的窗口函数, 如 `SUM(COUNT(*)) OVER ()`, 可以在不改变分组的情况下计算跨行的聚合值。博客中的百分比计算就用到了这个。
- **Knowledge Picker**: Quick Chat 界面中用户选择数据范围的组件, 决定 AI 可以访问哪些数据资产。
- **Spaces**: Quick 中将不同类型资产 (datasets, dashboards, PDF, Word 等) 组织在一起的容器。


## 三、与 Pain Point 1 的关联: Permission-Aware Inference

**这是本博客最直接相关的 pain point。**

### Blog 中的关键信息

博客明确指出: Dataset Q&A 的每次查询都**自动遵守**已配置的 RLS 和 CLS, 无需额外设置。原文的措辞非常清楚 -- 这不是一个可选功能, 而是默认行为。

### 深层技术问题 (博客没有说但值得思考)

这里的核心挑战是: **当 LLM 生成 SQL 时, 如何确保安全策略不被绕过?**

考虑以下场景:

1. **RLS 的实现时机**: RLS 是在 SQL 执行阶段 enforced 的 (数据库层面), 还是在 SQL 生成阶段就考虑了 (LLM 层面)? 最安全的做法是在数据库层面 enforce, 因为 LLM 生成的 SQL 可能有意无意地绕过安全约束。对于 Quick 来说, 因为它控制了整个执行通道, 所以大概率是在 SQL 执行层面 enforce RLS。

2. **CLS 的更微妙问题**: 如果某些列对用户不可见, 那 LLM 在生成 SQL 时**是否知道这些列的存在**? 如果 LLM 的 schema 输入中包含了这些列, 它可能会生成引用这些列的 SQL, 导致错误或信息泄露 (列名本身就可能是敏感信息)。更好的做法是在将 schema 传给 LLM 之前就过滤掉不可见的列。

3. **语义消歧中的信息泄露风险**: 系统在消歧时会 "peek into the data for context like sample values and distributions"。如果这些 sample values 包含了该用户不应看到的数据 (被 RLS 过滤的行), 就会造成间接信息泄露。

4. **Explainability 中的安全考量**: Chat Explainability 会展示生成的 SQL。如果 SQL 中包含 RLS 过滤条件 (如 `WHERE region = 'US'`), 用户可能会意识到安全策略的存在和逻辑, 这是否构成安全风险?

### 对 Intern 项目的意义

这些问题正是 "Permission-Aware Inference" 这个 pain point 的核心。理解 Quick 现有的 RLS/CLS enforcement 机制是设计改进方案的前提。值得研究的方向包括:

- RLS/CLS 是在 pipeline 的哪个阶段被 enforce 的?
- Schema filtering 是否在 LLM context 构建之前完成?
- 如何在保持 explainability 的同时避免泄露安全策略细节?


## 四、与 Pain Point 4 的关联: Inference Cost Optimization

### Blog 中的相关线索

虽然博客没有直接讨论成本优化, 但透露了若干与推理成本高度相关的架构信息:

1. **多步骤 Agent 流程**: 博客描述的流程是 -- 语义搜索 -> 数据源定位 -> 数据采样 -> 消歧 -> SQL 生成 -> SQL 执行 -> 结果解释。每一步都可能涉及 LLM 调用, 意味着**单个用户问题可能触发多次 LLM 推理**, 成本会很高。

2. **多数据源路由**: 当用户选择了多个 dataset 或使用 "All data and apps" 模式时, 系统需要先**路由**到正确的 dataset, 再生成 SQL。这个路由过程本身就是一个推理步骤。如果能用更轻量的模型 (而非完整的 foundation model) 来做路由, 就能显著降低成本。这就是 **model routing** 的应用场景。

3. **语义图搜索**: 系统使用 semantic graph 来理解资产之间的关系。这可能是一种**不需要 LLM 推理的检索方式** (类似 embedding-based retrieval), 如果设计得好, 可以减少 LLM 调用次数。

4. **Dataset Enrichment**: Author 上传的业务上下文被用于 grounding。这些上下文如果被精心设计, 可以减少 LLM 的消歧工作量 (更少的 back-and-forth), 从而**间接降低推理成本**。

### 成本优化的思考方向

- **Semantic Caching (语义缓存)**: 同一个 dataset 上, 不同用户可能问类似的问题。如果能缓存 "自然语言问题 -> SQL" 的映射, 就不需要每次都调用 LLM。但要注意: 由于 RLS 的存在, 即使 SQL 相同, 不同用户看到的结果也不同。所以缓存应该在 SQL 生成层 (RLS 无关) 而非结果层 (RLS 相关)。

- **Model Routing (模型路由)**: Pipeline 中不同步骤的复杂度不同。数据源路由可能用小模型就够, 而复杂 SQL 生成可能需要大模型。按步骤选择模型可以优化整体成本。

- **Context Window 管理**: Dataset Enrichment 中上传的业务上下文会占用 LLM 的 context window。如果一个 dataset 有很多字段描述, 需要考虑如何精简或按需加载这些信息, 避免浪费 token。

- **批量查询优化**: 博客展示了 "多问题合并" 的能力 (一个 prompt 包含多个问题)。系统为每个子问题生成独立的 SQL。如果能识别出子问题之间的共享计算, 就可以合并 SQL 减少数据库查询次数 (虽然这更多是 SQL 优化而非 LLM 成本优化)。


## 五、总结与行动建议

### 这篇 Blog 的价值

- **Tier 1 级别的重要性**: 这是 Quick 团队最新发布的核心功能, 直接涉及 LLM + 结构化数据查询的 end-to-end pipeline, 与 Lindsey 实习的 "Inference & Orchestration" 子团队高度相关。
- **架构参考**: 博客虽然没有完全公开内部架构, 但透露的 agentic pipeline (语义搜索 -> 路由 -> 消歧 -> SQL 生成 -> 执行 -> 解释) 是理解团队工作的重要线索。

### 建议的跟进方向

1. 动手体验: 按照博客的 walkthrough 在 Quick 中实际操作 Dataset Q&A, 观察不同复杂度问题的响应时间和 SQL 质量
2. 研究 RLS/CLS enforcement 的实现位置 -- 这是 Pain Point 1 的关键技术前提
3. 关注 Explainability 输出中暴露的 pipeline 步骤数量 -- 这能帮助估算推理成本结构
4. 比较 Dashboard Q&A vs Topic Q&A vs Dataset Q&A 的架构差异, 理解为什么需要三种模式并存
