---
title: "客户案例分析：Tradeshift 如何用 Quick Suite 服务全球买卖双方"
tier: "Tier 3"
original_url: "https://aws.amazon.com/blogs/business-intelligence/how-tradeshift-delivers-value-to-buyers-and-sellers-through-amazon-quick-suite-and-amazon-q/"
publish_date: "2025-12-19"
---

# 客户案例分析：Tradeshift 如何用 Quick Suite 服务全球买卖双方

> 原文链接：[How Tradeshift delivers value to buyers and sellers through Amazon Quick Suite and Amazon Q](https://aws.amazon.com/blogs/business-intelligence/how-tradeshift-delivers-value-to-buyers-and-sellers-through-amazon-quick-suite-and-amazon-q/)
>
> 发布时间：2025 年 12 月 19 日
>
> 作者：Tradeshift 团队（Raphael Bres, Robert Iordache, Anca Andone, Ioana Ploesteanu）+ AWS SA Roy Yung

---

## 一、为什么要读这篇案例？

这不是一篇"某公司用了 AWS 很满意"的营销文。它是目前公开资料中，**最完整地展示 Quick Suite 在企业级 SaaS 场景中端到端落地**的案例。对 Lindsey 来说，读这篇案例可以回答三个关键问题：

1. **谁在用 Quick Suite？** —— 不是小型创业公司，而是处理全球电子发票的 B2B 平台，数据量从 1M 到 100M+ 行
2. **他们用 Quick Suite 解决什么问题？** —— 替换自研 BI 工具，嵌入到自己的 SaaS 产品中给客户用
3. **效果怎么样？** —— 82% support ticket 减少、80% 成本节省、报告从数周缩到 4 天

---

## 二、Tradeshift 是谁？业务背景

### 2.1 公司定位

Tradeshift 是一个全球性的 **电子发票（e-invoicing）和应付账款自动化（AP automation）平台**。简单来说：

- **买方（Buyer）**：大型企业的采购部门，需要管理采购订单（Purchase Order）、跟踪供应商、控制支出
- **卖方（Seller）**：供应商，需要了解发票什么时候能收到付款、哪些客户付款快/慢

Tradeshift 作为平台，连接买卖双方，帮助他们数字化整个交易流程。

> **对 Lindsey 的提示**：Tradeshift 本身就是一个 SaaS 产品，它把 Quick Suite 嵌入到自己的产品里给终端客户用。这意味着 Quick Suite 不只是"AWS 自己的 BI 工具"，它被设计成可以嵌入到第三方应用中的**分析引擎**。这个"嵌入式分析（Embedded Analytics）"场景是 Quick Suite 非常重要的商业模式。

### 2.2 数据规模

根据 Tradeshift 的前序博文（[Transforming B2B intelligence](https://aws.amazon.com/blogs/business-intelligence/transforming-b2b-intelligence-tradeshifts-journey-with-amazon-quicksight-and-amazon-q/)），他们处理的数据量级是 **1M 到 100M+ 行**。这不是 demo 数据 —— 这是真实的全球交易数据。

---

## 三、迁移前的痛点：自研 BI 工具 Insight Center

Tradeshift 之前用的是自研的 BI 工具叫 **Insight Center**。博文列出了它的三个硬限制：

| 限制 | 数值 | 为什么这是问题 |
|------|------|---------------|
| 数据行数上限 | 10,000 行 | 全球交易平台的数据量远超此限制，无法做有意义的趋势分析 |
| 定时报告大小上限 | 25 MB | 稍微复杂的报告就会超限 |
| 历史数据保留 | 6 个月 | 企业客户通常需要看 1-3 年的趋势，6 个月根本不够 |

除了这些硬限制，Insight Center 还有一个更根本的问题：**维护成本高，消耗工程资源**。这是很多企业放弃自研 BI 的核心原因 —— BI 不是他们的核心业务，但却需要持续投入工程团队去维护。

> **对 Lindsey 的提示**：这些限制看起来很"低级"，但这恰恰说明了一个现实 —— 很多企业的 BI 工具是在业务早期赶工搭建的，随着数据增长，最终不得不迁移到专业平台。Quick Suite 的 SPICE 引擎（Super-fast, Parallel, In-memory Calculation Engine，超快速并行内存计算引擎）就是为了解决这类数据规模问题而设计的。

---

## 四、他们如何使用 Quick Suite？技术架构要点

### 4.1 嵌入式分析架构（Embedded Analytics）

Tradeshift 没有让客户直接登录 AWS 控制台看 dashboard。他们把 Quick Suite 的 dashboard **嵌入到自己的 Web 应用**中。客户在 Tradeshift 的界面里直接看到分析报表，完全不知道底层是 Quick Suite。

这个模式在技术上叫 **Embedded Analytics**，需要解决几个问题：
- **多租户隔离（Multi-tenant）**：买方 A 不能看到买方 B 的数据
- **身份映射**：Tradeshift 的用户系统要和 Quick Suite 的权限系统对接
- **UI 融合**：嵌入的 dashboard 在视觉上要和 Tradeshift 的产品风格一致

### 4.2 买方（Buyer）Dashboard 矩阵

Tradeshift 为买方客户构建了 **11 个现成的报表和 dashboard**，覆盖了采购的核心流程：

| Dashboard | 功能 | 关键指标 |
|-----------|------|---------|
| PO 生命周期 | 跟踪采购订单从创建到完成的全过程 | 处理时间、阶段瓶颈 |
| 工作流监控 | 监控文档在审批流程中的进度 | 审批时间、自动处理率、错误频率 |
| 文档明细 | 逐单跟踪交易文档 | 金额（本币+USD）、税务信息、成本中心 |
| 网络连接 | 管理供应商入驻（onboarding）状态 | 入驻进度、法务文档完整性 |

### 4.3 卖方（Seller）核心功能：付款预测（Payment Predictor）

这是最有技术含量的部分。Tradeshift 用了 Quick Suite 的 **机器学习（ML）能力**来预测发票的付款日期。系统分析：
- 客户历史付款行为
- 历史交易模式
- 市场条件

然后生成预测：这张发票大概什么时候能收到钱？

> **对 Lindsey 的提示**：这个 Payment Predictor 不是简单的规则引擎（比如"30 天账期"），它是基于 ML 模型的预测。这意味着 Quick Suite 底层不仅有 BI 可视化能力，还有 ML 推理能力。这些能力最终都要经过 Inference & Orchestration 层来编排。

### 4.4 Amazon Q 自然语言查询

买卖双方都可以用 **Amazon Q**（Quick Suite 的自然语言问答功能）来提问。博文举了几个真实的查询示例：

**买方场景：**
- "本季度我的平均采购订单处理时间和上季度相比如何？"
- "哪些供应商在上季度的发票错误最多？"
- "按部门对比年度月度支出"

**卖方场景：**
- "超过 $50,000 的发票的平均付款时间是多少？"
- "哪些客户一直提前付款？"
- "根据历史模式，这张发票在 15 天内收到付款的可能性是多少？"

**注意最后一个问题** —— 它不是简单的数据查询，而是**结合 ML 预测模型的推理**。用户用自然语言提问，系统需要：判断意图 → 决定调用 ML 模型而不是直接查数据库 → 获取预测结果 → 用自然语言回答。这就是 **Orchestration（编排）** 的典型场景。

### 4.5 AI Chat Agent：Global Index Report 用例

这是博文中最值得关注的 AI 应用场景。Tradeshift 的 **Global Index Report** 是一份反映全球贸易状态的分析报告。之前的流程：

```
手动收集平台内部数据 → 手动搜索行业/市场洞察 → 人工处理和解读 → 数周时间
```

引入 Quick Suite Chat Agent 后：

```
Chat Agent 自动处理内部交易数据 + 整合外部经济指标 → 生成分析 + 自动生成可视化图表 + 生成执行摘要 → 4 天完成
```

博文举了一个具体例子：分析美国关税对全球贸易的影响。Chat Agent 同时处理了 Tradeshift 内部的交易数据和外部的经济指标数据，交叉分析后生成了带图表的报告。

> **对 Lindsey 的提示**：这个用例直接体现了 **Pain Point 2（多源数据编排）** —— Chat Agent 不是只查一个数据库，它需要同时协调内部数据和外部数据，然后综合分析。这种"多数据源的 AI 推理"正是 Orchestration 层要解决的核心挑战之一。

---

## 五、量化成果

| 指标 | 数值 | 含义 |
|------|------|------|
| 客户采用率 | 60% | 买方和卖方账户中有 60% 在使用分析功能 |
| Support ticket 减少 | 82% | 之前用户不会用分析工具，会提 ticket 找人帮忙；现在自助搞定 |
| 新报表需求响应时间 | 快了 75% | 用户可以自己建报表，不用排队等工程团队 |
| 工程支持需求减少 | 85% | Premium 版本的自助功能让客户自己管理报表 |
| 成本节省 | 80% | 对比自研 BI 工具的维护成本 |
| Global Index Report 制作时间 | 数周 → 4 天 | AI Chat Agent 的直接效果 |

---

## 六、Premium 版本：如何用分析能力创造收入

一个值得注意的商业模式细节：Tradeshift 把 Quick Suite 的分析能力分成了 **基础版和 Premium 版**。Premium 版提供：

- **自定义可视化**：客户可以自己设计 dashboard 布局和图表（这就是 Quick Suite 的 Author/Designer 模式）
- **Data Scenarios**：客户可以用自己的数据模拟不同业务场景（比如"如果付款账期从 30 天改成 45 天，对现金流有什么影响？"）

这意味着 **Tradeshift 把 Quick Suite 的能力打包成了一个可以收费的增值服务**。Quick Suite 不只是帮 Tradeshift 省钱（替换自研 BI），还帮他们赚钱（作为 Premium 功能卖给客户）。

---

## 七、与 Inference & Orchestration 痛点的关联

### 关联 Pain Point 2：多源数据编排

Global Index Report 用例是最直接的例证。Chat Agent 需要：
1. 查询 Tradeshift 内部的交易数据（SPICE 中的结构化数据）
2. 整合外部市场/经济数据
3. 交叉分析两类数据
4. 生成图表和文字摘要

这个流程中，Orchestration 层需要决定：先查哪个数据源？如何合并不同格式的数据？如何确保 LLM 的分析基于准确的数据而不是幻觉？

### 关联 Pain Point 4：推理性能优化

Tradeshift 的数据量级是 1M-100M+ 行。当用户通过 Amazon Q 用自然语言提问时，系统需要：
1. 理解自然语言意图
2. 生成 SQL 或调用 ML 模型
3. 在大规模数据上执行查询
4. 将结果转化为自然语言回答

整个链路的延迟直接影响用户体验。如果用户问一个问题要等 30 秒才有回答，体验就会很差。Inference 层的性能优化（比如查询计划缓存、prompt 模板复用、推理结果缓存）在这个规模下变得至关重要。

### 关联 Pain Point 1：权限感知推理

Tradeshift 是一个多租户平台 —— 买方 A 的数据不能被买方 B 看到。当 Amazon Q 在处理自然语言查询时，必须在推理的每一步都确保数据隔离。这和之前痛点分析中提到的 RLS/CLS 场景完全一致。

### 关联嵌入式场景的特殊挑战

嵌入式场景比 AWS 控制台内使用 Quick Suite 更复杂，因为：
- 身份来源不是 IAM，而是 Tradeshift 自己的用户系统
- 权限模型需要从 Tradeshift 的业务逻辑映射到 Quick Suite 的 RLS/CLS
- UI 渲染在第三方应用内，性能和兼容性要求更高

---

## 八、未来计划（Roadmap 信号）

博文末尾提到了 Tradeshift 的几个发展方向，这些方向暗示了 Quick Suite 团队可能在重点投入的能力：

- **增强异常检测（Anomaly Detection）**：说明 ML 推理能力在持续增强
- **高级付款优化模型**：ML 模型在 Quick Suite 中的应用在深化
- **扩展 Amazon Q 的覆盖范围**：自然语言查询能力在向更多场景渗透
- **嵌入式 Chat Agent**：计划把内部用的 Chat Agent 开放给客户使用（参考 [Announcing embedded chat in Amazon Quick Suite](https://aws.amazon.com/blogs/business-intelligence/announcing-embedded-chat-in-amazon-quick-suite/)）
- **100% 用户采用目标**：200 个主要卖方账户全部启用

---

## 九、读完这篇案例后的关键 Takeaway

1. **Quick Suite 的核心商业价值是"让非技术人员自助分析数据"** —— 82% ticket 减少和 85% 工程支持减少都说明了这一点。Inference & Orchestration 层的工作本质上是让这个"自助"体验更智能、更安全、更快。

2. **嵌入式分析是 Quick Suite 最重要的企业场景之一** —— Tradeshift 的整个案例都是基于 embedding。理解嵌入式架构对理解团队的工作至关重要。

3. **AI 不只是"问答"** —— Global Index Report 用例展示了 AI 在"长文档生成 + 多源分析 + 可视化自动生成"方面的能力。这远超简单的 NLQ（Natural Language Query，自然语言查询），更接近 Agentic AI（智能体 AI）的范畴。

4. **数据规模决定了工程难度** —— 在 100M+ 行数据上做实时自然语言查询，和在 1000 行 demo 数据上做，技术挑战完全不同。这就是为什么 Inference 优化是一个独立的痛点。
