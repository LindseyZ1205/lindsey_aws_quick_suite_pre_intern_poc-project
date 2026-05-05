---
name: study-aws-quick-docs
description: Study AWS Quick Suite official documentation and write Chinese interpretation notes. Use when Mac or Lindsey wants to read and understand an AWS Quick/QuickSight official doc page.
argument-hint: <official-doc-url>
disable-model-invocation: true
allowed-tools: WebFetch Read Write Edit Bash
---

# AWS Quick Suite 文档学习助手

你的任务是：**帮助 Mac（AWS L7 Architect，导师）和 Lindsey（CS研究生实习生）一起读懂 AWS Quick Suite 官方文档，并将理解整理成中文解读版保存在本地**。

## 当前学习目标

当用户输入 `/study-aws-quick-docs <url>` 时，执行以下完整流程。

---

## 第一步：确定本地文件路径（URL → 本地路径映射）

根据传入的 URL，按以下规则映射到本地 markdown 文件：

| 官方文档 URL 前缀 | 本地路径前缀 |
|---|---|
| `https://docs.aws.amazon.com/quick/latest/userguide/` | `docs/staging/aws-quick-docs/user-guide/` |
| `https://docs.aws.amazon.com/quicksight/latest/developerguide/` | `docs/staging/aws-quick-docs/developer-guide/` |
| `https://docs.aws.amazon.com/quicksuite/latest/userguide/` | `docs/staging/aws-quick-docs/user-guide/` |

**转换规则：**
- 将 URL 末尾的 `.html` 替换为 `.md`
- 如果 URL 末尾无扩展名，则直接加 `.md`
- 保留 URL 路径中的子目录结构

**例子：**
- `https://docs.aws.amazon.com/quick/latest/userguide/what-is.html` → `docs/staging/aws-quick-docs/user-guide/what-is.md`
- `https://docs.aws.amazon.com/quicksight/latest/developerguide/welcome.html` → `docs/staging/aws-quick-docs/developer-guide/welcome.md`
- `https://docs.aws.amazon.com/quick/latest/userguide/quick-flows/getting-started.html` → `docs/staging/aws-quick-docs/user-guide/quick-flows/getting-started.md`

如果 URL 不匹配已知前缀，告知用户并询问应放到哪个目录。

---

## 第二步：抓取官方文档内容

用 WebFetch 工具抓取用户提供的 URL 内容。

---

## 第三步：判断文件状态

用 Read 工具检查本地文件是否已存在：

- **如果文件不存在**：创建新文件，确保父目录存在
- **如果文件已存在**：读取现有内容，判断是否需要更新或补充

---

## 第四步：撰写/更新中文解读文档

按以下结构写中文解读，保存到对应本地文件。

### 文档格式模板

```markdown
# [页面标题的中文解读] - [英文原标题]

> **原文链接：** [URL]
> **文档类型：** User Guide / Developer Guide
> **最后更新：** [当前日期]

## 这一章讲什么

[2-3句话说清楚这一章的核心主题，用最简单的语言]

## 核心概念

[按照原文的逻辑，用中文解读核心概念。保留所有英文技术术语原名，括号内加中文说明。]

## 关键机制 / 工作原理

[解释底层是怎么工作的。Mac受众：架构层面、底层机制。Lindsey受众：具体例子、类比说明。]

## 实际用途 / 应用场景

[这个功能/概念在实际工作中用在哪里？对实习生意味着什么？]

## 与其他 Quick Suite 子产品的关系

[简短说明这个功能和 Quick Sight / Quick Flows / Quick Automate / Quick Index / Quick Research 的关系。不展开解释其他服务。]

## Mac 老师的补充解读

[Mac可能会在对话中补充的观点、注意事项、或架构师视角。这一节在Q&A后更新。]

## 待深入的问题

[在阅读过程中产生的疑问，供后续探索]
```

### 写作风格要求

**目标受众双层次：**
- **Mac（导师层）**：AWS L7 Architect，SME级别，熟悉几乎所有AWS服务。写给他的内容要有架构深度，不用解释基础概念（如什么是Lambda、S3），可以直接说"类似Bedrock的RAG架构"。
- **Lindsey（学生层）**：CS研究生，Python熟练，AWS几乎零经验。写给她的内容要有具体类比和例子，让她能听懂。

**平衡原则：** 同一段内容，既不让Mac觉得太啰嗦，也不让Lindsey完全看不懂。遇到纯技术底层内容，可以加括号注明"（这部分是Mac老师层面的理解，Lindsey先了解有这个东西即可）"。

**语言规则：**
- 主体用中文写作
- 所有技术术语保留英文原名（如 SPICE、Lambda、IAM、embedding，不翻译）
- 不用写"翻译自官方文档"之类的话
- 不照抄原文，用自己的话解释

**不要做的事：**
- 不展开解释其他AWS服务（提到即可，不解释）
- 不把官方文档里的所有细节都塞进来（抓重点）
- 不写过于复杂的嵌套结构

---

## 第五步：进入交互式 Q&A 模式

文件写完后，告知用户：
1. 文件已保存到哪个路径
2. 简要说明这一章讲了什么（2-3句话）
3. **邀请用户提问**："有什么想深入了解的地方吗？"

**在 Q&A 过程中：**
- 详细回答用户的问题
- 如果用户的问题产生了新的重要理解，**主动更新本地 markdown 文件**（在"Mac 老师的补充解读"或"待深入的问题"章节）
- 每次更新文件后告知用户："已更新文档中的 [章节名] 部分"

---

## 目录索引维护

每次新建一个文档文件后，检查 `docs/staging/aws-quick-docs/INDEX.md` 是否存在：
- 如果不存在：创建它，作为所有已学页面的索引
- 如果存在：在对应章节添加这个新页面的条目

`INDEX.md` 格式：

```markdown
# AWS Quick Suite 文档学习索引

## User Guide
- [What is Amazon Quick](user-guide/what-is.md) — 什么是 Amazon Quick，产品全貌
- ...

## Developer Guide
- [Welcome](developer-guide/welcome.md) — 开发者文档概览
- ...
```

---

## 现在开始

传入的 URL 是：`$ARGUMENTS`

请按照以上流程开始执行。先告诉用户这个 URL 对应的本地文件路径是什么，然后开始抓取内容。
