# POC Design: Permission-Aware Semantic Cache for Enterprise AI Inference

> **前置阅读**：本文档的项目背景、痛点分析、方向选择理由，详见
> [`reverse-engineer-pain-points-and-poc-options.md`](./reverse-engineer-pain-points-and-poc-options.md)。
> 该文档解释了为什么从 5 个痛点中选定"痛点 1（Permission-Aware Inference）+ 痛点 4（Inference Cost Optimization）"，
> 以及为什么用 Tradeshift 的业务场景作为背景数据集。本文档在此基础上进入具体设计。

---

## 1. Problem Statement（问题陈述）

### 1.1 没有解决时是什么状态

在企业级 AI 分析平台（如 Amazon Quick Suite）中，当多个用户通过自然语言向 AI 提问时，系统面临一个三难困境：

**困境 1：每次都调用 LLM = 成本爆炸**

```
用户 A 09:01 问: "What's my outstanding balance?"
  → 数据检索 → Context 构建 → LLM 推理 → 回答 (耗时 3s, 成本 $0.03)

用户 B 09:02 问: "Show me unpaid invoices"
  → 数据检索 → Context 构建 → LLM 推理 → 回答 (耗时 3s, 成本 $0.03)

用户 C 09:03 问: "How much do I still owe?"
  → 数据检索 → Context 构建 → LLM 推理 → 回答 (耗时 3s, 成本 $0.03)
```

这三个问题语义相同，但因为表述不同，传统缓存（精确字符串匹配）无法识别它们是同一个意图。每次都浪费一次 LLM 调用。

在 Tradeshift 的规模（数千买家、每天重复查询余额/付款状态）下，这意味着每天数万次不必要的 LLM 调用。

**困境 2：用通用语义缓存 = 权限泄露**

如果我们只做"语义相似就命中缓存"：

```
买家 TechStart (tenant_id=techstart) 09:01 问: "What's my outstanding balance?"
  → 查询 techstart 的数据 → 回答 "$15,000" → 写入缓存

买家 GlobalMfg (tenant_id=globalmfg) 09:02 问: "What's my outstanding balance?"
  → 语义匹配命中缓存 → 返回 "$15,000" ← ❌ 这是 TechStart 的数据！
```

在 multi-tenant 企业场景中，这是一个 **数据安全事故**。

**困境 3：按 UserID 隔离缓存 = 命中率归零**

如果缓存 key 包含 UserID（每个用户独立缓存空间）：

```
TechStart 的张三问: "What's my outstanding balance?" → 缓存 (key: 张三+query)
TechStart 的李四问: "What's my outstanding balance?" → MISS（key 不同）
TechStart 的王五问: "Show unpaid invoices"          → MISS（key 不同）
```

张三和李四属于同一个 tenant，看到的数据完全一样，本应共享缓存。但按 UserID 隔离导致他们无法互相命中。缓存几乎没用。

### 1.2 解决后的目标状态

```
TechStart 的张三 09:01 问: "What's my outstanding balance?"
  → permission_hash = hash(tenant_id=techstart, role=buyer)
  → Cache MISS → LLM 推理 → 回答 "$15,000" → 缓存 (key: 语义+permission_hash)

TechStart 的李四 09:02 问: "Show unpaid invoices"
  → permission_hash = hash(tenant_id=techstart, role=buyer)  ← 和张三相同！
  → 语义相似 + permission_hash 匹配 → CACHE HIT → 返回 "$15,000" ✓ 正确且快速

GlobalMfg 的 Bob 09:03 问: "What's my outstanding balance?"
  → permission_hash = hash(tenant_id=globalmfg, role=buyer)  ← 和张三不同
  → 语义相似但 permission_hash 不匹配 → CACHE MISS → LLM 推理 → 回答 "$8,200"
```

**目标指标：**

| 指标 | 目标值 | 含义 |
|------|--------|------|
| Cache Hit Rate | >40% | 每 10 个请求中有 4 个不需要调用 LLM |
| Permission Violation | 0% | 绝不把 A 的数据返回给 B |
| P50 Latency (hit) | <100ms | 缓存命中时比 LLM 快 20-50 倍 |
| P50 Latency (miss) | <5s | 缓存未命中时不比原来慢 |
| Cost Reduction | 30-50% | 按请求量加权的平均成本降低 |

---

## 2. 模拟场景设计：Tradeshift-Like 电子发票平台

### 2.1 为什么选 Tradeshift 场景

参考博客：[How Tradeshift delivers value through Amazon Quick Suite and Amazon Q](https://aws.amazon.com/blogs/business-intelligence/how-tradeshift-delivers-value-to-buyers-and-sellers-through-amazon-quick-suite-and-amazon-q/)

Tradeshift 博客展示了：
- Multi-tenant 嵌入式分析（买家/卖家各有独立 dashboard）
- 1M 到 100M+ 行交易数据
- AI chat agent 用于查询分析
- 82% support ticket 减少、80% 成本节省

**但博客没有解决的问题是**：当多个 tenant 的用户问语义相同的问题时，推理层如何既利用缓存降低成本，又保证权限隔离。这就是本 POC 要填补的 gap。

### 2.2 数据模型（Synthetic Data Schema）

我们模拟一个简化版的 Tradeshift 数据模型：

```sql
-- 租户表：买家和卖家
CREATE TABLE tenants (
    tenant_id       VARCHAR PRIMARY KEY,   -- e.g., 'techstart', 'globalmfg', 'acme_seller'
    tenant_name     VARCHAR NOT NULL,
    tenant_type     VARCHAR NOT NULL,       -- 'buyer' | 'seller' | 'platform'
    created_at      TIMESTAMP
);

-- 用户表：每个租户下的用户
CREATE TABLE users (
    user_id         VARCHAR PRIMARY KEY,   -- e.g., 'user_zhang_san'
    tenant_id       VARCHAR NOT NULL REFERENCES tenants(tenant_id),
    user_name       VARCHAR NOT NULL,
    role            VARCHAR NOT NULL,       -- 'viewer' | 'analyst' | 'admin'
    created_at      TIMESTAMP
);

-- 发票表：核心业务数据
CREATE TABLE invoices (
    invoice_id      VARCHAR PRIMARY KEY,
    seller_tenant_id VARCHAR NOT NULL REFERENCES tenants(tenant_id),
    buyer_tenant_id  VARCHAR NOT NULL REFERENCES tenants(tenant_id),
    invoice_number  VARCHAR NOT NULL,
    amount          DECIMAL(12,2) NOT NULL,
    currency        VARCHAR(3) DEFAULT 'USD',
    status          VARCHAR NOT NULL,       -- 'pending' | 'paid' | 'overdue' | 'disputed'
    issued_date     DATE NOT NULL,
    due_date        DATE NOT NULL,
    paid_date       DATE,
    category        VARCHAR,                -- 'materials' | 'services' | 'logistics'
    description     TEXT
);

-- 付款表
CREATE TABLE payments (
    payment_id      VARCHAR PRIMARY KEY,
    invoice_id      VARCHAR NOT NULL REFERENCES invoices(invoice_id),
    buyer_tenant_id VARCHAR NOT NULL,
    amount          DECIMAL(12,2) NOT NULL,
    payment_date    DATE NOT NULL,
    payment_method  VARCHAR                 -- 'wire' | 'ach' | 'card'
);
```

### 2.3 权限模型（Row-Level Security Rules）

```yaml
# 权限规则定义
permission_rules:
  buyer:
    # 买家只能看自己作为 buyer 的发票和付款
    invoices: "buyer_tenant_id = '{tenant_id}'"
    payments: "buyer_tenant_id = '{tenant_id}'"

  seller:
    # 卖家可以看所有以自己为 seller 的发票（跨多个买家）
    invoices: "seller_tenant_id = '{tenant_id}'"
    payments: "invoice_id IN (SELECT invoice_id FROM invoices WHERE seller_tenant_id = '{tenant_id}')"

  platform_admin:
    # 平台管理员可以看所有数据
    invoices: "1=1"  # no filter
    payments: "1=1"
```

**Permission Hash 的计算逻辑**：

```python
import hashlib
import json

def compute_permission_hash(user_id: str, permission_profile: dict) -> str:
    """
    计算用户的 effective permission hash.

    关键设计：hash 基于 "effective data scope" 而不是 user_id.
    这样同一 tenant 下的不同用户可以共享缓存.

    Examples:
        - TechStart 的张三和李四 → 相同的 permission_hash (同 tenant, 同 role)
        - TechStart 的张三和 GlobalMfg 的 Bob → 不同的 permission_hash
        - Acme (seller) 的 admin → 独特的 permission_hash (能看跨买家数据)
    """
    # 只用 "影响数据范围" 的字段来计算 hash
    # 不包含 user_id —— 这是让同 tenant 用户共享缓存的关键
    scope_key = {
        "tenant_id": permission_profile["tenant_id"],
        "tenant_type": permission_profile["tenant_type"],
        "role": permission_profile["role"],
        # 如果有 Column-Level Security 排除列，也加进来
        "cls_exclusions": sorted(permission_profile.get("cls_exclusions", [])),
    }
    canonical = json.dumps(scope_key, sort_keys=True)
    return hashlib.sha256(canonical.encode()).hexdigest()[:16]
```

### 2.4 模拟查询工作负载（Query Workload Patterns）

基于 Tradeshift 博客描述的用户行为，设计以下查询模式：

```yaml
query_workload:
  # 高频重复查询（适合缓存）—— 占总查询量的 ~60%
  high_frequency:
    - pattern: "outstanding balance"
      variants:
        - "What's my outstanding balance?"
        - "Show me unpaid invoices"
        - "How much do I still owe?"
        - "Total amount due"
        - "List all pending payments"
      expected_cache_behavior: "同 tenant 内应命中缓存"

    - pattern: "payment status"
      variants:
        - "What's the status of my last payment?"
        - "Did my payment go through?"
        - "Show recent payment history"
        - "When was my last payment processed?"
      expected_cache_behavior: "同 tenant 内应命中缓存"

    - pattern: "monthly summary"
      variants:
        - "Show me this month's invoice summary"
        - "How many invoices did I receive this month?"
        - "Monthly spending breakdown"
      expected_cache_behavior: "同 tenant 内应命中缓存"

  # 中频查询（部分可缓存）—— 占总查询量的 ~25%
  medium_frequency:
    - pattern: "specific invoice lookup"
      variants:
        - "What's the status of invoice INV-2026-0042?"
        - "Show details for invoice number 0042"
      expected_cache_behavior: "同 tenant + 同 invoice_id 才命中"

    - pattern: "category analysis"
      variants:
        - "How much did I spend on materials this quarter?"
        - "Breakdown by category for Q1"
      expected_cache_behavior: "同 tenant + 同时间范围才命中"

  # 低频/唯一查询（不适合缓存）—— 占总查询量的 ~15%
  low_frequency:
    - pattern: "complex analysis"
      variants:
        - "Which suppliers have the best payment terms compared to industry average?"
        - "Predict my cash flow for next quarter based on current invoice pipeline"
      expected_cache_behavior: "几乎不命中，每次都走 LLM"
```

### 2.5 Synthetic Data 生成规格

```yaml
synthetic_data_spec:
  tenants:
    buyers: 20           # 20 个买家 tenant
    sellers: 5           # 5 个卖家 tenant
    platform_admins: 1   # 1 个平台管理员

  users:
    per_buyer_tenant: 3-5    # 每个买家有 3-5 个用户（测试同 tenant 缓存共享）
    per_seller_tenant: 2-3
    platform_admin_users: 2

  invoices:
    total: 10,000             # 10K 条发票记录
    date_range: "2025-01-01 to 2026-05-01"
    status_distribution:
      pending: 30%
      paid: 50%
      overdue: 15%
      disputed: 5%
    amount_range: "$100 - $500,000"

  payments:
    total: 6,000              # 对应 paid + partially paid 的发票

  query_simulation:
    total_queries: 5,000      # 模拟 5000 次查询
    time_window: "1 business day"
    distribution:
      high_frequency: 60%     # 3000 queries
      medium_frequency: 25%   # 1250 queries
      low_frequency: 15%      # 750 queries
```

---

## 3. 解决方案架构

### 3.1 整体架构图

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Client Layer                                     │
│  (模拟 Quick Suite Embedded Chat 的 API 调用)                                 │
│  POST /api/query  { "user_id": "...", "query": "..." }                       │
└─────────────────────────────┬───────────────────────────────────────────────┘
                              │ HTTPS
                              ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         API Gateway (REST)                                    │
│  - 认证：API Key / IAM Auth                                                  │
│  - 限流：throttle per tenant                                                 │
│  - 路由：POST /query → Lambda: QueryHandler                                  │
└─────────────────────────────┬───────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    Lambda: QueryHandler (核心编排逻辑)                         │
│                                                                              │
│  这是 Orchestration 层的核心，协调以下步骤：                                    │
│                                                                              │
│  ┌──────────┐   ┌──────────────┐   ┌──────────┐   ┌──────────────────┐     │
│  │ Step 1   │──▶│ Step 2       │──▶│ Step 3   │──▶│ Step 4           │     │
│  │ Resolve  │   │ Cache Lookup │   │ Filtered │   │ LLM Inference    │     │
│  │ Perms    │   │              │   │ Retrieval│   │ + Cache Writeback │     │
│  └──────────┘   └──────────────┘   └──────────┘   └──────────────────┘     │
│       │                │                 │                  │                 │
│       ▼                ▼                 ▼                  ▼                 │
│  ┌─────────┐    ┌───────────┐    ┌───────────┐    ┌──────────────────┐     │
│  │DynamoDB │    │OpenSearch │    │ RDS/       │    │ Bedrock          │     │
│  │Perms    │    │Serverless │    │ Athena     │    │ (Titan + Claude) │     │
│  │Table    │    │(向量索引) │    │ (数据查询) │    │                  │     │
│  └─────────┘    └───────────┘    └───────────┘    └──────────────────┘     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                    EventBridge + Lambda: CacheInvalidator                     │
│                                                                              │
│  监听数据更新事件 → 自动清除过期缓存条目                                        │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                    CloudWatch: Metrics & Dashboard                            │
│                                                                              │
│  cache_hit_rate | permission_violations | latency_p50 | cost_per_request     │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 3.2 各组件的 AWS 服务选型

| 组件 | AWS 服务 | 为什么选它 | 替代方案 |
|------|---------|-----------|---------|
| **API 入口** | API Gateway (REST) | 与 Wilbur Design Doc 一致；自带限流、认证 | AppSync (GraphQL) — 但 REST 更简单 |
| **编排逻辑** | Lambda (Python) | Serverless、按调用计费、团队已用 | ECS Fargate — 但 Lambda 对 POC 更合适 |
| **权限存储** | DynamoDB | 低延迟 key-value lookup；团队已用 | RDS — 但权限数据是简单 K-V 结构 |
| **向量索引（缓存）** | OpenSearch Serverless (vector engine) | AWS 原生向量搜索；支持 metadata filtering（permission_hash）| pgvector on Aurora — 也可以，但需要管理 DB instance |
| **Embedding 模型** | Bedrock: Amazon Titan Text Embeddings V2 | AWS 原生、低成本（$0.00002/1K tokens）、1024 维 | Cohere Embed — 性能更好但成本稍高 |
| **LLM 推理** | Bedrock: Claude Sonnet / Haiku | 团队已用 Bedrock；Haiku 做简单查询、Sonnet 做复杂分析 | Nova — AWS 自家模型，可能团队偏好 |
| **数据存储** | RDS PostgreSQL (Serverless v2) | SQL 查询支持；RLS 可以原生实现 | Athena + S3 — 更适合大规模但 POC 不需要 |
| **事件驱动** | EventBridge + Lambda | 与 automate-governance 博客中的架构模式一致 | SQS — 也行但 EventBridge 的 pattern matching 更灵活 |
| **监控** | CloudWatch Metrics + Dashboard | AWS 原生；自定义 metric 很简单 | Grafana — 更好看但 POC 不需要 |

### 3.3 Step 1: Permission Resolution（权限解析）详细设计

**触发时机**：每个请求进来的第一步

**DynamoDB 权限表设计**：

```
Table: PermissionProfiles
Partition Key: user_id (String)

Item 示例:
{
  "user_id": "user_zhang_san",
  "tenant_id": "techstart",
  "tenant_type": "buyer",
  "role": "analyst",
  "cls_exclusions": [],          // Column-Level: 被排除的列（空 = 全部可见）
  "rls_filters": {               // Row-Level: SQL WHERE 条件模板
    "invoices": "buyer_tenant_id = 'techstart'",
    "payments": "buyer_tenant_id = 'techstart'"
  },
  "permission_hash": "b7c2a1e9f3d04a12"   // 预计算的 hash（也可以实时算）
}
```

**为什么预计算 permission_hash**：
- 避免每次请求都重新计算（虽然计算很快，但 consistency 更重要）
- 当权限变更时，由管理端负责更新 hash
- 保证同一 tenant 下相同角色的用户得到相同的 hash

**Lambda 代码逻辑（伪代码）**：

```python
async def resolve_permissions(user_id: str) -> PermissionProfile:
    """
    从 DynamoDB 获取用户的权限配置.
    耗时预期: <10ms (DynamoDB single-item read)
    """
    response = dynamodb.get_item(
        TableName="PermissionProfiles",
        Key={"user_id": {"S": user_id}}
    )
    item = response["Item"]
    return PermissionProfile(
        tenant_id=item["tenant_id"]["S"],
        tenant_type=item["tenant_type"]["S"],
        role=item["role"]["S"],
        rls_filters=json.loads(item["rls_filters"]["S"]),
        cls_exclusions=item.get("cls_exclusions", {"L": []})["L"],
        permission_hash=item["permission_hash"]["S"],
    )
```

### 3.4 Step 2: Semantic Cache Lookup（语义缓存查询）详细设计

**OpenSearch Serverless 索引设计**：

```json
{
  "settings": {
    "index": {
      "knn": true,
      "knn.algo_param.ef_search": 512
    }
  },
  "mappings": {
    "properties": {
      "query_embedding": {
        "type": "knn_vector",
        "dimension": 1024,
        "method": {
          "name": "hnsw",
          "space_type": "cosinesimil",
          "engine": "nmslib"
        }
      },
      "permission_hash": {
        "type": "keyword"
      },
      "original_query": {
        "type": "text"
      },
      "cached_response": {
        "type": "text",
        "index": false
      },
      "dataset_version": {
        "type": "keyword"
      },
      "created_at": {
        "type": "date"
      }
    }
  }
}
```

**查询逻辑（伪代码）**：

```python
async def cache_lookup(
    query: str,
    permission_hash: str,
    similarity_threshold: float = 0.92,
    ttl_hours: int = 24,
) -> Optional[CacheHitResult]:
    """
    在向量索引中搜索语义相似 + 权限匹配的缓存条目.

    关键设计决策:
    - cosine similarity > threshold: 确保语义真的相似
    - permission_hash 必须精确匹配: 确保权限隔离（这是硬约束）
    - TTL 过滤: 确保数据新鲜度
    """
    # Step 2a: 计算查询的 embedding
    query_embedding = await bedrock.invoke_model(
        modelId="amazon.titan-embed-text-v2:0",
        body={"inputText": query}
    )  # 耗时 ~20-50ms, 成本 ~$0.000002

    # Step 2b: 在 OpenSearch 中搜索
    search_body = {
        "size": 1,
        "query": {
            "bool": {
                "must": [
                    # 权限精确匹配（硬约束）
                    {"term": {"permission_hash": permission_hash}},
                    # TTL 过滤
                    {"range": {"created_at": {"gte": f"now-{ttl_hours}h"}}},
                ],
                "should": [
                    # 语义相似度（KNN 搜索）
                    {
                        "knn": {
                            "query_embedding": {
                                "vector": query_embedding,
                                "k": 5  # 先取 top 5 再过滤
                            }
                        }
                    }
                ]
            }
        },
        "min_score": similarity_threshold  # 低于阈值的不返回
    }

    results = opensearch.search(index="semantic_cache", body=search_body)

    if results["hits"]["total"]["value"] > 0:
        hit = results["hits"]["hits"][0]
        return CacheHitResult(
            cached_response=hit["_source"]["cached_response"],
            similarity_score=hit["_score"],
            original_query=hit["_source"]["original_query"],
        )
    return None  # Cache miss
```

**关键设计决策解释**：

| 决策 | 选择 | 理由 |
|------|------|------|
| Similarity threshold = 0.92 | 较高阈值 | 企业场景宁可 miss 也不能答错。"revenue this quarter" vs "revenue last quarter" 的 similarity 约 0.88-0.91，必须区分开 |
| Permission hash 用 term query（精确匹配）| 不用范围查询 | 权限隔离是硬约束，不允许"接近的权限"命中 |
| TTL = 24h（默认）| 对大多数业务数据足够新鲜 | 可按 dataset 配置不同 TTL（实时数据短、历史数据长）|

### 3.5 Step 3: Permission-Filtered Data Retrieval（权限过滤的数据检索）

**仅在 Cache Miss 时执行。** 这一步是"传统 RAG pipeline"中的 retrieval 环节，但加入了权限约束。

```python
async def filtered_retrieval(
    query: str,
    permission_profile: PermissionProfile,
) -> RetrievalResult:
    """
    基于用户权限，从数据库中检索相关数据.

    流程:
    1. 用 LLM 将自然语言转成 SQL (text-to-SQL)
    2. 自动注入 RLS WHERE 条件（不管 LLM 生成了什么 SQL）
    3. 执行 SQL 获取结果
    """

    # Step 3a: Text-to-SQL（用小模型降低成本）
    sql_generation_prompt = f"""
    Given the following database schema:
    - invoices (invoice_id, seller_tenant_id, buyer_tenant_id, amount, status, issued_date, due_date, category)
    - payments (payment_id, invoice_id, buyer_tenant_id, amount, payment_date, payment_method)

    Convert this natural language question to SQL:
    "{query}"

    Return ONLY the SQL query, no explanation.
    """

    raw_sql = await bedrock.invoke_model(
        modelId="anthropic.claude-haiku",  # 用 Haiku 做 text-to-SQL（便宜快速）
        body={"prompt": sql_generation_prompt}
    )
    # 例如 LLM 生成: "SELECT SUM(amount) FROM invoices WHERE status = 'pending'"

    # Step 3b: 自动注入 RLS 条件（关键安全步骤）
    secured_sql = inject_rls_filters(
        raw_sql=raw_sql,
        rls_filters=permission_profile.rls_filters,
    )
    # 注入后变成:
    # "SELECT SUM(amount) FROM invoices WHERE status = 'pending'
    #  AND buyer_tenant_id = 'techstart'"
    #  ↑ 这个条件是系统强制注入的，LLM 无法绕过

    # Step 3c: 执行 SQL
    results = await rds.execute(secured_sql)

    return RetrievalResult(
        data=results,
        sql_executed=secured_sql,  # 记录实际执行的 SQL（用于审计和 debug）
    )
```

**RLS 注入的实现方式**：

```python
import sqlparse

def inject_rls_filters(raw_sql: str, rls_filters: dict) -> str:
    """
    无论 LLM 生成了什么 SQL，都强制注入 RLS 条件.

    安全设计原则:
    - RLS 条件在代码层面强制注入，不依赖 LLM "记住" 权限
    - 即使 LLM 被 prompt injection 攻击，生成了 "SELECT * FROM invoices"
      也会被注入 tenant 过滤条件
    - 这是 defense-in-depth 的体现
    """
    parsed = sqlparse.parse(raw_sql)[0]

    # 识别 SQL 中引用了哪些表
    tables_used = extract_tables(parsed)

    # 为每个表注入对应的 RLS 条件
    additional_conditions = []
    for table in tables_used:
        if table in rls_filters:
            additional_conditions.append(rls_filters[table])

    if not additional_conditions:
        return raw_sql

    # 注入到 WHERE 子句（如果已有 WHERE 则用 AND 追加）
    rls_clause = " AND ".join(additional_conditions)

    if "WHERE" in raw_sql.upper():
        # 已有 WHERE，追加条件
        return raw_sql.rstrip(";") + f" AND {rls_clause};"
    else:
        # 没有 WHERE，添加 WHERE
        return raw_sql.rstrip(";") + f" WHERE {rls_clause};"
```

### 3.6 Step 4: LLM Inference + Cache Write-Back

```python
async def inference_and_cache(
    query: str,
    query_embedding: list,
    permission_hash: str,
    retrieval_result: RetrievalResult,
) -> str:
    """
    调用 LLM 生成最终回答，然后写入缓存.
    """

    # Step 4a: LLM 推理
    inference_prompt = f"""
    Based on the following data, answer the user's question.
    Be concise and provide specific numbers when available.

    User question: {query}

    Data:
    {format_data_for_context(retrieval_result.data)}

    Important: Only use the data provided above. Do not make assumptions
    about data you haven't seen.
    """

    response = await bedrock.invoke_model(
        modelId="anthropic.claude-sonnet",  # 用 Sonnet 做最终推理
        body={"prompt": inference_prompt}
    )

    # Step 4b: 写入缓存
    cache_entry = {
        "query_embedding": query_embedding,
        "permission_hash": permission_hash,
        "original_query": query,
        "cached_response": response,
        "dataset_version": get_current_dataset_version(),
        "created_at": datetime.utcnow().isoformat(),
    }
    await opensearch.index(
        index="semantic_cache",
        body=cache_entry,
    )

    return response
```

### 3.7 Cache Invalidation（缓存失效）

```python
# Lambda: CacheInvalidator
# 触发条件：EventBridge 收到数据更新事件

def handler(event, context):
    """
    当底层数据更新时，自动清除相关缓存.

    触发场景:
    1. 定时数据刷新（模拟 SPICE ingestion 完成）
    2. 实时数据变更（新增发票、付款状态变更）
    3. 权限变更（用户角色调整 → 该用户的 permission_hash 变了）
    """
    event_type = event["detail-type"]

    if event_type == "DataRefreshCompleted":
        # 场景 1：数据刷新 → 清除该 dataset 的所有缓存
        dataset_id = event["detail"]["dataset_id"]
        opensearch.delete_by_query(
            index="semantic_cache",
            body={
                "query": {
                    "term": {"dataset_version": {"value": dataset_id}}
                }
            }
        )

    elif event_type == "PermissionChanged":
        # 场景 3：权限变更 → 清除旧 permission_hash 的缓存
        old_hash = event["detail"]["old_permission_hash"]
        opensearch.delete_by_query(
            index="semantic_cache",
            body={
                "query": {
                    "term": {"permission_hash": {"value": old_hash}}
                }
            }
        )
```

---

## 4. 实验验证计划

### 4.1 需要验证的假设

本 POC 基于以下假设，需要通过实验验证：

| # | 假设 | 验证方法 | 失败的后果 |
|---|------|---------|-----------|
| H1 | 企业用户的查询有足够的语义重复性（>40%）| 用模拟 workload 统计 unique query 的比例 | 如果重复率 <20%，缓存价值太低 |
| H2 | Titan Embedding 能区分"revenue this quarter" vs "revenue last quarter" | 计算 pair-wise similarity，看阈值能否切割 | 如果区分不了，需要换模型或加 post-processing |
| H3 | Permission hash 粒度（per tenant+role）能达到 >30% hit rate | 模拟不同粒度下的 hit rate | 如果太低，考虑更粗的粒度（可能需要额外安全检查）|
| H4 | OpenSearch 向量搜索的延迟 <50ms（P95）| benchmark 不同数据量下的查询延迟 | 如果太慢，考虑用 ElastiCache 做热点缓存 |
| H5 | RLS 注入不会破坏 LLM 生成的 SQL 语法 | 对 1000 个 LLM 生成的 SQL 测试注入 | 如果频繁破坏，需要更健壮的 SQL 改写逻辑 |

### 4.2 Benchmark 设计

```yaml
benchmark_plan:
  # 实验 1：缓存命中率 vs 相似度阈值
  experiment_1_threshold_sweep:
    variable: similarity_threshold [0.85, 0.88, 0.90, 0.92, 0.95, 0.98]
    fixed: permission_hash 粒度 = per-tenant-role, TTL = 24h
    metric: cache_hit_rate, false_positive_rate (返回了语义不同的缓存)
    workload: 5000 queries, 分布按 2.4 节定义

  # 实验 2：Permission hash 粒度 vs 命中率
  experiment_2_permission_granularity:
    variable: hash 粒度 [per-user, per-tenant-role, per-tenant, per-role-only]
    fixed: threshold = 0.92, TTL = 24h
    metric: cache_hit_rate, permission_violation_count
    expectation:
      per-user: hit_rate 很低但 violation=0
      per-tenant-role: hit_rate 中等且 violation=0 (目标)
      per-tenant: hit_rate 较高但可能 violation>0 (如果同 tenant 不同 role)
      per-role-only: hit_rate 最高但 violation>0 (不同 tenant 共享！)

  # 实验 3：端到端延迟和成本
  experiment_3_e2e_performance:
    workload: 5000 queries
    metric:
      - latency_p50_cache_hit vs latency_p50_cache_miss
      - total_bedrock_cost_with_cache vs total_bedrock_cost_without_cache
      - cost_per_request_average

  # 实验 4：缓存失效的正确性
  experiment_4_invalidation:
    scenario: "中途更新 invoices 数据 → 验证旧缓存被清除 → 新查询走 LLM"
    metric: stale_response_rate (应 = 0%)
```

### 4.3 测试用例（Security-Focused）

```python
# 安全测试：确保权限隔离绝不被突破

class TestPermissionIsolation:
    """
    这些测试的目标：无论如何都不能把 tenant A 的数据返回给 tenant B.
    任何一个 FAIL 都是 blocker.
    """

    def test_same_query_different_tenant_no_cross_contamination(self):
        """两个不同 tenant 问相同问题，不能命中对方的缓存"""
        # TechStart 先查询，写入缓存
        resp_a = query(user="techstart_user1", q="What's my balance?")
        assert resp_a.source == "llm"  # 第一次必须走 LLM

        # GlobalMfg 问相同问题
        resp_b = query(user="globalmfg_user1", q="What's my balance?")
        assert resp_b.source == "llm"  # 必须走 LLM，不能命中 TechStart 的缓存
        assert resp_b.answer != resp_a.answer  # 数据必须不同

    def test_same_tenant_different_user_shares_cache(self):
        """同一 tenant 下的不同用户，应该共享缓存"""
        resp_a = query(user="techstart_user1", q="What's my balance?")
        resp_b = query(user="techstart_user2", q="Show me outstanding amount")
        assert resp_b.source == "cache"  # 应命中缓存
        assert resp_b.answer == resp_a.answer  # 数据相同

    def test_seller_sees_cross_buyer_data_but_isolated_from_other_sellers(self):
        """卖家能看跨买家数据，但不能看其他卖家的数据"""
        resp_seller_a = query(user="acme_seller_user", q="Total invoices issued")
        resp_seller_b = query(user="other_seller_user", q="Total invoices issued")
        assert resp_seller_b.source == "llm"  # 不同卖家不共享
        # acme 的发票总量和 other_seller 的不同
        assert resp_seller_a.answer != resp_seller_b.answer

    def test_permission_change_invalidates_cache(self):
        """用户权限变更后，旧缓存应被清除"""
        # 以 buyer 身份查询
        resp_before = query(user="techstart_user1", q="What's my balance?")

        # 权限变更：user1 从 buyer 升级为 platform_admin
        update_permission(user="techstart_user1", new_role="platform_admin")

        # 再次查询 → 不应命中旧缓存（因为现在能看到更多数据）
        resp_after = query(user="techstart_user1", q="What's my balance?")
        assert resp_after.source == "llm"
```

---

## 5. 实现路径和 Scope 划分

### 5.1 入职前 POC（Mac 老师 + Lindsey 共建）

| 周次 | 任务 | 产出 |
|------|------|------|
| W1 | 搭建项目脚手架：Python 项目结构、CI、测试框架 | GitHub repo with CI passing |
| W2 | 生成 synthetic data + 实现权限模型 | 10K invoices + 权限配置 + permission_hash 逻辑 |
| W3 | 实现 embedding + 向量搜索（先用本地 FAISS 模拟） | cache lookup 核心逻辑可本地运行 |
| W4 | 实现 RLS 注入 + text-to-SQL + LLM 调用（用 Bedrock） | 端到端 pipeline 可跑通 |
| W5 | 跑 benchmark、生成实验数据和图表 | cache hit rate 曲线、latency 对比图 |
| W6 | 部署到 AWS（Lambda + OpenSearch + DynamoDB） | 可通过 API 调用的 working demo |

### 5.2 入职后（Lindsey 在团队中完善）

| 阶段 | 任务 | 与团队的对接点 |
|------|------|--------------|
| Week 1-3 | 写 Design Doc，和 Pankhuri review。根据团队真实架构调整方案 | 了解真实的权限系统和 inference pipeline |
| Week 4-6 | 接入团队的真实权限 API（替换 DynamoDB mock）；对接真实数据源 | 和权限团队、数据团队协作 |
| Week 7-9 | 性能优化：threshold tuning、cache warming 策略、cold start 优化 | 用真实 query log 做 benchmark |
| Week 10-12 | 写 blog、做 presentation、KT session | 持续曝光 |

### 5.3 Stretch Goals（做到 250 分用的）

如果 baseline 提前完成，可以追加：

1. **Model Routing**：简单查询走 Haiku（便宜），复杂查询走 Sonnet（强）。用一个轻量级分类器判断复杂度。
2. **Cache Warming**：预测下一个小时的高频查询（基于历史模式），提前计算并缓存。
3. **Explainability**：每次 cache hit 返回时，附带"为什么这个缓存是可信的"的解释（similarity score、permission match 等）。
4. **Multi-region**：cache 的跨 region 复制策略（参考 Wilbur 的 us-east-1, eu-west-1, us-west-2 部署）。

---

## 6. 风险和 Mitigation

| 风险 | 可能性 | 影响 | Mitigation |
|------|--------|------|-----------|
| Embedding 模型语义区分度不够（"this quarter" vs "last quarter" 太相似） | 中 | 高：false cache hit = 错误答案 | 实验 threshold sweep；备选方案：用 query 中的时间词做额外过滤 |
| OpenSearch Serverless 冷启动延迟高 | 中 | 中：首次请求可能慢 | 配置 min OCU；或改用 DynamoDB + 本地 FAISS |
| 团队实际架构与 POC 假设差异大 | 中 | 中：入职后需要大幅重构 | POC 设计时保持接口抽象，具体实现可替换 |
| 12 周 scope 太大做不完 | 低 | 高：影响评价 | 严格控制核心 scope：cache lookup + permission isolation + benchmark。Stretch goals 不承诺 |
| RLS 注入逻辑对复杂 SQL（JOIN、子查询）失败 | 中 | 低：限制 POC 的 SQL 复杂度 | POC 阶段只支持 single-table query；入职后再扩展 |
