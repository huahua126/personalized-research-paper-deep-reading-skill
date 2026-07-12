# personalized-research-paper-deep-reading-skill

中文 | [English](#english)

`personalized-research-paper-deep-reading-skill` 是一个基于论文原文、按照预设个人思考逻辑讲解科研论文的 Codex Skill。

它不是运行时学习系统，也不会从论文、用户笔记或对话反馈中自动推断和更新阅读习惯。用户的阅读顺序、关注重点、表达方式和证据约束已经固化在 Skill 中；实际使用后发现不足时，由维护者与用户讨论，再人工修改仓库规则。

调用名称：`$personalized-research-paper-deep-reading-skill`

## 它解决什么问题

普通大模型阅读论文时经常平均总结各章节、复述术语、忽略模块衔接，或者为了让叙述完整而补充作者没有说明的原因。这个 Skill 将阅读固定为一套方法理解工作流：

```text
任务坐标
→ 摘要初步理解
→ Introduction 问题因果链
→ 作者解决思路
→ 整体方法流程
→ 核心模块输入与输出
→ 模块之间的衔接
→ 关键公式
→ 具体样本流程
```

核心目标不是评价论文质量或复述实验结果，而是讲清楚：

```text
为什么研究这个问题
→ 问题为什么产生
→ 作者如何形成解决思路
→ 方法如何一步一步运行
→ 各模块怎样共同完成任务
```

## 核心能力

- 解析 PDF、DOCX、TXT、Markdown 和 HTML 文档。
- 识别论文的具体任务、输入输出、模型条件、约束和目标。
- 在摘要边界内解释论文轮廓，不提前混入方法细节。
- 重建 Introduction 的问题、原因、后果、作者思路和设计链条。
- 按位置、输入、处理、输出和下一步拆解方法模块。
- 解释公式在方法中的位置、变量来源、计算结果和后续用途。
- 在信息充分时构造可校验的数值示例。
- 用一个具体样本重走论文真实方法并生成流程图。
- 对抗攻击论文额外识别权限、模型反馈、攻击载体、更新规则、约束和停止条件。
- 仅在用户明确要求时检索并核验相关论文。

## 原文与证据约束

每个关键结论使用以下证据类型之一：

| 类型 | 含义 |
| --- | --- |
| `direct_statement` | 论文正文、公式、算法、图注或附录直接说明 |
| `supported_interpretation` | 多处原文支持的谨慎理解，不能写成作者明确观点 |
| `constructed_example` | 为辅助理解构造的数值、样本或类比 |
| `not_stated` | 论文没有说明或当前证据不足 |
| `external` | 用户要求检索时使用的真实外部来源 |

论文没有说明的原因、步骤、变量或连接会被明确标记，而不是由模型自行补全。通俗解释只能改变表达方式，不能增加论文不存在的技术过程。

## 固定的个性化阅读档案

`references/reading-profile.json` 保存已经确定的阅读偏好，包括：

- 原因优先、因果链优先和方法优先；
- 模块位置与衔接优先；
- 输入—处理—输出结构；
- 公式结合方法位置和可选数值例子；
- 具体样本贯穿方法流程；
- 使用简单自然的中文；
- 原文未说明时主动承认；
- 实验内容只服务于方法理解。

Skill 执行时只读取这些规则，不修改它们。规则优化流程位于 Skill 之外：观察真实阅读结果 → 与用户讨论不足 → 人工修改并验证仓库。

## 安装

```bash
git clone https://github.com/huahua126/personalized-research-paper-deep-reading-skill.git
```

将完整目录放入：

```text
~/.codex/skills/personalized-research-paper-deep-reading-skill/
```

Windows 常见位置：

```text
C:\Users\<用户名>\.codex\skills\personalized-research-paper-deep-reading-skill\
```

## 使用

### 阅读论文

```text
使用 $personalized-research-paper-deep-reading-skill 阅读这篇论文。请先建立任务坐标和 Introduction 问题链，再逐步讲解方法；论文没有说明的内容直接指出。
```

### 深入方法模块

```text
使用 $personalized-research-paper-deep-reading-skill 深入解释第二个模块：说明它的位置、输入、处理、输出、下一步、提出原因和有效性证据。
```

### 解释公式

```text
使用 $personalized-research-paper-deep-reading-skill 解释公式 (6) 在方法中的位置、变量来源、计算结果和后续用途。只有信息充分时才给数值例子。
```

### 检索相关阅读

```text
使用 $personalized-research-paper-deep-reading-skill 根据当前论文的方法签名检索相关论文，并核验题名、作者、年份、来源和链接。
```

## 项目结构

```text
personalized-research-paper-deep-reading-skill/
├── SKILL.md
├── README.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── reading-profile.json
│   ├── evidence-policy.md
│   ├── method-reasoning.md
│   ├── formula-and-example.md
│   ├── domain-adversarial-attacks.md
│   ├── search-and-recommendation.md
│   └── output-schema.md
├── scripts/
│   ├── extract_document.py
│   ├── validate_reading_profile.py
│   ├── validate_analysis.py
│   ├── validate_numeric_examples.py
│   └── render_method_reader.py
└── assets/
    └── method-reader/
```

## 当前限制

- 复杂 PDF 公式、双栏排版和方法图可能需要页面视觉核对。
- 论文没有提供的信息无法恢复，Skill 只会暴露缺口。
- 阅读规则不会自动适应新的反馈，需要维护者人工修改。
- 相关阅读依赖当前可用的网页检索能力。

---

## English

`personalized-research-paper-deep-reading-skill` is a Codex Skill that explains research papers from the original text through a predefined personal reasoning workflow.

It is not a runtime learning system. It does not infer or update reading preferences from papers, user notes, or conversation feedback. The reading order, focus, explanation style, and evidence constraints are fixed in the repository and are revised manually after reviewing real outputs with the user.

Invocation: `$personalized-research-paper-deep-reading-skill`

## Workflow

```text
task coordinates
→ abstract preview
→ Introduction causal chain
→ author reasoning
→ overall method flow
→ module inputs and outputs
→ module handoffs
→ key formulas
→ sample-centered flow
```

The Skill focuses on why a problem exists, how the authors form a solution, how the method runs, and how its modules complete the task. It does not rank papers or perform reviewer-style experiment evaluation.

## Main capabilities

- Parse PDF, DOCX, text, Markdown, and HTML papers.
- Establish the task, operating conditions, constraints, and intended result.
- Reconstruct an Introduction chain without inventing missing links.
- Trace every method module through position, input, processing, output, and downstream consumer.
- Explain formulas through method position, variable origins, output, and downstream use.
- Build verified numerical examples only when the paper provides enough information.
- Replay the confirmed method with one concrete sample.
- Apply an evidence-grounded adversarial-attack adapter when relevant.
- Search related literature only when explicitly requested.

## Evidence model

The five evidence types are `direct_statement`, `supported_interpretation`, `constructed_example`, `not_stated`, and `external`. Missing reasons, steps, variables, or handoffs are exposed instead of completed from domain convention.

## Installation

```bash
git clone https://github.com/huahua126/personalized-research-paper-deep-reading-skill.git
```

Place the complete directory at:

```text
~/.codex/skills/personalized-research-paper-deep-reading-skill/
```

## Usage

```text
Use $personalized-research-paper-deep-reading-skill to read this paper. Establish the task coordinates and Introduction causal chain first, then explain the method step by step. Mark anything not stated by the paper.
```

## Maintenance model

The Skill reads a fixed profile from `references/reading-profile.json`. It never rewrites the profile during execution. Improvements follow an external maintenance loop: inspect real output, discuss deficiencies with the user, edit the repository manually, and rerun validation.
