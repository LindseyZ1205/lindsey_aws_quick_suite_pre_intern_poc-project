# AWS Quick Suite Intern 学习路线 V2

> **核心原则（来自 Mentor 反馈）：谋定而后动。先搞清楚 WHY，再做 HOW。**

---

## Step 0：建立大背景文档（Context Document）✅ 已完成

**Output：** `context_document.md` — 包含个人背景、实习信息、Quick Suite 产品概述、目标、短板、Mentor 角色、已有资源。

**口语记忆句：** "Before you start doing, write down WHY you're doing it — that's your context document."

---

## Step 1：搭建 Claude Project 并写 System Prompt

**为什么需要这一步：** 你后续所有的学习和研究都会大量使用 AI。如果每次对话都从零开始解释背景，效率会差 4-10 倍（Mentor 原话）。一个配好 system prompt 的 Claude Project 就是你的"专属顾问"。

**Input：**
- Step 0 产出的 `context_document.md`

**Output：** 一个 Claude Project，包含：
- System prompt：让 AI 扮演 "AWS Quick Suite 团队的 Level 7 Principal Architect"，了解你的 intern 背景和目标
- 把 `context_document.md` 作为 Project Knowledge 上传

**口语记忆句：** "Set up your Claude Project with a system prompt — it's like briefing a senior architect before asking them questions."

---

## Step 2：收集并加载权威信息源（Authoritative Sources）

**为什么需要这一步：** AI 的知识可能过时或有错误，但 AWS 官方文档是 **single source of truth**。Quick Suite 是新产品（从 QuickSight rebrand 而来），AI 的训练数据很可能还没覆盖这个变化。先把权威资料收集好、加载到 Project 里，后续所有学习都基于高质量信息。

**Input：**
- 让 Claude 列出 Quick Suite 的权威信息源清单

**要收集的信息源类型：**
- AWS 官方文档：Quick Suite User Guide, Quick Sight Developer Guide, API Reference
- AWS 博客：关于 Quick Suite / QuickSight 的 What's New, Architecture Blog
- AWS re:Invent 相关 session 资料
- Quick Suite 各子产品（Quick Flows, Quick Automate, Quick Index, Quick Research）的文档
- 竞品分析资料（Tableau, Power BI, Looker, Databricks 等）

**Output：**
- 一份信息源清单文档（`sources.md`），列出所有链接
- 把能下载的博客和文档转成 Markdown（HTML → Markdown），上传到 Claude Project 作为 Knowledge

**口语记忆句：** "Gather your authoritative sources first — AWS docs are your single source of truth, especially for a newly rebranded product like Quick Suite."

---

## Step 3：名词扫盲 + 产品认知（Concept Ramp-up）

**为什么需要这一步：** 你对 Quick Suite 完全一无所知，需要快速建立 **mental model**。Quick Suite 不是单一产品，它是五个子产品的集合，你要搞清楚每个子产品是什么、解决什么问题、它们之间怎么协作。

**Input：**
- Step 2 加载好的权威信息源
- Claude Project（已有背景和 system prompt）

**要搞清楚的核心问题：**
- Quick Suite 整体是什么？跟原来的 QuickSight 是什么关系？
- 五个子产品（Quick Sight, Quick Flows, Quick Automate, Quick Index, Quick Research）各自解决什么问题？
- Custom Agents 和 Apps in Quick 是什么？
- Quick Suite 在 AWS 生态中的位置：跟 Bedrock, S3, Athena, Lambda, DynamoDB 等服务的关系
- 什么是 SPICE 引擎？什么是 embedded analytics？
- Quick Suite 的用户是谁？（Reader, Author, Admin 三种角色）
- Mentor 说的"AI 的流量的底层"和"产品化基础建设"具体指什么？

**Output：** 一份概念笔记文档（`concepts.md`），每个概念用三层结构记录：
1. 它是什么（一句话定义）
2. 解决什么问题 / 不用它会怎样
3. 跟我 intern 工作的关系

**口语记忆句：** "Ramp up on concepts by asking WHY each thing exists, not just WHAT it is — that's the difference between know-what and know-why."

---

## Step 4：横向对比，理解产品定位（Competitive Analysis）

**为什么需要这一步：** 通过和竞品对比，理解 Quick Suite 的 **differentiator**（差异化优势）。Quick Suite 的特殊之处在于它不只是 BI，还有 workflow automation、AI agents、app building 的能力——这个定位跟传统 BI 工具差异巨大。

**Input：**
- Step 3 的概念笔记
- 权威信息源中的竞品分析资料

**对比维度：**
- 产品范围：Quick Suite（5 个子产品的平台）vs Tableau / Power BI（主要是 BI）
- 架构差异：serverless vs traditional deployment
- AI 能力：Custom Agents, Quick Research vs 竞品的 AI 功能
- Workflow automation：Quick Flows / Automate vs 竞品（大多没有）
- AWS 生态集成深度
- 定价模式

**Output：** 一份对比分析文档（`competitive_analysis.md`），包含：
1. 对比表格
2. Quick Suite 的核心差异化优势（3-5 个 bullet points）
3. Quick Suite 的已知不足 / 改进空间

**口语记忆句：** "Compare Quick Suite to Tableau and Power BI — Quick Suite is not just BI, it's an AI infrastructure platform, and that difference matters."

---

## Step 5：搭建环境并实际体验（Hands-on Experience）

**为什么需要这一步：** Mentor 说得很清楚——"拉起一个环境, 开一个 connector, 跑一个 Quick Flow, 把这个产品搞清楚"。这不是看文档能替代的，你需要 **hands-on** 的直觉。

**Input：**
- AWS 账号（Free Tier 或 Trial）
- Step 3/4 积累的产品知识
- AWS 官方 Quick Suite Getting Started 文档

**要完成的操作：**
- 开通 Quick Suite
- 体验 Quick Sight：连接 data source → 创建 Dataset → SPICE import → 创建 Analysis → 发布 Dashboard
- 体验 Quick Flows：开一个 connector，跑一个 workflow
- 体验 Quick Research：用自然语言查询分析数据
- 体验 Apps in Quick：用自然语言生成一个简单的 web app
- 如果可以，体验 Custom Agents

**Output：**
- 一份操作记录文档（`hands_on_notes.md`），记录每一步的操作、遇到的问题、解决方法
- 截图存档（用于后续博客或 presentation）
- 对产品的直觉感受："好用的地方"和"不好用的地方"初步清单

**口语记忆句：** "Spin up a Quick Suite environment — reading docs is not a substitute for hands-on experience with connectors and flows."

---

## Step 6：深度使用，发现不足（Gap Analysis）

**为什么需要这一步：** 如果你入职前就已经深度使用过产品、发现了不足、并且有改进思路——这在 Design Doc review 的前 2-3 周会让团队对你刮目相看。

**Input：**
- Step 5 的实际体验
- Step 4 的竞品分析
- Wilbur Design Doc 作为参考（看前辈的 intern 项目如何发现和解决问题的）

**重点关注：**
- Quick Flows / Quick Automate 的 workflow 编排体验——有没有不顺畅的地方？
- Custom Agents 的配置体验——能不能改进？
- 各子产品之间的集成是否顺畅？
- API 设计、开发者体验、文档质量
- 跟竞品相比明显缺失的功能

**Output：**
- 一份 Gap Analysis 文档（`gap_analysis.md`），列出 3-5 个有价值的改进方向
- 每个改进方向包含：问题描述、影响范围、初步解决思路
- 这份文档后续可以直接成为你 Design Doc 的 Problem Statement 灵感来源

**口语记忆句：** "Use the product deeply enough to find what's broken — that's where your Design Doc ideas come from."

---

## Step 7：启动 Design Doc 初稿准备

**为什么需要这一步：** 参考 Wilbur 的 Design Doc 结构——Problem Statement, Scope, Architecture, Implementation, Testing, Milestones——你需要在入职前就对这种格式非常熟悉，并且有初步想法，入职后 2-3 周内就能和 manager 高质量地讨论。

**Input：**
- Step 6 的 Gap Analysis
- Wilbur Design Doc 作为格式参考
- 对 AWS 内部 Design Doc 标准的了解

**Output：**
- 一份 Design Doc 框架文档（`design_doc_draft.md`），包含：
  - 你对 Quick Suite 的理解总结
  - 2-3 个你认为值得做的项目方向（来自 Step 6）
  - 每个方向的初步 scope、deliverable、和 milestone 估算
- 注意：这是入职前的准备，不是最终版——最终的 project scope 要入职后和 manager 确认

**口语记忆句：** "Walk into Day 1 with a draft Design Doc — it shows you're not starting from zero, you're starting from ready."

---

## 时间线建议

| 阶段 | 步骤 | 预计时间 |
|------|------|----------|
| 入职前 | Step 0-2（背景 + 工具 + 信息源） | 1-2 天 |
| 入职前 | Step 3-4（概念 + 竞品） | 2-3 天 |
| 入职前 | Step 5-6（动手 + 发现问题） | 3-5 天 |
| 入职前 | Step 7（Design Doc 初稿） | 1-2 天 |
| **入职后第 1-3 周** | **和 Manager 讨论确定 Design Doc** | **2-3 周** |
| 入职后第 4-8 周 | 执行 Design Doc 中的任务 | 4-5 周 |
| 入职后第 9-12 周 | Presentation 准备和展示 | 3-4 周 |
