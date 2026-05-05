# Amazon Quick Automate 全面梳理

> **原文链接：** https://docs.aws.amazon.com/quick/latest/userguide/using-amazon-quick-automate.html（及全部子页面）
> **文档类型：** User Guide
> **最后更新：** 2026-05-05

---

## 这一章讲什么

Quick Automate 是 Quick Suite 里的"重量级自动化平台"。如果说 Flows 是"自然语言定义的 Prompt Chain"，Automate 就是一个成熟的**可视化 RPA + AI Workflow 引擎**，拥有完整的 Canvas 画布、确定性控制流（if/else/loop）、Python 代码块、浏览器自动化、版本管理和部署生命周期。

Mac 的直觉完全正确：**它就是 Step Functions 的画布版 + Dify/Coze 的 AI 能力 + UiPath/Power Automate 的 RPA 能力，三合一。**

---

## Quick Automate 到底是什么——三个类比帮你秒懂

### 给 Mac 的类比

**Automate ≈ Step Functions（确定性控制流）+ Dify/Coze（AI Agent 节点）+ UiPath（浏览器 RPA），跑在 AWS 托管环境上。**

```
Step Functions:   JSON/ASL → Lambda/ECS → 确定性状态机 → CloudWatch
Quick Automate:   Visual Canvas → Actions/Code/Agent → 确定性流程 → 版本部署
Dify/Coze:       可视化画布 → LLM 节点 → Tool Call → 对话/API
UiPath:          流程设计器 → 浏览器操作 → 数据抓取 → 调度
```

关键差异：
- Step Functions 每个 State 是 Lambda/ECS，Automate 每个 Action 可以是 AI Agent / Python Code / 浏览器操作 / 外部 API
- Dify/Coze 的控制流靠 LLM 路由，Automate 有**确定性 if/else/loop**（不经过 LLM）
- UiPath 是纯 RPA，Automate 把 RPA 和 AI Agent 融合在一个 Canvas 里

**架构上最大的特点：它同时支持确定性逻辑和非确定性 AI 推理，混在一个工作流里。**

### 给 Lindsey 的类比

**Automate ≈ 一个可视化的"自动化流水线设计工具"。**

想象你在画一张流程图：
1. 先打开一个网页 → 登录 → 点几个按钮 → 把数据抓下来
2. 然后用 if/else 判断"这个数据是否超过阈值"
3. 如果超过，调一个 AI Agent 帮你写一份报告
4. 最后把报告发到 Slack

你在一张大画布（Canvas）上把这些步骤一个一个拖上去、连线，然后点"运行"。每一步的输入输出都可以看到，出错了可以打断点调试。

**和 Flows 的区别：**
- Flows = 用说话创建的简单步骤列表，给所有人用的
- Automate = 用拖拽创建的复杂流程图，给技术团队 / Power User 用的

### 最朴素的理解

**Automate = 可视化画布 + 拖拽式 Action 节点 + 确定性控制流 + AI Agent + 浏览器自动化 + Python 代码 + 部署管理。**

---

## Visual Designer 架构

### 三大面板

- Actions Panel
- Canvas
- Properties Panel

![quick-automation.png](imgs/quick-automation.png)

```
┌──────────────────────────────────────────────────────────┐
│                    Visual Designer                       │
│                                                          │
│ ┌──────────┐  ┌──────────────────────┐  ┌──────────────┐ │
│ │ Actions  │  │       Canvas         │  │ Properties   │ │
│ │  Panel   │  │                      │  │   Panel      │ │
│ │          │  │   ┌──Start──┐        │  │              │ │
│ │ 13 类    │  │   │         │        │  │ 选中节点的     │ │
│ │ Action   │  │   ▼         │        │  │ 配置项：      │ │
│ │ 分类     │  │ ┌──Agent──┐ │         │  │              │ │
│ │          │  │ │ UI Agent│ │        │  │ - 名称        │ │
│ │ 拖拽到 →  │  │ └────┬────┘ │        │  │ - 输入输出    │ │
│ │ 画布      │  │      ▼     │         │  │ - 变量映射    │ │
│ │          │  │ ┌──If───┐   │        │  │ - Runtime    │ │
│ │          │  │ │ Yes/No│   │        │  │   配置        │ │
│ │          │  │ └──┬──┬─┘   │        │  │              │ │
│ │          │  │    ▼  ▼     │        │  │              │ │
│ │          │  │  Code  End  │        │  │              │ │
│ │          │  │   │         │        │  │              │ │
│ │          │  │   ▼         │        │  │              │ │
│ │          │  │  End        │        │  │              │ │
│ └──────────┘  └──────────────────────┘  └──────────────┘ │
└──────────────────────────────────────────────────────────┘
```

- **Actions Panel（左）**：所有可用的 Action 节点分类列表，拖拽到画布
- **Canvas（中）**：核心画布，连线编辑器，节点之间用箭头连接
- **Properties Panel（右）**：选中某个节点后，配置该节点的具体参数

### 三种创建方式

| 方式 | 适合谁 | 说明 |
|---|---|---|
| **从示例开始** | 所有人 | Quick 提供预置的 Automation 模板，基于常见场景 |
| **自然语言描述** | Business 用户 | 用文字描述需求，AI 自动生成初始流程 |
| **从零开始** | Tech 用户 | 空白画布，手动拖拽 Action 搭建 |

---

## 13 类 Action 节点——Automate 的积木块

这是 Automate 和 Flows 最大的差异点。Flows 只有 5 种步骤类型，Automate 有 **13 大类、几十种具体 Action**。

### 总览表

| 类别 | 核心能力 | 给 Mac 的理解 | 给 Lindsey 的理解 |
|---|---|---|---|
| **Agents** | AI 代理（UI Agent、Custom Agent） | Bedrock 驱动的 AI 节点，可选模型 | 让 AI 帮你操作浏览器或回答问题 |
| **Quick** | Quick Suite 内部操作 | 调 Quick Sight/Chat 的内部 API | 用 Quick 自己的数据做分析 |
| **Process Flow** | 确定性控制流 | if/else、loop、end（不经过 LLM） | 流程图里的判断和循环 |
| **General** | 基础操作 | 变量赋值、等待、日志 | 设置变量、暂停、记日志 |
| **Web Browser** | 浏览器 RPA | Chrome/Playwright，XPath + AI 识别 | 自动操作网页 |
| **Excel** | 表格操作 | 读写 Excel/CSV | 处理表格文件 |
| **Data Tables** | 内存数据表 | 类似 pandas DataFrame 操作 | 在流程内操作表格数据 |
| **Orchestration** | 子流程调用 | 类似 Step Functions 嵌套 | 一个流程调用另一个流程 |
| **Exception Handling** | 异常处理 | try/catch/finally | 出错了怎么处理 |
| **Files** | 文件操作 | 读写本地/临时文件 | 处理文件 |
| **PDF** | PDF 操作 | 读取/提取 PDF 内容 | 处理 PDF 文件 |
| **Code** | Python 代码 | RestrictedPython，受限沙箱 | 写 Python 做自定义处理 |
| **Integrations** | 外部系统连接 | Action Connector（40+ 服务） | 连接 Jira、Slack 等外部工具 |

### 重点展开几个核心类别

#### Agents —— AI 能力的入口

Automate 的 Agent 节点有两种模式：

**UI Agent（浏览器 AI 代理）**
- 用自然语言指令控制浏览器操作
- 底层：Bedrock 多模态模型理解页面截图 → 生成操作序列
- 例子："登录这个系统，找到上周的报表，把数据复制出来"
- 和 Web Browser Action 的区别：Web Browser 是手动定义每一步点哪里，UI Agent 是 AI 自己决定怎么操作

**Custom Agent（自定义 AI 代理）**
三种运行模式：

| 模式 | 底层模型 | 特点 |
|---|---|---|
| **Fast** | Bedrock 预设（快速模型） | 延迟低，适合简单任务 |
| **Pro** | Bedrock 预设（高质量模型） | 推理能力强，适合复杂任务 |
| **Custom (BYOM)** | 你选的 Bedrock 模型 | 自带模型，完全控制 |

Custom Agent 还支持：
- **Code as Tool** — Agent 可以自己写 Python 代码并执行（在沙箱内）
- **HITL（Human-in-the-Loop）** — Agent 执行中可以暂停，创建一个"人工审批任务"，等人确认后继续

（Mac 层面：BYOM 意味着可以用 Bedrock 上部署的任何模型，包括 Claude、Llama、Mistral 等。HITL 类似 Step Functions 的 .waitForTaskToken 模式。）

#### Process Flow —— 确定性控制流

这是 Automate 和 Flows 最本质的区别。Flows 的条件判断靠 Reasoning Group（LLM 评估自然语言条件），Automate 的 Process Flow 是**传统的确定性 if/else/loop**：

```
┌─────────────────────────────────────────────┐
│              Process Flow 节点               │
│                                             │
│  ┌─────────────┐                            │
│  │ Process     │  开始一个子流程             │
│  └──────┬──────┘                            │
│         ▼                                   │
│  ┌─────────────┐                            │
│  │ If          │  条件判断（确定性表达式）    │
│  │  ├── Yes →  │  条件为真走这边              │
│  │  └── No  →  │  条件为假走那边              │
│  └─────────────┘                            │
│                                             │
│  ┌─────────────┐                            │
│  │ Loop Items  │  遍历数组（for each）        │
│  └─────────────┘                            │
│                                             │
│  ┌─────────────┐                            │
│  │ Loop While  │  条件循环（while）           │
│  └─────────────┘                            │
│                                             │
│  ┌─────────────┐                            │
│  │ End Process │  结束流程（可返回值）         │
│  └─────────────┘                            │
└─────────────────────────────────────────────┘
```

（Mac 层面：这就是 Step Functions 的 Choice/Map/Wait 状态的可视化版本，逻辑完全确定性，不依赖 LLM。）

#### Code —— Python 代码（受限沙箱）

**环境：RestrictedPython，基于 Python 3.10**

只允许使用 **6 个标准库**：
- `base64` — 编解码
- `datetime` — 时间处理
- `json` — JSON 操作
- `math` — 数学运算
- `re` — 正则表达式
- `zoneinfo` — 时区

**两种使用方式：**

| 方式 | 用途 | 说明 |
|---|---|---|
| **Single Line Expression** | 简单转换 | 类似 Excel 公式，一行代码 |
| **Custom Code Block** | 复杂逻辑 | 多行 Python，有 input/output |

**重要限制：**
- 不能 `import` 任何不在白名单里的库（没有 pandas、requests、boto3）
- 不能访问文件系统、网络、数据库
- 不能用 `exec()`、`eval()`、`__import__()` 等动态执行
- 目的：安全沙箱，防止代码在 AWS 托管环境中做危险操作

（Mac 层面：这个限制说明 Code 节点定位是"胶水代码"——数据格式转换、字符串处理、简单计算。需要重计算或外部 IO 的逻辑，应该放在 Agent 节点或 Integration 节点。和 Step Functions 里 Lambda 可以做任何事完全不同级别。）

（Lindsey 层面：可以把它理解为一个"计算器"——能做数据格式转换和简单计算，但不能上网、不能读文件、不能装第三方库。）

#### Web Browser —— 浏览器 RPA

底层技术：**Chrome + Playwright**

**15+ 种浏览器操作：**

| 操作 | 说明 |
|---|---|
| Go to URL | 打开网页 |
| Click | 点击元素 |
| Enter Text | 输入文字 |
| Extract Text | 提取页面文字 |
| Extract Table | 提取表格数据 |
| Screenshot | 截图 |
| Visual Q&A | 截图后用 AI 回答关于页面的问题 |
| Select Dropdown | 选择下拉菜单 |
| Scroll | 滚动页面 |
| Wait | 等待元素加载 |
| Handle Popups | 处理弹窗 |
| Validate & Retry | 验证操作结果，失败自动重试 |
| ... | 等等 |

**元素定位方式：**
- **AI 识别**：用自然语言描述元素（"点击蓝色的'提交'按钮"），AI 用视觉理解找到元素
- **XPath**：传统的 CSS Selector / XPath 定位，精确控制

**Self-healing 机制：**
- `HandlePopups`：自动处理意外弹窗
- `ValidateAndRetry`：操作后验证结果，失败自动重试

（Mac 层面：这就是 UiPath / Power Automate Desktop 的 Web Recorder 能力，搬到了 AWS 托管环境。AI 元素识别是区别于传统 RPA 的关键创新——不依赖脆弱的 XPath，用多模态模型理解页面。底层 Playwright 说明它跑的是 headless Chromium。）

---

## 变量系统

Automate 有完整的类型系统：

| 类型 | 说明 | 类比 |
|---|---|---|
| **String** | 字符串 | `str` |
| **Number** | 数字 | `float/int` |
| **Boolean** | 布尔值 | `bool` |
| **Array** | 数组 | `list` |
| **Object** | 对象 | `dict` |
| **File** | 文件 | 二进制文件引用 |
| **Data Table** | 数据表 | 类似 pandas DataFrame |

**Input/Output Schema：**
- 整个 Automation 有一个 **Start 节点**（定义输入 Schema）和 **End 节点**（定义输出 Schema）
- 每个中间 Action 节点也有自己的 input/output
- 变量在节点之间传递，类似函数参数

---

## 测试与调试

### 两种运行模式

| 模式 | 用途 | 说明 |
|---|---|---|
| **Run** | 正常运行 | 从头跑到尾，看最终结果 |
| **Debug** | 调试模式 | 支持断点、单步执行、变量查看 |

### Debug 模式的能力

- **Breakpoints** — 在任意 Action 上打断点，暂停执行
- **Variable Watcher** — 查看当前所有变量的值，**还能在断点处修改变量值**再继续
- **Fix with Assistant** — 出错时，AI 自动分析错误原因并建议修复

（Mac 层面：Variable Watcher + 运行时修改变量，这个能力不错。Step Functions 的 Debug 体验远不如这个。不过 Dify 也有类似的单步调试能力。）

### 测试指标

- **Coverage** — 哪些分支路径被测试覆盖了
- **Success Rate** — 测试通过率
- 有完整的测试执行历史

---

## 部署生命周期

这是 Automate 作为"企业级工具"的关键特征——有完整的版本管理和部署流程。

```
┌─────────────────────────────────────────────────────────┐
│                  版本生命周期                             │
│                                                         │
│  Draft → Committed → Deployed (Live)                    │
│    │                     │                              │
│    │ 编辑中               │ 部署到生产环境                │
│    │ 可以随时修改          │ 对外可用                     │
│    │                     │                              │
│    │ Commit 后            │ 可以回滚到之前的版本           │
│    │ 创建新版本号          │                              │
│    │ 旧版本只读            │                              │
└─────────────────────────────────────────────────────────┘
```

**版本管理：**
- 每次 Commit 创建一个不可变版本（类似 git commit）
- 可以查看历史版本，对比差异
- Deploy 某个 Committed 版本到 Live

**触发方式：**
- **手动运行** — 在 UI 里点"Run"
- **定时触发（Schedule）** — Cron 表达式，定时自动跑
- **API 触发** — 通过 `quicksight:StartAutomationJob` API 触发，`DescribeAutomationJob` 查状态

（Mac 层面：API namespace 仍然是 `quicksight`，和 Quick Sight / Quick 的 API 共享命名空间，保持了向后兼容。API 触发意味着可以从 Lambda / Step Functions / EventBridge 调用 Automate，实现混合编排。）

**部署环境：**
- 支持 **VPC** — 可以让 Automate 在你的 VPC 内运行，访问私有资源
- **Credential Management** — 统一管理 OAuth Token、API Key 等凭证
- **Automation Groups** — 组织和管理 Automation 的分组

---

## Automate 的角色和权限

| 角色 | 能做什么 |
|---|---|
| **Viewer** | 查看 Automation 定义和运行结果 |
| **Contributor** | 编辑、测试、调试 Automation |
| **Owner** | 全部权限 + 部署 + 删除 + 管理权限 |

**Automation Groups：**
- 类似文件夹，把相关的 Automation 分组管理
- 可以在 Group 级别设置权限

---

## Automate vs Flows —— 轻重对比

这是理解 Quick 自动化体系的关键。两者**不是竞争关系，是分工关系**。

| 维度 | Quick Flows（轻） | Quick Automate（重） |
|---|---|---|
| **目标用户** | 所有人（Business + Tech） | 技术团队 / Power User |
| **创建方式** | 自然语言为主 | Visual Canvas 拖拽为主 |
| **控制流** | Reasoning Group（LLM 评估条件） | 确定性 if/else/loop（不经过 LLM） |
| **代码能力** | 无 | Python（RestrictedPython 沙箱） |
| **浏览器自动化** | 无 | 有（Chrome/Playwright + AI） |
| **AI Agent** | 内嵌在每个步骤里 | 独立的 Agent 节点（UI Agent / Custom Agent） |
| **版本管理** | 无（编辑即生效） | 有（Draft → Commit → Deploy） |
| **调试** | 无 | 断点 + Variable Watcher + Fix with Assistant |
| **API 触发** | 无 | 有（quicksight:StartAutomationJob） |
| **VPC 支持** | 无 | 有 |
| **步骤上限** | 35 步 | 文档未明确限制 |
| **Action 类型** | 5 种 | 13 大类、几十种 |
| **类比** | Zapier / IFTTT | Power Automate Desktop / UiPath + Dify |

### 什么时候用 Flows，什么时候用 Automate？

```
"帮我每周一自动总结上周的 Jira ticket"
→ Flows（简单、线性、AI 生成内容为主）

"登录 ERP 系统 → 下载报表 → 用 Python 处理数据 → 如果超标发告警 → 定时每天跑"
→ Automate（复杂、有判断/循环/代码、涉及浏览器操作）
```

---

## Automate vs Step Functions vs Dify/Coze —— Mac 的视角

Mac 观察到 Automate "跟 Step Functions 长得差不多，不过是 Dify/Coze 这种平台类似的东西"。精确的定位对比：

| 维度 | Step Functions | Dify / Coze | Quick Automate |
|---|---|---|---|
| **定位** | 通用工作流引擎 | AI 应用构建平台 | 企业自动化平台 |
| **计算节点** | Lambda / ECS / 任意 AWS 服务 | LLM 节点 + Tool Call | Agent + Code + 浏览器 + Integration |
| **控制流** | JSON/ASL（Choice/Map/Wait） | LLM 路由 + 少量条件 | 确定性 if/else/loop |
| **代码能力** | Lambda（任意语言、任意库） | Python（受限） | Python（6 个库） |
| **RPA/浏览器** | 无 | 无 | 有（Chrome/Playwright） |
| **AI 原生** | 不是（需要自己接 Bedrock） | 是 | 是 |
| **版本管理** | 有（Version/Alias） | 有 | 有（Draft/Commit/Deploy） |
| **API 触发** | 有 | 有 | 有 |
| **目标用户** | 开发者 | 开发者 + AI 工程师 | 技术团队 + Power User |
| **强项** | 极致灵活、任意计算 | LLM 编排、RAG | 企业 RPA + AI 混合 |

**核心区别：**
- Step Functions 能做**任何事**（Lambda 没有限制），但需要写代码
- Dify/Coze 擅长 **LLM 应用编排**，但没有 RPA 和企业治理
- Quick Automate 把 **RPA + AI + 企业治理** 融合在一起，但计算能力受限（6 个 Python 库）

**Mac 的判断框架：**
- 需要完全自定义的计算逻辑？→ Step Functions + Lambda
- 需要构建 AI 对话应用？→ Dify / Coze / Bedrock Agent
- 需要 RPA + AI 混合 + 企业级治理 + 非开发者也能用？→ Quick Automate

---

## 运行环境

- **Automate 引擎**跑在 AWS 托管环境（serverless），用户不需要管基础设施
- **AI 部分**跑在 Amazon Bedrock（Custom Agent 支持选模型）
- **浏览器 RPA** 跑在 AWS 托管的 headless Chromium（Playwright）
- **Python 代码**跑在 RestrictedPython 沙箱
- **VPC 支持**意味着可以让整个 Automation 在你的 VPC 内运行，访问 RDS、ElastiCache 等私有资源

---

## 与其他 Quick Suite 子产品的关系

```
Quick Sight ─── 数据可视化 ←── Automate 可以用 Quick Action 读 Sight 数据
Quick Chat ──── AI 对话入口 ←── Chat 可以触发 Automate（通过 Agent）
Quick Flows ─── 轻量自动化 ←── 简单场景用 Flows，复杂场景升级到 Automate
Quick Index ─── 知识库 ←──── Automate 可以通过 Integration 查询知识库
Quick Research ─ 深度报告 ←── Automate 可以在流程中嵌入 Research 任务
```

---

## Mac 老师的补充解读

（待 Mac 老师在 Q&A 中补充）

## 待深入的问题

- RestrictedPython 的 6 个库限制在实际场景中够不够？如果需要 HTTP 请求怎么办？（答：通过 Integration 节点调外部 API，不在 Code 里做）
- UI Agent 的浏览器 AI 识别准确率如何？对复杂页面（大量 iframe、Shadow DOM）的支持？
- VPC 模式下的网络配置细节——需要 NAT Gateway 才能访问外部服务吗？
- API 触发（StartAutomationJob）的并发限制？能不能大批量触发？
- Automate 的计费模式——和 Flows 的 Agent Hours 共享，还是独立计费？
- Custom Agent BYOM 模式——Bedrock 上的自定义 Fine-tuned 模型能用吗？
- Automation 的最大复杂度（节点数量、嵌套深度）有没有硬性限制？
