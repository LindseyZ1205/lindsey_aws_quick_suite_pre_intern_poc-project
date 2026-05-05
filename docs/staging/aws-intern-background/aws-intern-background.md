# Context Document: AWS Quick Suite Summer Intern 2026

> 本文档是所有后续学习、AI 对话、和项目规划的"大背景"。
> 任何 Claude Project 或 AI 工具在辅助我之前，都应该先读这份文档。

---

## 1. 我是谁（About Me）

**姓名：** Yingzi (Lindsey) Zhang
**学校：** Northeastern University（美国东北大学）
**专业：** Master of Science in Computer Science
**年级：** 研究生第二年，预计 2027 年 6 月毕业

### 技术背景

**编程语言：**
- **Python**：最熟悉的语言，syntax 和写代码方面掌握较好
- **Java / C / C++**：能看懂代码，但不能独立上手写
- **TypeScript / Node.js**：尚未接触，但 intern 团队可能使用这些技术

**技术认知：**
- 对 full stack 技术栈的名词和概念（前端框架、后端架构、数据库、CI/CD 等）有广泛的认知
- 了解各技术之间的区别和定位
- **但：** 停留在概念层面，缺少 hands-on 实践经验

**AWS 经验：**
- 听说过 EC2, S3, Lambda 等核心服务的概念
- 在课程中跟着教程操作过 AWS Console，但当时不理解自己在做什么
- 没有独立使用 AWS 服务的经验

**BI / 数据分析 / AI 基础设施经验：**
- 没有使用过任何 BI 工具
- 对 AI workflow automation 和 data orchestration 领域不了解

**项目经验：**
- 在学校写过简单的 OOD（Object-Oriented Design）项目，在 AI 辅助下完成
- 没有完整的实习或企业级项目经验
- 正在跟随 Mentor（Mac 老师）学习开源项目工程化实践，已完成 `lindsey_learn_open_source_101` 项目的脚手架搭建（CI, CodeCov, ReadTheDocs, PyPI 四个方面已跑通，但尚未完全理解每一行代码的 know-how）

---

## 2. 这次实习的基本信息（Internship Details）

| 项目 | 信息 |
|------|------|
| **公司** | Amazon Web Services (AWS) |
| **Title** | Software Dev Engineer Intern - Computer Science |
| **时间** | 2026.06.01 – 2026.08.21（约 12 周） |
| **团队** | Quick Suite（Amazon Quick 产品线） |
| **Manager** | Pankhuri Gupta, Senior Engineering Manager, Quick Suite |
| **工作地点** | New York City |

### 关于 Manager 的公开信息

Pankhuri Gupta 是 Quick Suite 团队的 Senior Engineering Manager，University of Michigan 毕业，在 AWS 有丰富的工程管理经验。这意味着她是一个有技术深度的管理者，review Design Doc 时会关注工程质量和架构合理性。

### 关于 Quick Suite 团队的已知信息

来自 Mentor（Mac 老师）的描述：
- Quick Suite 是偏底层的产品，是"亚马逊的 AI 的流量的底层"
- 不是新起来的组，产品是新产品，但组是"坚如磐石的业务核心组"
- 目前在做"产品化基础建设"
- 前辈反馈：AWS 目前主要语言是 TypeScript 和 Node.js

---

## 3. 关于 Amazon Quick Suite 产品（Product Overview）

### ⚠️ 重要澄清：Quick Suite ≠ QuickSight

Quick Suite（官方名称 Amazon Quick）是一个**综合性的 generative AI-powered 分析和 AI 平台**。QuickSight（现称 Quick Sight）只是 Quick Suite 的五个子产品之一。Quick Suite 的定位远比单纯的 BI 工具要大——它是 AI 基础设施。

原来的 Amazon QuickSight 已经 rebrand 为 Amazon Quick，从一个独立的 BI 服务扩展成了一个综合性的分析和 AI 平台。原有的 QuickSight 功能（dashboard、SPICE 分析、embedded analytics）全部保留，作为 Quick Sight 子组件继续运行，所有原有的 API、SDK 和集成不变。

### Quick Suite 的五大子产品

根据 AWS 官方文档（https://docs.aws.amazon.com/quick/latest/userguide/what-is.html）：

**1. Amazon Quick Sight（数据可视化和 BI）**
- 原来的 QuickSight 产品，现在是 Quick Suite 的一个子组件
- 功能：连接数据源、创建 interactive dashboard、SPICE 内存引擎分析、embedded analytics、ML insights（forecasting、anomaly detection）

**2. Amazon Quick Flows（智能工作流自动化）**
- Interactive workflow，结合 AI 处理和结构化自动化步骤
- 用于复杂的业务流程编排
- 通过 action connectors 与外部系统集成
- 这就是 Mentor 提到的"跑一个 Quick Flow"的东西

**3. Amazon Quick Automate（流程优化）**
- 针对常见业务流程和重复性任务的自动化工具
- 与 Quick Flows 互补，更侧重简化和标准化

**4. Amazon Quick Index（数据发现和编目）**
- 数据发现和分类服务
- 帮助用户在企业数据中找到需要的信息

**5. Amazon Quick Research（综合分析）**
- AI 驱动的深度研究能力
- 可以同时分析数百个文档、报告或数据集
- 用自然语言查询探索复杂数据关系

### Quick Suite 的额外能力

- **Custom Agents**：可以配置 AI agents，具备领域专家知识，通过对话接口自动化分析任务
- **Apps in Amazon Quick**：用自然语言描述需求，自动生成可工作的 web application，支持内置存储和 Quick Sight visual embedding
- **Extensions**：集成到浏览器、Slack、Microsoft Office 等现有工具中
- **Spaces & Folders**：协作工作空间，聚合数据、dashboard 和知识

### 产品定位

Quick Suite 的本质是：**把传统 BI 能力 + AI/GenAI 能力 + workflow automation + 应用构建，整合成一个统一平台**。它不只是看数据的工具，更是让企业用 AI 来分析、自动化、和协作的基础设施。这就是 Mentor 说的"AI 的流量的底层"——它是承载企业 AI 分析需求的底层平台。

### 关键技术特征

- **SPICE**：内存计算引擎，提供高性能分析
- **Serverless 架构**：完全托管，无需部署基础设施
- **25+ 第三方集成**：与外部应用连接
- **企业级安全**：granular permissions、row-level security、column-level security
- **支持数十万用户规模**的可扩展架构

---

## 4. 实习时间线和流程（Timeline & Process）

实习期间需要完成一个 Design Doc，这是 intern 的核心交付物。整个流程分三个阶段：

| 阶段 | 时间 | 内容 |
|------|------|------|
| **Phase 1: Design Doc** | 第 1-3 周（6.1 - 6.19） | 和 Manager/Mentor 讨论并确定 Design Doc 内容，定义 3 个月要做什么 |
| **Phase 2: Execution** | 第 4-8 周（6.22 - 7.24） | 按照 Design Doc 执行开发任务 |
| **Phase 3: Presentation** | 第 9-12 周（7.27 - 8.21） | 准备并发表最终 Presentation，展示 3 个月的成果 |

### 参考：Wilbur Design Doc（同组前辈的 intern 项目）

我手上有一份同组前辈（Wilbur 项目）的 Design Doc，包含：
- Problem Statement → Scope → Architecture → Implementation → API Design → Database → Deployment → Testing → Milestones
- 技术栈：Lambda + API Gateway + DynamoDB + Bedrock（AI 推荐）
- 项目内容：为视频模板系统（Elmer）构建一个后端管理服务，包含 CRUD 操作、模板验证、模板解析、和 AI 驱动的模板推荐
- 部署策略：Beta → Gamma → Prod，三个 region（us-east-1, eu-west-1, us-west-2），12 小时 bake-time
- 这个项目的架构和完成度是我的参考标杆

---

## 5. 我的目标（Goals）

### 最核心目标：拿到 Return Offer（Incline）

这是第一优先级。一切学习和准备都服务于这个目标。

### 第二目标：技术成长

- 从"概念了解"到"能独立上手"
- 实习结束后希望成为一个"独当一面的 full-time L4 级别的 AWS 工程师"水平

### 什么叫"拿到 Incline"？

根据 Mentor 的指导，拿 incline 不只是"完成任务"，而是：
1. **交付质量远超预期**：Mentor 的原话是"任务要求 100 分，做到 250 分以上"
2. **持续曝光**：不是最后一锤子买卖，而是通过 Blog, Tech Talk, KT（Knowledge Transfer）, Developer Experience 等渠道持续展示
3. **展现 Leadership Principles**：这是 Amazon 文化的核心评估标准

---

## 6. 我的短板（Current Gaps）

| 短板 | 具体表现 | 影响 |
|------|----------|------|
| **英语沟通** | 口语表达不够流利，技术讨论可能跟不上 | 影响 Design Doc review、daily standup、Presentation |
| **技术深度不够** | 概念知道很多但没上手写过项目 | 影响 Execution 阶段的开发速度 |
| **AWS 不了解** | 没有实际使用 AWS 服务的经验 | 影响理解团队的架构设计和代码 |
| **Quick Suite 领域空白** | 对 Quick Suite 的五个子产品及其架构完全陌生 | 影响对产品的理解和 Design Doc 的质量 |
| **没有企业级项目经验** | 不了解企业中的开发流程和协作模式 | 影响 Day 1 的融入速度 |

---

## 7. 我的 Mentor 和支持体系（Support System）

### Mac 老师（外部 Mentor）

- **角色**：AWS 架构师和数据分析师，实习前和实习期间持续辅导
- **能力**：会提前搭建项目脚手架（scaffold），帮我做到 500 分的完成度，我需要做的是"吃透并能讲出来"
- **辅导模式**：他做好项目 → 我按 15-20 个小步骤逐步跑通 → 理解 know-how → 能对外讲解

### Mac 老师对我影响最大的建议

1. **如何高效使用 AI**：不是直接问 how/what，而是先问 why。用框架思维提问，比如"如果不这么做，在企业合作场景下会导致什么后果？"这种反向提问比直接问"为什么要这么做"效果好得多。
2. **工程化思维 vs 玩具思维**：生产级别的项目和玩具项目的完成度差距巨大。通过 scaffold（脚手架）把"完成度"这种抽象的东西封装好，然后专注业务逻辑。这就是工程化跟"过家家做玩具"的核心区别。
3. **做到碾压级别**：不是做到"够用"，而是做到和 peers 不在一个维度。入职前就准备好 GitHub Demo、博客、甚至初版 Design Doc，让团队一开始就对你刮目相看。

---

## 8. 已有资源清单（Available Resources）

| 资源 | 状态 | 用途 |
|------|------|------|
| Wilbur Design Doc | ✅ 已有 | Design Doc 格式和内容的参考标杆 |
| Mentor 聊天记录 | ✅ 已有 | 理解 Mentor 的建议和思维方式 |
| `lindsey_learn_open_source_101` 项目 | ✅ 已搭建，CI/CodeCov/RTD/PyPI 已通 | 工程化实践的学习基础，需要深入理解 know-how |
| AWS Quick Suite 官方文档 | ✅ 链接已确认 | 权威信息源 |
| Quick Suite 环境 | ❌ 待搭建 | 需要拉起实际环境体验产品 |
| GitHub POC Repo | ❌ 待创建 | Mentor 计划帮助搭建 `quick_suite_orchestration_poc-project` |

### 已确认的官方文档链接

- Quick Suite（Amazon Quick）用户指南：https://docs.aws.amazon.com/quick/latest/userguide/what-is.html
- Quick Suite 工作原理：https://docs.aws.amazon.com/quicksuite/latest/userguide/how-quicksuite-works.html
- Quick Sight 开发者指南：https://docs.aws.amazon.com/quicksight/latest/developerguide/welcome.html

---

## 9. 如何使用本文档（How to Use This Document）

**给 AI（Claude Project）：** 在 system prompt 中引用本文档作为背景。所有对话都基于这个背景展开，AI 才能给出合适深度的回答。

**给自己：** 每完成一个学习步骤后，回来更新对应章节的状态。这是你的 single source of truth。

**给 Mentor：** 如果需要 Mac 老师 review 你的进度或给建议，直接把这份文档分享给他，他能一目了然。
