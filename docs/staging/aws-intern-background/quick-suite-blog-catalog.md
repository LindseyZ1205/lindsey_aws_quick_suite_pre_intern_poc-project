# Amazon Quick Suite — AWS Blog Catalog

> 整理自 AWS Business Intelligence Blog、AWS Machine Learning Blog、AWS News Blog。
> 最后更新：2026-05-05

---

## 一、核心公告 & 产品发布

- [Reimagine business intelligence: Amazon QuickSight evolves to Amazon Quick Suite](https://aws.amazon.com/blogs/business-intelligence/reimagine-business-intelligence-amazon-quicksight-evolves-to-amazon-quick-suite/) — 2025.10.09 官方宣布 QuickSight 演进为 Quick Suite，引入 Quick Research / Quick Flows / Quick Automate / Quick Index 四大新能力，Quick Sight（原 QuickSight BI 功能）保留为子组件。文中详细说明了定价变化（Author Pro 从 $50 降到 $40）、合规认证继承、以及分阶段上线计划。

- [Top announcements of the What's Next with AWS, 2026](https://aws.amazon.com/blogs/aws/top-announcements-of-the-whats-next-with-aws-2026/) — 2026.04.28 大会公告，Amazon Quick 推出桌面端 app（Preview）、新 Free/Plus 定价（无需 AWS 账户即可注册）、以及可视化资产生成能力。原生集成扩展到 Google Workspace、Zoom、Airtable、Dropbox、Microsoft Teams。

- [Introducing Dataset Q&A: Expanding natural language querying for structured datasets in Amazon Quick](https://aws.amazon.com/blogs/machine-learning/introducing-dataset-qa-expanding-natural-language-querying-for-structured-datasets-in-amazon-quick/) — 2026.05 最新发布，允许用户用自然语言直接查询完整 dataset（非 dashboard 预配置），系统生成 SQL 并执行、展示 step-by-step reasoning。支持 RLS/CLS 安全控制，支持 Athena、Redshift、Aurora PostgreSQL、S3 Tables 数据源。

---

## 二、技术实战 — 架构 & 后端集成

- [Enhance Amazon Quick Suite dashboards with on-demand data refresh](https://aws.amazon.com/blogs/business-intelligence/enhance-amazon-quick-suite-dashboards-with-on-demand-data-refresh/) — 用 API Gateway + Lambda 实现 Quick Suite dashboard 的按需 SPICE 数据刷新按钮，架构模式（Lambda → API Gateway → Quick Sight CreateIngestion API）和 Wilbur Design Doc 非常接近。文中包含完整的 solution architecture 图和 step-by-step 部署指南。

- [Building a serverless Amazon Quick Suite report delivery solution for non-Quick Sight users](https://aws.amazon.com/blogs/business-intelligence/building-a-serverless-amazon-quick-suite-report-delivery-solution-for-non-quick-sight-users/) — 用 Lambda + API Gateway + S3 构建 serverless 方案，将 Quick Sight pixel-perfect 报告（PDF/CSV/XLS）分发给非注册用户。使用 Snapshot API，包含提交、轮询状态、下载输出的完整 REST API 端点设计。

- [Create centralized monitoring for Amazon Quick Suite administration](https://aws.amazon.com/blogs/business-intelligence/create-centralized-monitoring-for-amazon-quick-suite-administration/) — 用 CloudTrail + CloudWatch + Glue + Athena + Lake Formation 搭建 Quick Suite 环境的统一监控 dashboard，覆盖 usage patterns、cost analysis、asset lineage、permissions、performance metrics。还配置了 chat agent 支持自然语言运维查询。

- [Automate governance of Amazon Quick Suite features using custom permissions](https://aws.amazon.com/blogs/business-intelligence/automate-governance-of-amazon-quick-suite-features-using-custom-permissions/) — 用 CloudTrail + EventBridge + Lambda 实现 Quick Suite 账户级别的 AI 功能自动开关。当检测到新 Quick Suite subscription 创建事件时，自动触发 Lambda 调用 Quick API 配置 custom permissions，适用于企业灰度发布 AI 能力。

- [Announcing embedded chat in Amazon Quick Suite](https://aws.amazon.com/blogs/business-intelligence/announcing-embedded-chat-in-amazon-quick-suite/) — 介绍 Quick Suite 嵌入式统一聊天功能，可一键将 agentic AI chat 嵌入第三方应用（CRM、内部 portal 等），支持 40+ 数据源。跨 structured data 和 unstructured knowledge 的统一对话，支持 MCP 自定义连接、可视化主题定制。

- [Build embedded analytics architectures using Amazon QuickSight](https://aws.amazon.com/blogs/business-intelligence/build-embedded-analytics-architectures-using-amazon-quicksight/) — Quick Sight 嵌入式分析的架构模式总览：API/SDK 集成、multi-tenant 部署、anomaly detection / forecasting / NLQ 等 ML 能力。适合理解 Quick Sight 作为 SaaS 嵌入组件的整体架构蓝图。

---

## 三、技术实战 — SPICE 引擎 & 数据管理

- [Automate SPICE dataset refreshes using Amazon Quick Sight APIs](https://aws.amazon.com/blogs/business-intelligence/automate-spice-dataset-refreshes-using-amazon-quick-sight-apis/) — 详解 SPICE 引擎的 refresh API：全量刷新、增量刷新、lookback window 配置、内部 checkpoint 机制，以及刷新过程中数据一致性保障。用 AWS CLI 和 SDK 实现自动化调度。

- [Best practices for Amazon QuickSight SPICE and direct query mode](https://aws.amazon.com/blogs/business-intelligence/best-practices-for-amazon-quicksight-spice-and-direct-query-mode/) — SPICE vs Direct Query 的选择决策框架：何时用 SPICE 做缓存（批量 ETL、固定更新频率）、何时用 direct query 做实时查询（数据量超 SPICE 配额、需要最新数据），以及 dataset parameters 性能优化技巧。

- [Optimize queries using dataset parameters in Amazon QuickSight](https://aws.amazon.com/blogs/business-intelligence/optimize-queries-using-dataset-parameters-in-amazon-quicksight/) — Dataset parameters 优化 dashboard 加载速度的技术细节：参数化 SQL 的 WHERE 子句传递、multi-value parameter 支持、跨 analysis 的 dataset 复用，以及 dynamic defaults 配置。

- [Manage your Amazon QuickSight datasets more efficiently with the new user interface](https://aws.amazon.com/blogs/business-intelligence/manage-your-amazon-quicksight-datasets-more-efficiently-with-the-new-user-interface/) — 新版 dataset 管理 UI：Summary（SPICE/Direct Query 模式、size）、Refresh（状态、调度）、Permissions（RLS/CLS 配置）、Usage（关联 dashboard/analysis 追踪）四个 tab 的功能说明。

---

## 四、技术实战 — Dashboard & 分析能力

- [Build conditional analytics in Amazon Quick Suite using advanced filtering](https://aws.amazon.com/blogs/business-intelligence/build-conditional-analytics-in-amazon-quick-suite-using-advanced-filtering/) — 高级 filtering 实战：组合 filters + calculated fields 实现 AND 逻辑（交集分析）、条件控制 visual 显示、参数化跨 dashboard 导航、以及 chat agent 自定义指令集成。包含 Olympic Games 数据集的完整示例。

- [Simplify BI identity management with Amazon Quick Suite and AWS IAM Identity Center](https://aws.amazon.com/blogs/business-intelligence/simplify-business-intelligence-identity-management-with-amazon-quicksight-and-aws-iam-identity-center/) — Quick Suite + IAM Identity Center 的身份管理方案：SP-initiated / IdP-initiated SSO 流程、Okta 集成示例、role-based 权限分配（Admin/Author/Reader），2026.03 更新确认 Quick Suite 已成为 IAM Identity Center enabled application。

---

## 五、客户案例

- [How Tradeshift delivers value through Amazon Quick Suite and Amazon Q](https://aws.amazon.com/blogs/business-intelligence/how-tradeshift-delivers-value-to-buyers-and-sellers-through-amazon-quick-suite-and-amazon-q/) — 全球电子发票平台 Tradeshift 嵌入 Quick Suite：82% support ticket 减少、80% 成本节省、60% 客户采用率。AI chat agent 将内部分析报告准备时间从数周缩短到 4 天。

- [Transforming B2B intelligence: Tradeshift's journey with Amazon QuickSight and Amazon Q](https://aws.amazon.com/blogs/business-intelligence/transforming-b2b-intelligence-tradeshifts-journey-with-amazon-quicksight-and-amazon-q/) — Tradeshift 前序博文，讲 QuickSight + Amazon Q 嵌入的技术实现：处理 1M 到 100M+ 行数据、multi-tenant embedding、App Store 式 dashboard 分发。

- [Accelerating analytics and reducing costs: Maryland Benefits' implementation of Amazon Quick Sight](https://aws.amazon.com/blogs/business-intelligence/accelerating-analytics-and-reducing-costs-maryland-benefits-implementation-of-amazon-quick-sight/) — 美国马里兰州政府机构用 Quick Sight 替换 legacy BI，在报告效率、决策速度、成本优化方面取得显著改进。重点使用 Q topics 做自然语言查询，让非技术人员也能自助分析。

- [How Verisk enhances catastrophe modeling with embedded analytics using Amazon Quick Sight](https://aws.amazon.com/blogs/business-intelligence/how-verisk-enhances-catastrophe-modeling-with-embedded-analytics-using-amazon-quick-sight/) — 保险行业 SaaS 巨头 Verisk 在灾害建模平台嵌入 Quick Sight：exceedance probability curves、geographic loss mapping、multi-tenant 架构，session-based pricing 为客户节省 20-30% 成本，服务 2000+ 用户。

- [SISAMEX revamps inventory management with Amazon Quick Sight](https://aws.amazon.com/blogs/business-intelligence/category/analytics/) — 墨西哥制造企业 SISAMEX 用 Quick Sight 将 3 小时手动库存管理流程自动化为 1 分钟，实现实时分析和数据准确性提升。

- [Arcadia harnesses Amazon Quick Sight for healthcare analytics](https://aws.amazon.com/blogs/business-intelligence/category/analytics/amazon-quicksight/) — 医疗数据平台 Arcadia 在 SummitTM 健康数据平台中集成 Quick Sight，大幅提升医疗分析能力。

- [dLocal shapes product roadmap with AWS](https://aws.amazon.com/blogs/machine-learning/category/analytics/amazon-quicksight/) — 全球 fintech 公司 dLocal 与 AWS 团队紧密合作，参与 Quick Sight 产品路线图的定义，是 AWS customer obsession 的典型案例。

- [BMW Group makes Quick Sight dashboards discoverable as data products](https://aws.amazon.com/blogs/business-intelligence/category/post-types/customer-solutions/) — BMW 在 Cloud Data Hub 中将 Quick Sight dashboard 作为 data product 发布，一年内 Quick Sight 采用率增长 197.9%。

- [NFL IQ: AI agent on Next Gen Stats data powered by Amazon Quick](https://www.nfl.com/iq) — NFL 用 Amazon Quick 构建的实时 AI 分析平台，chat agent + interactive dashboard，服务 100K+ 球迷，是 Quick 作为面向消费者的 AI agent 的标志性案例。

---

## 六、re:Invent & 大会指南

- [Your complete guide to Amazon Quick Suite at AWS re:Invent 2025](https://aws.amazon.com/blogs/machine-learning/your-complete-guide-to-amazon-quick-suite-at-aws-reinvent-2025/) — re:Invent 2025 的 Quick Suite 完整 session 目录：嵌入式架构 chalk talk（BIZ323）、conversational AI deep dive（BIZ319）、customer stories、hands-on workshops。涵盖 L100 到 L300 各层次。

- [5 core features in Amazon Quick Suite — Swami Sivasubramanian](https://aws.amazon.com/blogs/aws/aws-weekly-roundup-kiro-cli-latest-features-aws-european-sovereign-cloud-ec2-x8i-instances-and-more-january-19-2026/) — AWS VP Agentic AI 亲自分享他如何在日常工作中使用 Quick Suite 的 5 个核心功能。在 AWS News Blog Weekly Roundup（2026.01.19）中被引用。

---

## 七、迁移 & 工具

- [Migrate from Power BI / Tableau to Amazon Quick via AWS Transform](https://aws.amazon.com/blogs/machine-learning/) — AWS Transform 新增 BI 迁移 agent（4 个 AI agent：Analyzer + Converter for Power BI and Tableau），chat-based 界面评估迁移就绪度，自动转换 datasets / calculated fields / visualizations / filters 为 Quick Sight 资产。

- [Amazon Nova Act automates QuickSight data story creation](https://aws.amazon.com/blogs/machine-learning/category/analytics/amazon-quicksight/) — 用 Amazon Nova Act 浏览器自动化能力自动生成 QuickSight data stories，减少手动创建 dashboard narrative 的时间。

---

## 八、最新产品动态（2026.04-05）

- **Generate Analysis**（2026.04）— Quick 新功能：用自然语言描述想要的 dashboard（如 "create a sales performance dashboard with revenue trends and regional comparisons"），自动生成 sheets、visuals、filters、calculated fields（YoY/MoM growth 等）。

- **BI Migration Agents on AWS Marketplace**（2026.05）— 嵌入 AWS Transform 的 4 个 BI 迁移 agent，支持 Power BI 和 Tableau dashboard 的批量自动化迁移到 Quick Sight，全程在客户 AWS 环境内运行，数据不出环境。

- **Filter Control Sort**（2026.04）— Quick Sight dashboard 中 filter control values 现在支持自定义排序。

- **Desktop App Preview**（2026.04）— Amazon Quick 桌面端应用，连接本地文件、日历、通讯工具，无需浏览器。

- **Free & Plus Pricing Plans**（2026.04）— 无需 AWS 账户，用 Google/Apple/GitHub/Amazon 凭据即可注册使用 Amazon Quick。

---

## 九、LinkedIn Posts from Principal Solutions Architect（团队动态）

- **AWS Transform BI Migration** — 4 AI agents 将 Power BI / Tableau dashboards 迁移到 Amazon Quick，"you're not migrating dashboards, you're upgrading them"。Dashboard 到达 Quick 后自动获得 NLQ、automated insights、action triggers 能力。

- **NFL IQ Live Demo** — Principal SA 分享 NFL IQ 构建过程：AI agent 基于 Next Gen Stats 数据推理，服务 100K+ 用户零 downtime。Draft prospects、historical comps、cap implications 全部支持自然语言交互。

- **What's Next with AWS 2026 预告** — Matt Garman (CEO)、Julia White (CMO)、Colleen Aubrey (SVP Applied AI)、Jigar Thakkar (VP Quick) + OpenAI leadership 同台，首次展示新 agentic solutions。
