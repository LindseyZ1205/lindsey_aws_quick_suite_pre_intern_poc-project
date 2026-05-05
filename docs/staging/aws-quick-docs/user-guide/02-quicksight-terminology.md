# Amazon Quick 核心概念 - Amazon Quick concepts

> **原文链接：** https://docs.aws.amazon.com/quick/latest/userguide/quicksight-terminology.html
> **文档类型：** User Guide
> **最后更新：** 2026-05-05

## 这一章讲什么

这是 Quick 的术语表 / 概念速查页，定义了你在使用 Quick 时会反复遇到的核心术语。内容不多但很重要，是后续所有文档的基础词汇。

## 核心概念

### Data Preparation（数据准备）

在数据能被用来做分析之前，需要先"准备"一下。包括：
- **过滤数据** — 只保留你关心的部分
- **重命名字段** — 让列名更易读
- **修改数据类型** — 比如把字符串转成日期
- **添加计算字段** — 在现有字段基础上做运算（类似 Excel 的公式列）
- **写 SQL 查询** — 用 SQL 精确筛选和转换数据

Lindsey 可以这样理解：就像你在 Pandas 里做 `df.rename()`、`df.astype()`、`df[df['col'] > 10]` 这些操作，Quick 把这些步骤做成了可视化界面。

### SPICE（超快并行内存计算引擎）

**SPICE = Super-fast, Parallel, In-memory Calculation Engine**

Quick 的核心分析引擎。数据被导入 SPICE 后，存储在内存中，查询速度远快于每次都去源数据库跑 query。

关键点：
- 数据是"导入"到 SPICE 的，不是实时连接（也支持 Direct Query 模式，但那不经过 SPICE）
- 修改分析或更新可视化时不需要重新拉数据，因为数据已经在 SPICE 里了
- SPICE 有容量限制，按 GB 计费

（Mac 老师层面：SPICE 本质上是一个列式内存存储 + 计算引擎，类似 Apache Arrow / DuckDB 的定位，但是是 AWS 托管的。它不是通用的查询引擎，而是专门为 BI 可视化场景优化的。）

### Analysis（分析）

Analysis 是 Quick Sight 里创建数据可视化的**工作区**。一个 Analysis 里包含多个 visualization（图表），你可以在里面自由排列和定制。

类比：Analysis 就像 Jupyter Notebook 的一个 notebook 文件，里面可以有很多个 cell（图表）。

### Visualization / Visual（可视化 / 图表）

数据的图形化表示，包括图表、表格、图形等。

关键特性：
- **AutoGraph 模式** — 你选字段后，Quick 自动推荐最合适的图表类型（比如选了时间和数值，自动推荐折线图）
- 也可以手动选择图表类型
- 支持过滤器、配色、参数控件、自定义点击行为等增强功能

### Sheet（工作表）

一个 Sheet 是 Analysis 里的一"页"，显示一组 visualization 和 insight。可以理解为 dashboard 里的一个 tab 页面。一个 Analysis 可以有多个 Sheet，它们可以独立工作也可以联动。

### Dashboard（仪表板）

Dashboard 是 Analysis 的**发布版本**。区别：
- Analysis 是你的编辑工作区（只有 Author 能编辑）
- Dashboard 是发布后给其他人看的版本（Reader 看的就是 Dashboard）
- 你可以控制谁能看到 Dashboard 以及他们能做什么操作

类比：Analysis 是 Google Docs 的编辑模式，Dashboard 是发布后的只读链接。

### Index Capacity（索引容量）

Amazon Quick Index 用来索引你的文档和数据源的存储空间，按 MB 计量。这是 Quick Index（数据发现功能）的存储指标。

### Machine Learning Insights（机器学习洞察）

Quick 内置的 ML 功能，可以自动分析你的数据并生成"叙述性"的洞察。包括：
- **Forecasting（预测）** — 基于历史数据预测趋势
- **Anomaly Detection（异常检测）** — 发现数据中的异常点
- 也支持自定义的 insight，可以组合计算结果、叙述文本、颜色、图片和条件

### Plan Tier（计划层级）

Free 和 Plus 账户（quick.aws.com 注册的）的订阅层级，分 Free 和 Plus 两档。这个概念只适用于 Standalone 账户，不适用于 AWS Console 账户。

### Free and Plus Accounts（免费和增值账户）

通过 quick.aws.com 直接创建的账户（区别于通过 AWS Console 创建的账户）。特点：
- 用邮箱或社交登录，不需要 AWS 账户
- 有自己的应用内管理界面
- 大部分功能都有，但 **Quick Sight 和 Quick Automate 只有 AWS Console 账户才能用**

## 关键机制 / 工作原理

### 数据流动的完整链路

```
数据源 → Data Preparation（清洗转换）→ SPICE（内存存储）→ Analysis（编辑工作区）→ Dashboard（发布版）
                                          ↑                        ↓
                                    或 Direct Query         ML Insights（自动洞察）
```

1. 数据从各种来源（数据库、S3、SaaS 等）接入
2. 经过 Data Preparation 清洗和转换
3. 导入 SPICE 内存引擎（或用 Direct Query 直连）
4. 在 Analysis 工作区里创建各种 Visualization
5. 发布为 Dashboard 分享给团队
6. ML Insights 可以在任何环节自动生成洞察

### 两种账户体系的功能差异（再次强调）

这个概念页再次确认了：Quick Sight 和 Quick Automate 只有 AWS Console 账户（Professional/Enterprise）才有。Free/Plus 账户能用 AI Chat、Flows、Research 等功能，但看不到 BI dashboard。

## 实际用途 / 应用场景

这些概念会贯穿整个 Quick 使用过程。对 Lindsey 来说，最重要的几个概念是：
- **SPICE** — 你会经常听到"数据在不在 SPICE 里"，这决定了查询速度
- **Analysis vs Dashboard** — 编辑 vs 发布，两个角色看到的东西不一样
- **Data Preparation** — 真实数据永远不会直接就能用，这步必不可少

## 与其他 Quick Suite 子产品的关系

这个术语表主要围绕 Quick Sight（BI 可视化）的概念。Quick Flows、Quick Automate、Quick Index、Quick Research 在这里只是简单提及了 Index Capacity 和 Plan Tier 相关概念，各自的深入术语会在对应文档中展开。

## Mac 老师的补充解读

（待 Mac 老师在 Q&A 中补充）

## 待深入的问题

- SPICE 和 Direct Query 模式的选择策略？什么时候用 SPICE 什么时候直连？
- AutoGraph 推荐算法的准确度如何？实际使用中是否需要频繁手动调整图表类型？
- ML Insights 的预测和异常检测背后用的是什么模型？精度如何？
