# Reverse Engineering: Quick Suite Inference & Orchestration 痛点分析与 POC 方向

> 本文档的目的：通过逆向分析 Quick Suite 产品、团队背景、公开博客和客户案例，
> 梳理 Inference & Orchestration 层的核心痛点，并为 Lindsey 的暑期实习项目
> 提供可切入的 POC 方向选项。
>
> 注意：本文档是"分析过程"的记录，不是最终结论。最终项目选择由 Mentor 和实习生共同决定。

---

## 1. 团队逆向分析：为什么是 "Inference & Orchestration"？

### 1.1 Manager 的职业轨迹揭示了什么

Pankhuri Gupta 的 LinkedIn 展示了一条清晰的技术演进路径：

```
2019-2022  SDE, Amazon Kendra（企业搜索，NLP + 分布式系统）
2022-2023  Senior SDE, Query Inference, Kendra（升 Senior，专注查询推理）
2023-2024  Senior SDE, LLM Inference and Orchestration, Amazon Q Business（转向 LLM）
2024-now   SDM, Inference and Orchestration, Quick Suite（升 Manager，带团队）
```

**关键观察：**

- **从搜索到 AI 推理的连续演进**：Kendra 的核心是"理解用户的查询意图并返回最相关的结果"，这和 LLM inference 的本质是一样的 —— 都是 query understanding + result generation。Pankhuri 不是"转型"做 AI，而是她一直在做的事情自然演进到了 LLM 时代。
- **Orchestration 是新增的维度**：在 Kendra 时代，一个查询进来 → 走 NLP pipeline → 返回结果，是相对线性的流程。到了 LLM 时代，一个用户请求可能需要：判断意图 → 选择数据源 → 检索数据 → 构建 prompt → 调用 LLM → 解析输出 → 可能再调用工具 → 最终返回结果。这就是"Orchestration"出现在 title 里的原因 —— 流程变复杂了，需要一个编排层来协调。
- **Quick Suite 不是一个全新的组**：这个团队的核心成员大概率是从 Kendra → Q Business 一路跟过来的。产品名字变了，但做的事情是连续的。这就是为什么 Mentor（Mac 老师）说"组是坚如磐石的业务核心组"。

### 1.2 团队规模和组织定位

- Pankhuri 的 title 是 **Software Developer Manager**（SDM），在 Amazon 体系中 SDM 通常管理 6-12 个 IC（Individual Contributor）
- 她管的是 Quick Suite 中的 **"Inference and Orchestration"** 子团队，不是整个 Quick Suite
- Quick Suite 有五个子产品（Sight, Flows, Automate, Index, Research），整个产品线可能有几十甚至上百人，但 Pankhuri 的团队聚焦在最底层的 AI 推理和编排基础设施
- 团队规模推测：~10-15 人（包含 Pankhuri + 可能的 tech lead + IC 工程师）

### 1.3 这个团队在 Quick Suite 中的位置

想象 Quick Suite 是一栋大楼：

```
┌─────────────────────────────────────────────────────┐
│  用户层：Dashboard / Chat / Apps / Extensions        │  ← 用户直接看到的
├─────────────────────────────────────────────────────┤
│  产品层：Sight / Flows / Automate / Index / Research │  ← 五大子产品
├─────────────────────────────────────────────────────┤
│  ★ Inference & Orchestration 层 ★                   │  ← Pankhuri 的团队
│  （LLM 调用、RAG pipeline、Agent 编排、权限过滤）       │
├─────────────────────────────────────────────────────┤
│  基础设施层：SPICE / Bedrock / Lambda / DynamoDB      │  ← AWS 底层服务
└─────────────────────────────────────────────────────┘
```

**Pankhuri 的团队是"中间层"** —— 上面的五个产品都需要 AI 能力，下面是 AWS 的基础设施，她的团队负责把底层能力编排成上层产品需要的 AI 功能。这就是 Mentor 说的"AI 的流量的底层"。

---

## 2. 核心产品矛盾：企业合规 vs AI 灵活性

### 2.1 Quick Suite 的产品定位选择

Quick Suite 选择了"重资产整合"路线：把 BI + AI + Workflow + App Builder 全部做进一个统一平台。

**这个选择的合理性（为什么企业会买单）：**

- 企业需要中心化的权限管理：谁能看什么数据、谁能执行什么操作，必须在一个地方管控
- 合规审计要求：金融、医疗、政府客户需要知道"AI 是基于什么数据给出的回答"，需要完整的 audit trail
- 减少集成成本：企业不想自己拼凑 10 个工具，Quick Suite 把 25+ 数据源集成做好了

**这个选择的代价（产品的内在张力）：**

- 整合越多，编排层越复杂
- 每新增一个数据源/功能，inference 和 orchestration 的排列组合就指数增长
- 企业权限模型（RLS/CLS）必须贯穿到 AI 推理的每一步，这极大增加了推理层的复杂度

**这个矛盾正是 Inference & Orchestration 团队每天在解决的核心问题。**

---

## 3. 痛点深度分析

### 痛点 1：Permission-Aware Inference（权限感知的 AI 推理）

#### 为什么这是一个痛点？—— 用场景说话

**场景：某跨国零售公司使用 Quick Suite**

这家公司有三个区域的销售数据：美国、欧洲、亚太。权限设置是：
- 美国区域经理 Alice 只能看美国的数据（Row-Level Security）
- 全球 VP Bob 可以看所有区域的数据
- 财务分析师 Carol 可以看所有区域，但不能看"利润率"这一列（Column-Level Security）

现在，三个人分别问 Quick Suite 同一个问题：**"What's our total revenue this quarter?"**

**传统 BI（没有 AI）的处理方式很简单：**

```
用户发起查询 → SQL WHERE 子句自动加上权限过滤 → 数据库只返回该用户有权看的数据 → 显示结果
```

Alice 看到 $50M（美国），Bob 看到 $120M（全球），Carol 看到 $120M 但没有利润率列。Clean and simple.

**但当 AI（LLM）介入后，问题变复杂了：**

LLM 不是直接查数据库 —— 它是"理解问题 → 生成查询/推理 → 组织自然语言回答"。权限必须在多个环节生效：

1. **Context Construction 阶段**：给 LLM 的 context 里不能包含用户无权看的数据。如果 Alice 的 prompt 里不小心塞了欧洲的数据摘要，LLM 可能会在回答中引用它 —— 即使最终数字是对的，中间推理过程已经泄露了信息。

2. **Tool Calling 阶段**：LLM 决定"我需要查数据库"，生成了一个 SQL。这个 SQL 必须自动注入 RLS/CLS 过滤条件。如果 LLM 生成了 `SELECT * FROM sales`，orchestration 层必须在执行前改写成 `SELECT revenue FROM sales WHERE region = 'US'`（对 Alice）。

3. **Response Generation 阶段**：LLM 生成的自然语言回答中不能包含任何越权信息。比如 LLM 不能对 Alice 说"美国收入 $50M，占全球的 42%"—— 因为"42%"隐含了全球总收入是 $119M 的信息，而 Alice 无权知道全球数据。

4. **Follow-up 推理**：用户追问"和上季度比呢？"，LLM 需要在保持权限约束的同时做跨时间的对比推理。权限状态需要在整个对话 session 中持续生效。

**这个痛点的技术本质**：传统 BI 的权限是"查询时过滤"，但 AI 推理的权限需要是"全链路渗透" —— 从输入、到推理过程、到输出，每一步都要权限感知。这大大增加了 Orchestration 层的复杂度。

#### 相关博客参考

- **[Introducing Dataset Q&A](https://aws.amazon.com/blogs/machine-learning/introducing-dataset-qa-expanding-natural-language-querying-for-structured-datasets-in-amazon-quick/)** — 这篇 2026.05 的最新博客明确提到 Dataset Q&A 支持 RLS/CLS 安全控制。但博客只说了"支持"，没有详细说明如何在 LLM 推理链中实现权限感知。这正是值得深挖的技术细节。博客中提到的"step-by-step reasoning"展示给用户看推理过程，如果推理过程中引用了越权数据，这个问题就更显眼了。

- **[Automate governance of Amazon Quick Suite features using custom permissions](https://aws.amazon.com/blogs/business-intelligence/automate-governance-of-amazon-quick-suite-features-using-custom-permissions/)** — 这篇讲的是"功能级别"的权限控制（哪些用户可以用 AI 功能），而不是"数据级别"的权限。两者的关系是：功能权限决定"你能不能用 AI"，数据权限决定"AI 能看到什么数据给你回答"。

- **[Simplify BI identity management with Quick Suite and IAM Identity Center](https://aws.amazon.com/blogs/business-intelligence/simplify-business-intelligence-identity-management-with-amazon-quicksight-and-aws-iam-identity-center/)** — 讲身份认证（你是谁），但认证之后的授权（你能看什么）在 AI 推理链中如何生效，是更深层的问题。

#### 这个方向做 POC 的可行性

- **范围可控**：可以 scope 到"在 orchestration 层实现一个 permission-aware context builder"，即在调用 LLM 之前，根据用户权限自动构建 filtered context
- **可量化**：测试指标是"permission violation rate = 0"（不泄露越权数据）+ "response quality"（权限过滤后回答质量不下降太多）
- **和团队职责高度相关**：这是 Inference & Orchestration 最核心的挑战之一
- **有学术基础**：RAG + access control 是当前 AI 安全研究的热门话题

---

### 痛点 2：Multi-Source Orchestration（多数据源编排的复杂性）

#### 为什么这是一个痛点？—— 用场景说话

**场景：某 SaaS 公司的运营团队使用 Quick Suite**

这家公司的数据分散在多个系统中：
- **Salesforce**：客户信息和销售管线
- **Amazon RDS（PostgreSQL）**：产品使用数据和计费
- **S3**：客服工单的原始日志（非结构化文本）
- **Redshift**：历史财务数据仓库

运营经理问 Quick Suite：**"Which enterprise customers are at risk of churning this quarter?"**

要回答这个问题，AI 需要：

1. 从 **Salesforce** 拉客户的合同到期日和最近的沟通记录
2. 从 **RDS** 查这些客户最近 30 天的产品使用频率（是否在下降）
3. 从 **S3** 检索这些客户最近的客服工单，看有没有投诉或不满
4. 从 **Redshift** 查这些客户的付款历史（有没有延迟付款的趋势）
5. **综合以上所有信息**，给出 churn risk 评估

**Orchestration 层面临的挑战：**

**挑战 a：Source Selection（该查哪些数据源？）**

用户只问了一句话。Orchestration 层需要：
- 理解这个问题涉及哪些数据维度（合同、使用量、客服、财务）
- 知道每个维度的数据在哪个数据源里
- 决定查询策略：是全查还是先查一部分，看结果再决定要不要查其他的？

如果用户问的是"What's our revenue?"这种简单问题，可能只需要查 Redshift。但复杂问题需要跨多个数据源。**Orchestration 层怎么智能地做这个判断？** 查少了答案不完整，查多了浪费时间和成本。

**挑战 b：Parallel vs Sequential Retrieval（并行还是串行检索？）**

四个数据源的查询可以并行吗？不一定：
- Salesforce 和 Redshift 的查询是独立的，可以并行
- 但 S3 的客服工单检索可能需要先知道"哪些客户"（来自 Salesforce 的结果），才能缩小搜索范围
- 如果全部串行：总延迟 = 四个查询延迟之和，用户等太久
- 如果全部并行：S3 可能在没有客户名单的情况下做全量搜索，浪费资源

**最优策略**：先并行查 Salesforce + Redshift → 拿到客户名单 → 再并行查 RDS + S3。这个 DAG（有向无环图）的编排逻辑需要 orchestration 层自动规划。

**挑战 c：Result Fusion（结果合并）**

四个数据源返回的结果格式完全不同：
- Salesforce 返回 JSON 格式的客户记录
- RDS 返回 SQL 查询结果的表格
- S3 返回非结构化的工单文本
- Redshift 返回聚合后的财务数字

Orchestration 层需要把这些异构结果统一成 LLM 能理解的 context，然后让 LLM 做综合推理。怎么拼接？每个数据源的结果放多少进 context？context window 有限的时候怎么取舍？

**挑战 d：Latency & Cost（延迟和成本）**

每个数据源的响应时间差异很大：
- Redshift 聚合查询可能 200ms
- Salesforce API 调用可能 2 秒
- S3 上的全文搜索可能 5 秒

用户不会等 10 秒才看到答案。Orchestration 层需要做 timeout management —— 如果 S3 太慢，是等它还是先用已有的结果给一个部分回答？

#### 相关博客参考

- **[Announcing embedded chat in Amazon Quick Suite](https://aws.amazon.com/blogs/business-intelligence/announcing-embedded-chat-in-amazon-quick-suite/)** — 这篇提到 embedded chat 支持 40+ 数据源和"跨 structured data 和 unstructured knowledge 的统一对话"。这意味着多数据源编排已经是产品需求，但具体的编排策略（source selection、parallel retrieval、result fusion）是底层技术挑战。博客还提到 MCP 自定义连接，说明数据源还在不断增加，编排的复杂度只会更高。

- **[Build embedded analytics architectures using Amazon QuickSight](https://aws.amazon.com/blogs/business-intelligence/build-embedded-analytics-architectures-using-amazon-quicksight/)** — 嵌入式分析的架构蓝图，展示了 multi-tenant 部署中多个数据源的集成模式。

- **客户案例 [Tradeshift](https://aws.amazon.com/blogs/business-intelligence/how-tradeshift-delivers-value-to-buyers-and-sellers-through-amazon-quick-suite-and-amazon-q/)** — Tradeshift 处理 1M 到 100M+ 行数据，跨多个数据源做嵌入式分析。他们的 AI chat agent 需要跨这些数据源做推理 —— 正是多数据源编排的真实客户场景。

#### 这个方向做 POC 的可行性

- **范围可控**：可以 scope 到"intelligent source routing"—— 给定一个用户问题，自动判断需要查哪些数据源，并生成最优的查询 DAG
- **可量化**：测试指标是 retrieval coverage（是否查了该查的数据源）、latency（总响应时间）、cost（LLM token 消耗和数据源查询次数）
- **和团队职责相关**：这就是"Orchestration"的核心含义
- **技术上有深度但可 scope**：不需要真的接 25 个数据源，用 2-3 个模拟数据源就能验证编排逻辑

---

### 痛点 3：Orchestration Observability（编排链路的可观测性）

#### 为什么这是一个痛点？—— 用场景说话

**场景：Quick Suite 的 on-call 工程师收到告警**

凌晨 2 点，监控系统报警：某个企业客户的 Quick Flows 工作流失败率从 0.1% 飙升到 15%。On-call 工程师需要快速定位问题。

一个 Quick Flows 请求的完整链路是：

```
用户输入
  → Intent Classification（意图识别）
    → Data Source Selection（选择数据源）
      → Permission Filtering（权限过滤）
        → Data Retrieval（数据检索）
          → Context Construction（构建 prompt context）
            → LLM Inference（调用 Bedrock）
              → Output Parsing（解析 LLM 输出）
                → Tool Calling（如果 LLM 决定调用工具）
                  → Secondary LLM Inference（二次推理）
                    → Response Formatting（格式化最终回答）
                      → 返回用户
```

**On-call 工程师面临的问题：**

**问题 a：错在哪一步？**

15% 的请求失败了，但失败可能发生在任何一步：
- 是 LLM 返回了 malformed JSON 导致 output parsing 失败？
- 是某个数据源（比如 Salesforce API）在超时？
- 是权限过滤逻辑有 bug，导致过滤后 context 为空，LLM 无法回答？
- 是 LLM 的 tool calling 进入了死循环（调用工具 → 工具返回 → LLM 又调用同一个工具）？

如果没有端到端的 trace，on-call 只能一个一个环节去查日志，在凌晨 2 点压力下极其低效。

**问题 b：为什么 LLM 给了这个回答？**

即使请求没有"失败"（HTTP 200），但用户投诉"AI 的回答不对"。这比失败更难 debug：
- LLM 看到了什么 context？
- 它为什么选择了这个 tool 而不是那个？
- 中间的 reasoning chain 是什么？
- 权限过滤有没有误删了关键信息？

**问题 c：批量问题 vs 个例**

15% 的失败率 —— 是所有用户都受影响，还是只有某类请求/某个数据源/某个区域？需要能按维度聚合分析。

#### 相关博客参考

- **[Create centralized monitoring for Amazon Quick Suite administration](https://aws.amazon.com/blogs/business-intelligence/create-centralized-monitoring-for-amazon-quick-suite-administration/)** — 这篇博客讲了如何用 CloudTrail + CloudWatch + Glue + Athena 搭建 Quick Suite 的监控 dashboard。但它监控的是"管理层面"的东西（usage patterns、cost、permissions），不是"AI 推理链路层面"的东西。也就是说，现有的监控能告诉你"有多少人在用 AI 功能"，但不能告诉你"某个 AI 推理请求为什么失败了"。**这个 gap 正是痛点所在。**

- **[Introducing Dataset Q&A](https://aws.amazon.com/blogs/machine-learning/introducing-dataset-qa-expanding-natural-language-querying-for-structured-datasets-in-amazon-quick/)** — Dataset Q&A 展示了 "step-by-step reasoning" 给最终用户看。但这是面向用户的展示，不是面向工程师的 debug 工具。工程师需要看到的是更底层的信息：每一步的输入输出、latency breakdown、error details。

#### 这个方向做 POC 的可行性

- **范围可控**：可以 scope 到"给 orchestration 链路的每一步加 structured trace，并构建一个 trace viewer"
- **可量化**：测试指标是 MTTR（Mean Time To Resolution，平均故障恢复时间）的减少
- **和团队职责相关**：Orchestration 团队自己就是最需要这个工具的人
- **技术上可参考**：类似于 LangSmith、LangFuse 这些 LLM observability 工具的思路，但针对 Quick Suite 的特定编排链路定制
- **风险**：相对偏"内部工具"，不直接面向客户，可能在 presentation 时不如面向客户的功能有冲击力

---

### 痛点 4：Inference Cost Optimization（推理成本优化）

#### 为什么这是一个痛点？—— 用场景说话

**场景：某金融公司 500 个分析师每天使用 Quick Suite**

这家公司的分析师每天通过 Quick Suite 的 AI chat 问各种问题。但仔细看他们的查询模式：

**模式 a：重复查询**

每天早上 9 点，50 个分析师几乎同时问："What's yesterday's trading volume?"。这 50 个请求都会触发：数据检索 → context 构建 → LLM 推理 → 返回结果。但其实第一个人问的时候结果就确定了，后面 49 个人的 LLM 推理完全是浪费。

**问题是**：这些查询的表述不完全相同 —— "yesterday's trading volume"、"what was the volume traded yesterday"、"show me trading vol for the previous day"。传统的精确匹配缓存无法识别它们是同一个问题。需要 **semantic cache**（语义缓存）—— 基于意图相似度而不是字符串匹配来命中缓存。

**模式 b：简单问题用了大炮打蚊子**

分析师问的问题复杂度差异巨大：
- 简单："What's AAPL's current price?"（直接查表，不需要 LLM 推理）
- 中等："Compare AAPL and MSFT performance this quarter"（需要查数据 + 简单推理）
- 复杂："Based on current market trends and our portfolio allocation, what sectors should we increase exposure to?"（需要多数据源 + 深度推理 + 风险评估）

如果所有请求都用同一个大模型（比如 Claude Opus 或 GPT-4 级别），简单问题的成本被严重浪费。

**智能路由策略**：
- 简单查询 → 直接走 SQL 查询，跳过 LLM
- 中等查询 → 用小模型（Haiku 级别）
- 复杂查询 → 用大模型（Opus 级别）

但 **怎么快速、准确地判断一个查询的复杂度？** 这个分类器本身不能太重（否则分类的成本就抵消了节省的成本）。

**模式 c：不必要的多轮推理**

用户问"Show me a bar chart of monthly revenue"。理论上这不需要 LLM 推理 —— 这是一个标准的 visualization 模板请求。但如果 orchestration 层不能识别这类模式化请求，它会走完整的 LLM 推理链路。

#### 相关博客参考

- **[Best practices for Amazon QuickSight SPICE and direct query mode](https://aws.amazon.com/blogs/business-intelligence/best-practices-for-amazon-quicksight-spice-and-direct-query-mode/)** — SPICE vs Direct Query 的选择框架。SPICE 本质上就是一种"缓存" —— 预计算好的数据放在内存里，避免每次都查底层数据库。这个思路可以延伸到 AI 推理层：预计算好的 AI 回答是否也可以"缓存"？

- **客户案例 [Tradeshift](https://aws.amazon.com/blogs/business-intelligence/how-tradeshift-delivers-value-to-buyers-and-sellers-through-amazon-quick-suite-and-amazon-q/)** — 82% support ticket 减少、80% 成本节省。但这是总体成本。如果推理成本能进一步优化，利润空间更大。

- **[NFL IQ](https://www.nfl.com/iq)** — 100K+ 球迷使用的 AI agent。在这种面向消费者的场景下，查询量巨大且高度重复（"How did the Chiefs do last week?"），semantic cache 的价值最大。

#### 这个方向做 POC 的可行性

- **范围可控**：可以 scope 到"semantic query cache for Quick Suite inference"—— 用 embedding similarity 做缓存命中判断
- **可量化**：cache hit rate、cost reduction percentage、latency improvement —— 都是非常直观的数字，presentation 时很有说服力
- **和团队职责相关**：inference 层的成本直接影响产品定价和利润率
- **技术实现相对简单**：embedding + vector similarity search + cache invalidation 策略，12 周内可以做出有意义的 POC
- **优势**：成本优化是任何 manager 都关心的话题，直接影响 P&L

---

### 痛点 5：Agent Action Safety（Agent 操作的安全边界）

#### 为什么这是一个痛点？—— 用场景说话

**场景：某制造企业的供应链团队使用 Quick Flows**

这家公司配置了一个 Custom Agent，连接了 ERP 系统（SAP）、邮件系统、和供应链管理平台。Agent 被授权可以：
- 查询库存水平
- 生成采购订单草稿
- 发送供应商询价邮件

供应链经理对 agent 说：**"Our widget inventory is running low. Order 10,000 units from our primary supplier."**

**如果 agent 直接执行会发生什么？**

1. Agent 查询库存 → 确认 widget 库存低于阈值 ✓
2. Agent 在 SAP 中创建采购订单：10,000 units × $5.00 = $50,000 ← **直接创建了一个 $50,000 的财务承诺**
3. Agent 发邮件给供应商确认订单 ← **外部可见的操作，无法撤回**

**问题在哪？**

- 经理可能说错了数量（想说 1,000 不是 10,000）
- Agent 可能选错了供应商（"primary supplier" 是哪个？如果理解错了呢？）
- $50,000 的采购可能需要上级审批，agent 绕过了审批流程
- 邮件一旦发出去就无法撤回

**更危险的场景**：Agent 的 tool calling 进入了意外的推理路径。比如 LLM 决定"先查一下所有供应商的报价再决定"，然后给 10 个供应商同时发了询价邮件 —— 这些供应商可能会以为公司要大量采购，导致市场价格波动。

**这个痛点的技术本质：LLM 的输出是概率性的，但企业操作需要确定性保障。** Orchestration 层需要在 LLM 决定执行某个 action 和实际执行之间，插入一个安全审查层。

#### 相关博客参考

- **[Automate governance of Amazon Quick Suite features using custom permissions](https://aws.amazon.com/blogs/business-intelligence/automate-governance-of-amazon-quick-suite-features-using-custom-permissions/)** — 这篇讲了功能级别的权限控制（哪些用户可以用 AI 功能）。但功能权限 ≠ 操作安全。用户有权使用 agent ≠ agent 的每个操作都应该被自动执行。

- **[Build conditional analytics in Amazon Quick Suite using advanced filtering](https://aws.amazon.com/blogs/business-intelligence/build-conditional-analytics-in-amazon-quick-suite-using-advanced-filtering/)** — 条件逻辑和过滤。在 agent action 场景中，需要类似的条件逻辑：当操作金额超过阈值时，需要人工审批。

#### 这个方向做 POC 的可行性

- **范围可控**：可以 scope 到"action execution gateway"—— 一个拦截 agent action 的中间层，根据规则决定自动执行、需要审批、或拒绝
- **可量化**：blocked unsafe actions rate、false positive rate（不该拦的被拦了）、approval latency
- **和团队职责相关**：Quick Flows 和 Custom Agents 是 Quick Suite 的差异化功能，安全执行是基础
- **风险**：可能需要较深的 agent 框架理解，对实习生来说上手难度稍高
- **优势**：AI safety 是当前行业热门话题，在 presentation 时有很强的叙事性

---

## 4. POC 方向对比总结

| 维度 | 痛点 1：Permission-Aware Inference | 痛点 2：Multi-Source Orchestration | 痛点 3：Observability | 痛点 4：Cost Optimization | 痛点 5：Agent Safety |
|------|------|------|------|------|------|
| **与团队职责的匹配度** | ★★★★★ 核心职责 | ★★★★★ 核心职责 | ★★★★ 强相关 | ★★★★ 强相关 | ★★★★ 相关 |
| **12 周可交付** | ★★★★ 可 scope | ★★★ 需精心 scope | ★★★★ 可 scope | ★★★★★ 最易 scope | ★★★ 需深入理解 agent 框架 |
| **Presentation 冲击力** | ★★★★ 安全+合规叙事 | ★★★★ 技术深度叙事 | ★★★ 偏内部工具 | ★★★★★ 成本数字最直观 | ★★★★★ AI safety 热门话题 |
| **提前做 POC 的可行性** | ★★★★ 可模拟 | ★★★★ 可模拟 | ★★★ 需要了解内部架构 | ★★★★★ 最容易提前做 | ★★★ 需要了解 agent 框架 |
| **体现"深入了解产品"** | ★★★★★ 最能体现 | ★★★★ 能体现 | ★★★ 一般 | ★★★ 一般 | ★★★★ 能体现 |
| **客户案例支撑** | ★★★★ Dataset Q&A blog | ★★★★ Tradeshift, NFL IQ | ★★★ 监控 blog 间接相关 | ★★★★ NFL IQ, SPICE | ★★★ 相对少 |

---

## 5. 推荐进一步探索的博客

根据以上分析，以下博客最值得深入阅读（按优先级排序）：

### Tier 1：必读（直接相关）

1. **[Introducing Dataset Q&A](https://aws.amazon.com/blogs/machine-learning/introducing-dataset-qa-expanding-natural-language-querying-for-structured-datasets-in-amazon-quick/)** — 最新的 inference 层产品发布，展示了 LLM 如何与结构化数据交互，提到了 RLS/CLS 和 step-by-step reasoning。关联痛点 1 和 4。

2. **[Announcing embedded chat in Amazon Quick Suite](https://aws.amazon.com/blogs/business-intelligence/announcing-embedded-chat-in-amazon-quick-suite/)** — embedded chat 的架构和 40+ 数据源集成，直接关联痛点 2（多数据源编排）和痛点 5（agent action）。

3. **[Reimagine business intelligence: QuickSight evolves to Quick Suite](https://aws.amazon.com/blogs/business-intelligence/reimagine-business-intelligence-amazon-quicksight-evolves-to-amazon-quick-suite/)** — 产品全局视图，理解每个子产品的定位和它们之间的关系。

### Tier 2：推荐阅读（提供技术上下文）

4. **[Enhance Quick Suite dashboards with on-demand data refresh](https://aws.amazon.com/blogs/business-intelligence/enhance-amazon-quick-suite-dashboards-with-on-demand-data-refresh/)** — 架构模式（Lambda + API Gateway）和 Wilbur Design Doc 接近，可以作为 POC 架构的参考。

5. **[Create centralized monitoring for Quick Suite administration](https://aws.amazon.com/blogs/business-intelligence/create-centralized-monitoring-for-amazon-quick-suite-administration/)** — 理解现有监控能做什么，痛点 3 就是现有监控做不到的那部分。

6. **[Automate governance using custom permissions](https://aws.amazon.com/blogs/business-intelligence/automate-governance-of-amazon-quick-suite-features-using-custom-permissions/)** — 理解企业治理需求，EventBridge + Lambda 的架构模式可复用。

### Tier 3：背景阅读（理解客户场景）

7. **[Tradeshift case study](https://aws.amazon.com/blogs/business-intelligence/how-tradeshift-delivers-value-to-buyers-and-sellers-through-amazon-quick-suite-and-amazon-q/)** — 真实客户如何使用 Quick Suite，1M-100M+ 行数据的规模。

8. **[NFL IQ](https://www.nfl.com/iq)** — 面向消费者的 AI agent 案例，100K+ 用户，高并发场景。

---

## 6. 结论：选定痛点 1 + 痛点 4，合并为一个 POC

### 6.1 为什么选这两个？

经过对比分析，我们决定聚焦 **痛点 1（Permission-Aware Inference）** 和 **痛点 4（Inference Cost Optimization）**，并将它们合并为一个统一的 POC 项目。

**核心洞察：这两个痛点在架构上有天然的交汇点。**

一个"语义缓存"如果不考虑权限，就是一个通用的 tutorial 级别的项目（网上到处都是）。但在企业场景中，**同一个问题，不同权限的用户应该得到不同的答案**。把"权限隔离"注入到"语义缓存"中，就变成了一个 non-trivial 的工程问题 —— 这正是 Inference & Orchestration 团队每天面对的。

**选择理由：**

| 评估维度 | 痛点 1 + 4 结合 | 说明 |
|---------|----------------|------|
| 与 Pankhuri 团队职责的匹配 | ★★★★★ | Inference（推理）= 痛点 4；权限贯穿推理链 = 痛点 1。这就是她团队的名字 |
| 入职前可做出 working demo | ★★★★ | 用模拟数据 + 模拟权限体系即可验证核心逻辑 |
| Presentation 冲击力 | ★★★★★ | 有成本数字（cache hit rate, cost reduction）+ 安全数字（zero permission violation）|
| 体现深入理解产品 | ★★★★★ | 不是做通用缓存，而是解决"企业权限 + AI 推理"的交叉问题 |
| 客户案例支撑 | ★★★★★ | NFL IQ（100K 用户高并发）、Tradeshift（multi-tenant 权限隔离）、Dataset Q&A（RLS/CLS）|
| 12 周可交付 | ★★★★ | scope 可控：核心是 embedding + permission hash + cache logic |

**为什么不选其他三个：**

- **痛点 2（Multi-Source Orchestration）**：太宽泛。"智能选择数据源"这件事 scope 不好切 —— 做小了就是一个 if-else 路由，做大了要处理 DAG 编排、延迟管理、结果融合，12 周不够。
- **痛点 3（Observability）**：偏内部工具。Presentation 时很难讲出客户故事（"我做了一个给工程师用的 debug 工具"vs"我帮客户省了 40% 的 AI 推理成本"）。而且不接触真实生产系统的 trace 数据，很难做出有说服力的 demo。
- **痛点 5（Agent Safety）**：概念上很性感（AI safety 是热门话题），但实现上需要深入理解团队内部的 agent 执行框架 —— 这是入职前拿不到的。而且偏 policy/rule engine 层面，engineering 深度不如痛点 1+4。

### 6.2 POC 要解决的问题：从"没有解决"到"解决后"

#### 没有解决时的状态（Current State / Pain）

以 **NFL IQ** 场景为例（100K+ 球迷使用 Quick Suite AI agent）：

**问题 A：推理成本失控**

- 周日比赛日，10,000 个球迷在 30 分钟内问本质相同的问题："How did the Chiefs do today?"（表述各异：Chiefs score, KC game result, what happened with Kansas City...）
- 每一个请求都走完整链路：query understanding → data retrieval → context construction → LLM inference → response generation
- LLM 调用成本 ~$0.01-0.05/request × 10,000 = **$100-500 被浪费在重复推理上**
- 而且 P50 延迟 2-5 秒，用户体验差

**问题 B：权限泄露风险**

- 如果换成企业场景（比如 Tradeshift 的 multi-tenant 嵌入式分析）：
  - 买家 A 只能看自己的发票数据
  - 买家 B 只能看自己的发票数据
  - 卖家 C 可以看所有关联买家的数据
- 如果用"通用语义缓存"：A 问了 "What's my outstanding balance?"，缓存了答案 "$15,000"。B 问了类似的问题，语义匹配命中了缓存 —— **返回了 A 的数据给 B**。这就是 permission violation。
- 所以"不做权限感知的缓存"在企业场景中是 **不可用的**，甚至是 **危险的**。

**问题 C：两难困境**

- 如果不做缓存 → 成本高、延迟大
- 如果做通用缓存 → 权限泄露
- 如果按 UserID 做独立缓存 → 缓存命中率极低（每个用户的缓存互相不共享），几乎等于没做

#### 解决后的目标状态（Target State）

- **相同权限范围的用户之间**共享缓存：如果 Alice 和 Bob 都只有美国区域的数据权限，Alice 问过的问题 Bob 可以命中缓存
- **不同权限范围的用户之间**严格隔离：VP（全球权限）的缓存绝不会被区域经理（美国权限）命中
- **Cache hit rate > 40%**（企业工作负载），意味着 40% 的 LLM 调用被省掉
- **Permission violation rate = 0%**（硬约束，不可妥协）
- **P50 延迟从 2-5s 降到 <100ms**（缓存命中时）

### 6.3 选择背景数据集：为什么用 Tradeshift 而不是 NFL IQ

我们需要一个博客案例作为 POC 的模拟背景数据集。对比两个候选：

| 维度 | NFL IQ | Tradeshift |
|------|--------|------------|
| 是否已有权限隔离需求？ | ❌ 面向消费者，所有人看同样的公开数据 | ✓ Multi-tenant，买家/卖家/管理员权限不同 |
| 是否博客里已经解决了缓存问题？ | 没有讨论缓存 | 没有讨论缓存 |
| 数据模型是否好模拟？ | 体育统计数据，公开可获取 | 发票/交易数据，可以 synthetic generate |
| 能否体现权限感知的价值？ | ❌ 没有权限差异，做不出"权限感知"的 demo | ✓ 天然的 multi-tenant 权限场景 |
| 查询模式是否有重复性？ | ✓ 高度重复（同一场比赛） | ✓ 高度重复（月度报表、余额查询） |

**结论：用 Tradeshift 的业务场景作为背景数据集。**

理由：
1. Tradeshift 博客 **没有** 讨论"推理层缓存"或"权限感知缓存" —— 这正是我们 POC 要补的 gap
2. 它天然有 multi-tenant 权限模型（买家只能看自己的数据、卖家看关联数据、平台管理员看全部）
3. 数据模型简单可模拟：invoices, payments, suppliers, buyers —— 用 Python 生成 synthetic data 即可
4. 查询模式有高重复性："What's my outstanding balance?"、"Show payment status for last month" 这类查询每个租户都会问

### 6.4 High-Level 设计概览

#### 项目名称（暂定）

**Permission-Aware Semantic Cache for Enterprise AI Inference**

（权限感知的企业级 AI 推理语义缓存）

#### 模拟场景：Tradeshift-like Multi-Tenant 电子发票平台

```
角色和权限模型：
┌─────────────────────────────────────────────────────────────┐
│ Platform Admin (平台管理员)                                    │
│ → 可以看所有 tenant 的所有数据                                 │
├─────────────────────────────────────────────────────────────┤
│ Seller: Acme Corp (卖家)                                     │
│ → 可以看所有与 Acme Corp 相关的交易（跨多个买家）              │
├─────────────────────────────────────────────────────────────┤
│ Buyer: TechStart Inc (买家 A)     │ Buyer: GlobalMfg (买家 B) │
│ → 只能看 TechStart 自己的发票     │ → 只能看 GlobalMfg 的发票  │
└─────────────────────────────────────────────────────────────┘
```

#### 系统架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Request                              │
│  Query: "What's my outstanding balance?"                         │
│  User: buyer_techstart (RLS: tenant_id = 'techstart')           │
└─────────────────────┬───────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│  Step 1: Permission Resolution (权限解析)                        │
│                                                                  │
│  Input:  user_id = "buyer_techstart"                             │
│  Output: permission_profile = {                                  │
│            rls_filters: {"tenant_id": ["techstart"]},            │
│            cls_exclusions: [],                                    │
│            role: "buyer"                                         │
│          }                                                       │
│  → permission_hash = sha256(canonical(permission_profile))       │
│    = "b7c2a1..."                                                 │
│                                                                  │
│  技术：Lambda 调用 DynamoDB 中的权限配置表                        │
└─────────────────────┬───────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│  Step 2: Semantic Cache Lookup (语义缓存查询)                    │
│                                                                  │
│  1. query_embedding = Bedrock Titan Embeddings(user_query)       │
│  2. 在向量索引中搜索:                                            │
│     WHERE cosine_similarity(cached_embedding, query_embedding)   │
│           > THRESHOLD (e.g., 0.92)                               │
│     AND   permission_hash = "b7c2a1..."                          │
│     AND   created_at > (now - TTL)                               │
│                                                                  │
│  → CACHE HIT:  返回缓存结果 (latency ~50-100ms)                 │
│  → CACHE MISS: 继续 Step 3                                      │
│                                                                  │
│  技术：OpenSearch Serverless (向量搜索) 或 DynamoDB + pgvector   │
└──────────┬──────────────────────────────────┬───────────────────┘
           │ HIT                              │ MISS
           ▼                                  ▼
┌──────────────────┐          ┌───────────────────────────────────┐
│  直接返回         │          │  Step 3: Permission-Filtered       │
│  cached_response │          │  Data Retrieval (权限过滤的数据检索) │
│                  │          │                                     │
│  记录 metrics:   │          │  生成 SQL:                          │
│  - cache_hit++   │          │  SELECT invoice_id, amount, status  │
│  - latency_ms    │          │  FROM invoices                      │
│  - cost_saved    │          │  WHERE tenant_id = 'techstart'  ← RLS│
│                  │          │    AND status = 'outstanding'        │
│                  │          │                                     │
└──────────────────┘          │  技术：Bedrock LLM 生成 SQL +       │
                              │        自动注入 RLS WHERE 条件       │
                              └───────────────┬───────────────────┘
                                              │
                                              ▼
                              ┌───────────────────────────────────┐
                              │  Step 4: LLM Inference (LLM 推理)  │
                              │                                     │
                              │  Context = filtered_data_results    │
                              │  Prompt = "Based on the following   │
                              │   data for this tenant, answer..."  │
                              │                                     │
                              │  → LLM generates natural language   │
                              │    response                         │
                              │                                     │
                              │  技术：Bedrock (Claude / Nova)      │
                              │  成本：~$0.01-0.05 per request      │
                              └───────────────┬───────────────────┘
                                              │
                                              ▼
                              ┌───────────────────────────────────┐
                              │  Step 5: Cache Write-Back (回写缓存)│
                              │                                     │
                              │  存储到向量索引:                     │
                              │  {                                   │
                              │    query_embedding: [...],           │
                              │    permission_hash: "b7c2a1...",     │
                              │    response: "Your outstanding...",  │
                              │    dataset_version: "v2026-05-05",   │
                              │    created_at: timestamp             │
                              │  }                                   │
                              │                                     │
                              │  技术：写入 OpenSearch / DynamoDB    │
                              └───────────────────────────────────┘
```

#### Cache Invalidation（缓存失效）

```
┌───────────────────────────────────────────────────────────┐
│  数据源更新事件 (Data Refresh Event)                        │
│  例：SPICE dataset "invoices" 完成了新的 ingestion          │
└─────────────────────┬─────────────────────────────────────┘
                      │
                      ▼
┌───────────────────────────────────────────────────────────┐
│  EventBridge Rule                                          │
│  Pattern: source = "aws.quicksight",                       │
│           detail-type = "SPICE Ingestion State Change",    │
│           detail.IngestionStatus = "COMPLETED"             │
└─────────────────────┬─────────────────────────────────────┘
                      │
                      ▼
┌───────────────────────────────────────────────────────────┐
│  Lambda: Cache Invalidator                                 │
│  → 根据 dataset_id 删除对应的所有缓存条目                   │
│  → 或标记为 stale，下次查询时 bypass                        │
└───────────────────────────────────────────────────────────┘
```

#### 关键设计决策（Design Doc 中需要讨论的）

| 决策点 | 选项 | 需要实验验证的 |
|--------|------|--------------|
| **相似度阈值** | 0.90 / 0.92 / 0.95 | 不同阈值下的 precision vs recall trade-off |
| **Permission hash 粒度** | per-user / per-role / per-effective-scope | 哪种粒度能在安全性和命中率之间取得平衡 |
| **缓存存储** | OpenSearch Serverless vs DynamoDB + 自建向量索引 | 成本、延迟、运维复杂度对比 |
| **TTL 策略** | 固定 TTL vs 事件驱动 invalidation vs hybrid | 数据新鲜度 vs 命中率 |
| **Embedding 模型** | Titan Embeddings v2 vs Cohere Embed | 语义区分度（"revenue this quarter" vs "revenue last quarter" 能否区分）|

#### 成功指标

| 指标 | 目标 | 为什么重要 |
|------|------|-----------|
| Cache Hit Rate | >40% | 40% 的 LLM 调用被省掉 = 40% 成本节省 |
| Permission Violation Rate | **0%** | 硬约束。一次泄露就是安全事故 |
| Cache Precision | >95% | 缓存返回的答案必须正确（不能答非所问）|
| P50 Latency (hit) | <100ms | 对比 miss 的 2-5s，体验提升 20-50x |
| Cost per request (avg) | 降低 30-50% | 直接影响产品定价 |

### 6.5 下一步：详细设计文档

> 本节的 high-level 设计将在独立的设计文档中细化，包括：
> - 具体的 synthetic data schema（模拟 Tradeshift 的发票数据）
> - 模拟的查询工作负载（query workload patterns）
> - 每个组件的具体 AWS 服务选型和配置
> - 测试计划和 benchmark 方案
> - 入职前 vs 入职后的 scope 划分
