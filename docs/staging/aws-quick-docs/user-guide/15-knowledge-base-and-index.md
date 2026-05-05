# Amazon Quick Knowledge Base 与 Index 全面梳理

> **原文链接：**
> - https://docs.aws.amazon.com/quick/latest/userguide/knowledge-base-integrations.html
> - https://docs.aws.amazon.com/quick/latest/userguide/data-access-integrations.html
> - https://docs.aws.amazon.com/quick/latest/userguide/qbiz-indexes-overview.html
> - https://docs.aws.amazon.com/quick/latest/userguide/qbiz-indexes-using.html
> - 及各数据源集成子页面
>
> **文档类型：** User Guide
> **最后更新：** 2026-05-05

---

## 这一章讲什么

Knowledge Base 和 Index 是 Quick 的"知识引擎"——把企业散落在 Confluence、SharePoint、Google Drive、S3 等各处的文档**索引起来**，让 Chat Agent、Space、Automate 都能用自然语言查询这些知识。本质上就是一个**托管的 RAG（Retrieval-Augmented Generation）系统**，用户不需要自己搭 embedding + 向量数据库 + 检索链路。

Quick Index 没有独立的产品文档——它底层复用了 **Amazon Q Business Index**，是同一套索引引擎。

---

## 核心概念——三层架构

### 给 Mac 的理解

```
                        ┌────────────────────────────────┐
                        │          Quick Index           │
                        │   （底层 = Q Business Index）   │
                        │                                │
                        │  ┌──────────┐  ┌──────────┐    │
                        │  │ KB: 政策  │  │ KB: 客户  │   │
                        │  │ 文档      │  │ 反馈      │   │
                        │  └─────┬────┘  └─────┬────┘    │
                        │        │             │         │
                        │   knowledge_base_id 过滤        │
                        │        │             │         │
                        │  ┌─────┴─────────────┴────┐    │
                        │  │   统一向量索引 + 语义搜索 │    │
                        │  └────────────────────────┘    │
                        └───────────────┬────────────────┘
                                        │
                        ┌───────────────┴────────────────┐
                        │     Data Access Integrations   │
                        │                                │
                        │  Google Drive│ Confluence│ S3  │
                        │  SharePoint  │ OneDrive  │ Web │
                        └────────────────────────────────┘
```

**三层关系：**

| 层 | 是什么 | 类比 |
|---|---|---|
| **Data Access Integration** | 认证 + 连接配置（指向外部数据源的"管道"） | Bedrock Knowledge Base 的 Data Source |
| **Knowledge Base** | 从一个 Integration 里选择性索引的内容子集 | Bedrock Knowledge Base 本身 |
| **Quick Index** | 所有 Knowledge Base 共享的底层索引引擎 | OpenSearch Serverless / Q Business Index |

**关键设计：一个 Integration 可以创建多个 Knowledge Base。**

例子：一个 Google Drive Integration 连接了你的企业 Drive，你可以从里面创建：
- KB1: "政策文档"——只索引 `/Policies/` 文件夹
- KB2: "客户反馈"——只索引 `/Customer Feedback/` 文件夹

两个 KB 共享同一个底层 Index，但通过 `knowledge_base_id` 隔离查询范围。

（Mac 层面：这就是 Bedrock Knowledge Base + OpenSearch Serverless 的托管版本。Quick 帮你做了 embedding → chunking → indexing → retrieval 整条链路，用户零代码。底层 Index 引擎就是 Q Business Index，和 Q Business 共享基础设施。）

### 给 Lindsey 的理解

想象你有一个超大的公司文件柜，文件散落在 Google Drive、Confluence、SharePoint 各处。

Knowledge Base 就是帮你做了三件事：
1. **连接**：告诉 Quick "我的文件在 Google Drive 的这个账号里"
2. **选择**：从这个账号里挑出你要的文件夹（不是全部都导入）
3. **索引**：把这些文件的内容"消化"成 AI 能快速检索的格式

之后，你在 Chat 里问"我们的退款政策是什么？"，AI 就能从你索引的文件里找到答案。

---

## Data Access Integration vs Action Connector——必须区分

这两个概念容易混淆，但设计目的完全不同：

| 维度 | Data Access Integration | Action Connector |
|---|---|---|
| **目的** | 把数据**读进来**建索引 | 对外部系统**执行操作** |
| **方向** | 外部 → Quick（单向读取） | Quick → 外部（双向操作） |
| **产出** | Knowledge Base（索引） | Agent 可用的 Tool（Action） |
| **能否直接用** | **不能**——必须先创建 KB 才有用 | 能——Agent 直接调用 |
| **类比** | ETL 的 Extract + Load | API 调用 |
| **VPC 支持** | **不支持**——数据源必须公网可达 | 支持 VPC |

**重要：Data Access Integration 本身不能被 Agent 直接使用。** 它只是一个"连接配置"，必须在上面创建 Knowledge Base，KB 才是 Agent 的知识源。

---

## 支持的数据源

### Data Access Integration（用于建 Knowledge Base）

| 数据源 | 认证方式 | 索引内容 |
|---|---|---|
| **Amazon S3** | AWS 凭证 | 文档和文件 |
| **Atlassian Confluence** | OAuth 2.0 / Service Auth | Pages、Blog Posts、Attachments |
| **Google Drive** | OAuth 2.0（User-managed / Admin-managed） | 所有常见文件 + Google Docs/Sheets/Slides |
| **Microsoft OneDrive** | OAuth 2.0 / Service Auth | OneDrive for Business 内容 |
| **Microsoft SharePoint** | OAuth 2.0 / Service Auth（证书认证） | 文档库、Sites、Lists、Pages |
| **Web Crawler** | Basic Auth / Form/SAML Auth / 无认证 | 网页内容 |

### Amazon Q Business Index（额外的索引来源）

如果你的企业已经在用 Amazon Q Business，并且已经建好了 Index，可以**直接复用**——不需要重新导入数据。

Q Business Index 接入后在 Quick 里等同于一个 Knowledge Base，可以用在 Space、Agent、Automate 里。

（Mac 层面：这意味着如果企业已经投资了 Q Business 的 RAG 基础设施，Quick 可以零成本复用。这是 AWS 生态内的整合优势，其他竞品做不到。）

---

## 认证方式——User-managed vs Admin-managed

大部分数据源都支持两种认证模式：

| 模式 | 谁来操作 | 权限范围 | ACL 支持 |
|---|---|---|---|
| **User-managed** | 用户自己 OAuth 登录授权 | 该用户能看到的内容 | **不支持** document-level ACL |
| **Admin-managed (Service Credentials)** | 管理员配置 Service Account | 组织级访问 | **支持** document-level ACL |

### Document-level ACL（文档级权限控制）

这是企业场景下的关键能力：

- **没有 ACL**：所有有权访问这个 Knowledge Base 的用户，能查到 KB 里**所有文档**的内容
- **有 ACL**：Quick 会同步源系统（Confluence/SharePoint/Google Drive）的权限，查询时**实时验证**用户对每篇文档的访问权限

（Mac 层面：这就是 RAG 系统里最头疼的权限问题。自建 RAG 要自己实现 per-document ACL 非常痛苦——embedding 里没有权限信息，得在检索后过滤。Quick 把这个做成了内置能力，还和源系统实时同步。对大企业来说这是真正有价值的差异化。）

**ACL 配置要点（Confluence 为例）：**
- 需要 Atlassian Admin 凭证（API Key + Organization ID + Directory ID）
- 必须在创建 KB 时就启用，**创建后不能改**
- 启用后，用户首次查询时需要登录 Confluence 做权限验证

---

## Knowledge Base 创建流程

### 通用步骤

```
1. 设置 Data Access Integration
   │  连接外部数据源，配置认证
   ▼
2. 选择内容（Content Selection）
   │  通过 file picker / URL / 文件夹 选择要索引的内容
   ▼
3. 配置索引选项
   │  文件大小限制、多媒体处理、ACL 设置
   ▼
4. 设置同步频率（Sync Schedule）
   │  默认每天同步，可自定义
   ▼
5. 创建 → 开始索引
   │  状态从 Syncing → Available
   ▼
6. 使用
   在 Chat / Space / Agent / Automate 中查询
```

### 各数据源的内容选择方式

| 数据源 | 选择方式 | 粒度 |
|---|---|---|
| **Confluence** | 粘贴 Space URL / Page URL / Blog URL | Space 级别或单个 Page 级别 |
| **SharePoint** | 选择 Sites / Document Libraries | Site 级别 |
| **Google Drive** | File Picker 选择文件夹和文件 | 文件夹 / 文件级别 |
| **OneDrive** | File Picker 选择 | 文件夹 / 文件级别 |
| **S3** | 指定 Bucket / Prefix | Prefix 级别 |
| **Web Crawler** | 指定 URL + 爬取规则 | URL 级别 |

**Confluence 特别注意：**
- URL 以 `/overview` 结尾会被视为**单个 Page**，不是整个 Space
- 要索引整个 Space，用 `https://company.atlassian.net/wiki/spaces/space-key`（不要加 `/overview`）
- 支持 Pages、Blog Posts 和 Attachments

（回答之前 Mac 关于"Confluence 几千篇能不能筛选"的问题：可以。通过 Space URL 索引整个 Space，或通过单独的 Page URL 精选内容。但不支持按 label / page property 等维度过滤——粒度是 Space 或 Page 级别。）

---

## 文件大小和内容限制

| 内容类型 | 大小限制 | 备注 |
|---|---|---|
| **标准文档**（PDF、Word、TXT 等） | 500 MB | 提取的文本超过 30 MB 则不索引 |
| **视频**（.mp4、.mov、.m4v） | 10 GB | 每 GB 存储最多 10 个视频 |
| **音频**（.mp3、.wav、.m4a、.flac、.ogg） | 2 GB | — |
| **图片** | — | 每文档 500 张，每 GB 存储 10K 张，每 Index 200 万张 |

**索引选项（可配置）：**
- Visual content in documents（文档内嵌图片和图表）
- Audio files（音频附件）
- Video files（视频附件）
- Maximum single file size（单文件大小上限）

---

## 同步机制

### 同步频率
- **默认：每天同步一次**
- 可自定义同步频率
- 支持实时同步（Real-time synchronization）

### 文档删除保护（Deletion Safeguard）
- 可以设置**最大删除比例阈值**
- 如果一次同步要删除的文档超过阈值，删除操作会被跳过
- 防止因网络问题、权限变更、源系统故障导致的**误删索引**

（Mac 层面：这个 safeguard 设计很实用。生产环境下 Confluence 临时挂了，sync job 发现"所有文档都没了"，如果没有这个保护就会把索引清空。这类 edge case 在自建 RAG 系统里很容易被忽略。）

---

## 权限模型——四层访问控制

```
┌──────────────────────────────────────────┐
│  Layer 1: Source-level Permissions       │
│  用户在源系统（Confluence/Drive 等）的权限   │
├──────────────────────────────────────────┤
│  Layer 2: Integration-level Permissions  │
│  谁能访问这个 Data Access Integration      │
├──────────────────────────────────────────┤
│  Layer 3: Knowledge Base Permissions     │
│  谁能访问这个 Knowledge Base               │
├──────────────────────────────────────────┤
│  Layer 4: Document-level ACL (可选)       │
│  每篇文档的源系统权限实时验证                 │
└──────────────────────────────────────────┘
```

- Layer 1-3 是**粗粒度**控制（有/没有访问权）
- Layer 4 是**细粒度**控制（精确到每篇文档），需要 Admin-managed 认证才能启用

---

## Knowledge Base 的使用方式

创建好的 KB 可以在 Quick 的多个产品中使用：

| 使用场景 | 说明 |
|---|---|
| **Chat** | 默认使用你有权限的所有 KB；也可以在 Data Picker 里选择单个 KB 聊天 |
| **Space** | 把 KB 添加到 Space，Space 内成员都能查询 |
| **Custom Agent** | 在 Agent 配置里 Link Knowledge Base，Agent 回答时从 KB 检索 |
| **Automate** | 在 Automation 步骤里使用 KB 查询 |
| **Output Cards** | Space 里的 Output Card 可以展示 KB 查询结果 |

---

## Quick Index = Q Business Index

Quick Index 不是一个独立的产品，而是底层索引引擎的名字。

**关键事实：**
- Quick Index 底层就是 **Amazon Q Business Index**
- 如果你已经有 Q Business 的 Index，可以直接接入 Quick 使用，**不需要重新索引**
- 接入后，Q Business Index 在 Quick 里等同于一个 Knowledge Base
- 权限和安全控制保持一致

**Q Business Index 在 Quick 里的使用方式：**
- 添加到 Space → 成员可查询
- 添加到 Custom Agent → Agent 可检索
- 添加到 Automate → 自动化流程可查询
- 在 Chat 里直接查询

（Mac 层面：这说明 Quick 的 Index 不是从零开始做的，而是复用了 Q Business 已有的基础设施。好处是如果企业已经用了 Q Business，迁移成本为零。坏处是 Quick Index 的能力天花板就是 Q Business Index 的能力天花板——不能自定义 embedding 模型、不能调 chunking 策略、不能选向量数据库。对于需要极致控制 RAG pipeline 的场景，Bedrock Knowledge Base + OpenSearch 仍然是更好的选择。）

---

## 和自建 RAG 的对比——Mac 的视角

| 维度 | Quick Knowledge Base | 自建 RAG（Bedrock KB + OpenSearch） |
|---|---|---|
| **搭建成本** | 几分钟，零代码 | 几天到几周，需要写代码 |
| **Embedding 模型** | 不可选（Quick 内置） | 可选（Titan、Cohere 等） |
| **Chunking 策略** | 不可配（Quick 自动） | 可配（Fixed、Semantic、Hierarchical） |
| **向量数据库** | 不可选（Q Business Index） | 可选（OpenSearch、Pinecone、Aurora） |
| **文档级 ACL** | **内置支持**，和源系统同步 | **需要自建**，非常痛苦 |
| **同步** | 内置定时同步 + 删除保护 | 需要自建 sync pipeline |
| **多数据源** | 6 种内置 + Q Business Index | 需要自建 connector |
| **适合谁** | 要快速上线的团队 / 非技术团队 | 需要极致控制 RAG 质量的技术团队 |

**结论：Quick KB 的价值不是"技术更好"，而是"更快、更省事、权限更完善"。** 如果你的 RAG 需求是"让 500 个业务人员能安全地查公司文档"，Quick KB 比自建 RAG 省 10 倍人力。如果你的需求是"精调 embedding + chunking 以达到最优检索质量"，那还是得自建。

---

## 与其他 Quick Suite 子产品的关系

```
Quick Chat ──── 查询 KB，回答用户问题
Quick Sight ─── 数据可视化（和 KB 是不同的数据路径，Sight 走 SPICE/Direct Query）
Quick Flows ─── Flow 步骤可以查询 KB
Quick Automate ─ Automation 步骤可以查询 KB
Quick Research ─ Research 可以用 KB 作为数据源
Quick Apps ──── App 可以嵌入 KB 查询能力
```

**KB 是 Quick 生态的"知识底座"**——几乎所有子产品都能用它。

---

## Mac 老师的补充解读

（待 Mac 老师在 Q&A 中补充）

## 待深入的问题

- Quick Index 的 embedding 模型是什么？能不能换？（大概率不能，因为是 Q Business 内置的）
- Chunking 策略是什么？对于长文档（100+ 页 PDF）的检索质量如何？
- Index 存储超额费用 $5/GB/月——1000 篇 Confluence 文档大约多少 GB？
- Real-time synchronization 具体的延迟是多少？改了一个 Confluence 页面，多久能在 Chat 里查到？
- Web Crawler 的爬取深度和频率限制？能爬需要登录的内部系统吗？（支持 Form/SAML Auth，应该可以）
- Document-level ACL 的性能影响——每次查询都要实时验证权限，延迟会增加多少？
- 视频和音频索引的底层是什么？是 Transcribe 转文字后索引，还是多模态 embedding？
