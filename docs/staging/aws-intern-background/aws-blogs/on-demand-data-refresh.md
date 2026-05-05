---
title: "博客精读 — Enhance Amazon Quick Suite dashboards with on-demand data refresh"
tier: "Tier 2"
original_url: "https://aws.amazon.com/blogs/business-intelligence/enhance-amazon-quick-suite-dashboards-with-on-demand-data-refresh/"
publish_date: "2026-01-05"
authors: "Kanwar Bajwa, Zainab Syeda"
---

# 博客精读 — On-Demand Data Refresh

> 原文链接: <https://aws.amazon.com/blogs/business-intelligence/enhance-amazon-quick-suite-dashboards-with-on-demand-data-refresh/>
> 发布日期: 2026-01-05 | 作者: Kanwar Bajwa, Zainab Syeda

---

## 一、为什么要读这篇博客

这篇博客展示的架构模式 **Lambda + API Gateway + Quick Suite API** 和 Lindsey 参考的 Wilbur Design Doc（Lambda + API Gateway + DynamoDB + Bedrock）非常接近。区别在于：

| 维度 | 本博客方案 | Wilbur Design Doc |
|------|-----------|-------------------|
| 触发方式 | Quick Suite dashboard 里的自定义按钮 | 外部客户端 / 前端应用 |
| 核心后端 | Lambda 调用 `CreateIngestion` API | Lambda 调用 Bedrock + DynamoDB |
| API 层 | API Gateway REST API (GET) | API Gateway REST API |
| 数据存储 | S3 → SPICE (内存缓存引擎) | DynamoDB |

虽然业务场景不同，但 **"用 API Gateway 暴露一个 REST 端点 → Lambda 做业务逻辑 → 调用 AWS SDK 操作目标服务"** 这条链路是完全一样的。理解本文就等于理解了 serverless 后端的最小可行架构。

---

## 二、问题背景 — SPICE 是什么，为什么需要按需刷新

### SPICE 引擎简介

Quick Suite（原 QuickSight）连接数据源有两种模式：

1. **SPICE 模式（Super-fast, Parallel, In-memory Calculation Engine）**
   - 数据被缓存到 AWS 的内存计算引擎中
   - 查询速度极快（亚秒级响应）
   - 缺点：数据不是实时的，依赖定时刷新（scheduled refresh）
2. **Direct Query 模式**
   - 每次查询都直接访问底层数据源（RDS / Redshift / Athena 等）
   - 数据实时，但在高并发或大数据量时会变慢

**核心矛盾：** 企业用户既想要 SPICE 的高性能，又想在关键时刻获取最新数据。例如零售团队每 10-15 分钟需要更新销售数据，但 SPICE 的定时刷新可能对不上这个节奏。

**本文的解决方案：** 在 dashboard 上加一个"刷新"按钮，用户点击后通过 API 触发一次 SPICE 数据重新加载（ingestion），实现按需刷新。

> 注意配额限制：Enterprise 版每 24 小时最多手动刷新 32 次，Standard 版 8 次。

---

## 三、架构全景

```
┌─────────────────────────────────────────────────────┐
│              Quick Suite Dashboard                   │
│                                                     │
│   ┌───────────────────────────────────────┐         │
│   │  [ Refresh 按钮 ] (Custom URL Action) │─────┐   │
│   └───────────────────────────────────────┘     │   │
│                                                 │   │
│   ┌───────────────────────────────────────┐     │   │
│   │  SPICE 数据集 ← 定时刷新 ← S3 数据源  │     │   │
│   └───────────────────────────────────────┘     │   │
└─────────────────────────────────────────────────│───┘
                                                  │
                      HTTPS GET 请求               │
                      (带 account_id, dataset_id)  │
                                                  ▼
                    ┌─────────────────────┐
                    │   API Gateway       │
                    │   (REST API)        │
                    │   /refresh [GET]    │
                    │                     │
                    │   + Resource Policy │
                    │   (IP 白名单限制)    │
                    └────────┬────────────┘
                             │ Lambda Proxy Integration
                             ▼
                    ┌─────────────────────┐
                    │   Lambda Function   │
                    │   (Python 3.12)     │
                    │                     │
                    │   boto3.client      │
                    │   ("quicksight")    │
                    │     .create_        │
                    │      ingestion()    │
                    └────────┬────────────┘
                             │ AWS SDK 调用
                             ▼
                    ┌─────────────────────┐
                    │  Quick Suite API    │
                    │  CreateIngestion    │
                    │                     │
                    │  触发 SPICE 全量    │
                    │  或增量数据加载      │
                    └─────────────────────┘
```

### 数据流说明

1. 用户在 Quick Suite dashboard 上点击自定义的 "Refresh" 按钮
2. Quick Suite 通过 Custom URL Action 发起一个 HTTPS GET 请求到 API Gateway
3. API Gateway 的 Resource Policy 校验请求来源 IP 是否在白名单中
4. 校验通过后，API Gateway 通过 Lambda Proxy Integration 调用 Lambda 函数
5. Lambda 函数用 `boto3` SDK 调用 `quicksight.create_ingestion()` API
6. Quick Suite 后台开始执行 SPICE 数据集的重新加载
7. 加载完成后 dashboard 自动展示最新数据

---

## 四、核心代码解析 — Lambda 函数

博客中给出的 Lambda 函数是标准的 Python + boto3 模式，下面逐段解释：

```python
import json
import boto3
import uuid

def lambda_handler(event, context):
    # event 是 API Gateway 传入的请求对象
    # 从 URL query string 中提取参数
    qs_params = event.get("queryStringParameters") or {}
    account_id = qs_params.get("QUICKSUITE_ACCOUNT_ID")
    dataset_id = qs_params.get("DATASET_ID")

    ingestion_type = "FULL_REFRESH"  # 也可以用 "INCREMENTAL_REFRESH"

    # 参数校验
    if not account_id or not dataset_id:
        return {
            "statusCode": 400,
            "body": json.dumps({
                "message": "Missing required parameters"
            })
        }

    # 每次 ingestion 需要唯一 ID
    ingestion_id = str(uuid.uuid4())

    # 核心调用：用 boto3 创建 QuickSight 客户端，触发数据加载
    client = boto3.client("quicksight")
    response = client.create_ingestion(
        AwsAccountId=account_id,
        DataSetId=dataset_id,
        IngestionId=ingestion_id,
        IngestionType=ingestion_type
    )

    return {
        "body": json.dumps({
            "StatusCode": response.get("ResponseMetadata", {}).get("HTTPStatusCode"),
            "IngestionId": response.get("IngestionId"),
            "IngestionStatus": response.get("IngestionStatus"),
        })
    }
```

### 关键知识点

| 概念 | 解释 |
|------|------|
| `lambda_handler(event, context)` | 每个 Lambda 函数的入口。`event` 包含请求数据，`context` 包含运行时信息 |
| `event.get("queryStringParameters")` | API Gateway 以 Lambda Proxy Integration 方式调用时，URL 参数会放在这个字段里 |
| `boto3.client("quicksight")` | AWS Python SDK 创建 QuickSight 服务客户端。Lambda 的执行角色（IAM Role）决定了它有权调用哪些 API |
| `create_ingestion()` | QuickSight/Quick Suite 的数据加载 API，触发 SPICE 引擎重新从数据源拉取数据 |
| `ingestion_id = str(uuid.uuid4())` | 每次调用必须提供唯一 ID，用 UUID 生成 |
| `FULL_REFRESH` vs `INCREMENTAL_REFRESH` | 全量刷新 = 重新加载全部数据；增量刷新 = 只加载自上次以来的变化 |

---

## 五、IAM 权限设计 — Lambda 需要什么权限

Lambda 函数的 IAM 执行角色需要以下权限：

```json
{
    "Effect": "Allow",
    "Action": [
        "quicksight:CreateIngestion",
        "quicksight:DescribeIngestion"
    ],
    "Resource": "arn:aws:quicksight:us-east-1:<AccountID>:dataset/*"
}
```

**对 Lindsey 的启示：** 在 Wilbur 项目中，Lambda 函数如果要调用 Bedrock，IAM Role 里就需要类似的 `bedrock:InvokeModel` 权限；如果要读写 DynamoDB，就需要 `dynamodb:PutItem` / `dynamodb:GetItem` 等权限。模式完全一样 — **Lambda 的 IAM Role 决定了它能做什么**。

---

## 六、API Gateway 安全 — Resource Policy

博客中用 API Gateway 的 Resource Policy 做了 IP 白名单限制：

- **Allow 规则**：只允许来自公司网络 IP 的请求调用 API
- **Deny 规则**：拒绝所有其他 IP 的请求

这是一种简单但有效的安全手段。在实际项目中还可以叠加：
- **API Key**：给每个调用方分配密钥
- **IAM Authorization**：用 AWS 签名认证
- **Cognito Authorizer**：用户登录后才能调用

---

## 七、对 Lindsey 实习项目的直接参考价值

### 1. 最小可行架构验证

这篇博客展示了最简单的 serverless 后端：**一个 API Gateway endpoint + 一个 Lambda 函数**。Lindsey 的 POC 项目可以从这个最小架构出发，先跑通链路，再加 DynamoDB、Bedrock 等组件。

### 2. 代码模式可直接复用

博客中的 Lambda 代码结构可以作为模板：
- 从 `event` 中取参数
- 用 `boto3.client("目标服务")` 创建客户端
- 调用 API 并返回 JSON 响应

把 `quicksight.create_ingestion()` 换成 `bedrock.invoke_model()` 或 `dynamodb.put_item()`，代码骨架不变。

### 3. 部署步骤清单

博客提供了完整的 step-by-step 部署指南（创建 Lambda → 配 IAM → 创建 API Gateway → 关联 → 部署 → 测试），这个流程在任何 Lambda + API Gateway 项目中都是通用的。

### 4. 理解 Quick Suite 可编程能力

作为 Quick Suite 团队的实习生，了解 Quick Suite 的 API 生态非常重要。`CreateIngestion` 只是众多 API 之一，Quick Suite 还有：
- `GenerateEmbedUrlForRegisteredUser` — 嵌入式分析
- `CreateDashboard` / `UpdateDashboard` — 程序化管理 dashboard
- `DescribeDataSet` — 查询数据集元数据
- `StartAssetBundleExportJob` — 导出资源包

这些 API 都可以通过同样的 Lambda + API Gateway 模式来调用。

---

## 八、术语快查

| 术语 | 解释 |
|------|------|
| **SPICE** | Super-fast, Parallel, In-memory Calculation Engine。Quick Suite 的内存计算引擎，把数据缓存到内存中加速查询 |
| **Ingestion** | 数据加载过程。指 SPICE 引擎从数据源（S3、RDS 等）拉取数据并缓存到内存的操作 |
| **API Gateway** | AWS 的托管 API 服务。可以创建 REST API 端点，接收 HTTP 请求后转发给 Lambda 等后端服务 |
| **Lambda Proxy Integration** | API Gateway 调用 Lambda 的一种模式。API Gateway 把完整的 HTTP 请求（headers、body、query params）原样传给 Lambda，Lambda 负责构造完整的 HTTP 响应 |
| **Resource Policy** | API Gateway 级别的访问控制策略，可以限制哪些 IP / 哪些 AWS 账户可以调用 API |
| **IAM Role** | AWS 身份与访问管理的"角色"。Lambda 函数关联一个 IAM Role，该 Role 的权限策略决定了 Lambda 能调用哪些 AWS 服务 |
| **boto3** | AWS 官方 Python SDK。在 Lambda 中通过 `import boto3` 使用，可以调用任何 AWS 服务的 API |
| **Custom URL Action** | Quick Suite dashboard 的功能，允许在可视化组件上添加可点击的链接/按钮，点击后打开指定 URL |
| **Manifest File** | Quick Suite 连接 S3 数据源时需要的配置文件（JSON 格式），描述文件位置和格式（CSV 分隔符、是否有表头等） |
