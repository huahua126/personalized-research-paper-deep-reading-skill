---
name: read-methods-my-way
description: Learn, maintain, and execute a user's personal research-paper reading habits from paired source papers and the user's own understanding notes. Use when Codex needs to compare a PDF/DOCX/HTML paper with personal notes, infer transferable reading preferences without overfitting paper-specific content, explain a new paper's method through problem-cause-design-operation-effect chains, trace module inputs and outputs, explain formulas with verified examples, redraw sample-centered method flows, locate evidence, or recommend related papers. Especially supports adversarial-attack papers through an optional domain adapter, but keeps the core reading profile domain-independent.
---

# Read Methods My Way

Build a reusable reading process around the user's habits. Treat a sample paper as evidence about *how the user reads*, never as a template whose technical content should be copied to new papers.

## Choose the mode

1. **Learn profile**: When given one or more paper-note pairs, extract both documents, align note units to source evidence, and propose profile rules. Read `references/profile-learning.md` and validate `references/reading-profile.json`.
2. **Read a new paper**: Extract the paper, load the profile, create `paper-model.json`, then produce the reading guide and interactive reader. Read `references/method-reasoning.md`, `references/evidence-policy.md`, and `references/output-schema.md`.
3. **Deepen one part**: Reuse the existing paper model. Expand only the requested module, formula, connection, or example; do not restart the whole summary.
4. **Update habits**: Convert feedback such as “先解释原因” or “这个例子太抽象” into profile-update candidates. Do not silently overwrite a stable rule after one contradictory sample.

Load `references/domain-adversarial-attacks.md` only for adversarial attacks or closely related robustness papers. Load `references/formula-and-example.md` when important formulas appear. Load `references/search-and-recommendation.md` only when related reading is requested.

## Core workflow

### 1. Extract and map evidence

Run:

```bash
python scripts/extract_document.py PAPER --output WORK/paper
```

For paired notes, extract them separately. Inspect rendered pages when layout, formulas, figures, captions, or tables affect meaning. Use appendices and experimental settings only when they clarify the method.

### 2. Learn habits from pairs

Align each meaningful note unit with its source passage, equation, figure, or absence. Infer operations such as selecting, reordering, causal expansion, terminology simplification, example construction, visual restructuring, and omission.

Separate:

- global reading habits;
- domain-specific habits;
- one-paper facts;
- explicit user requirements;
- low-confidence inferences.

Write observations as structured data and, when useful, run:

```bash
python scripts/build_profile_candidates.py observations.json --output profile-candidates.json
python scripts/validate_reading_profile.py references/reading-profile.json
```

Keep proposed updates separate until the user accepts them.

### 3. Build the new-paper model

Determine the task and operating conditions before explaining the abstract. Reconstruct the Introduction as a continuous causal chain. Represent the method as modules and data-flow edges rather than a contribution list.

For the overall method and every core module, answer:

```text
为什么需要 → 对应什么问题 → 作者如何想到它
→ 输入是什么 → 内部如何处理 → 输出是什么
→ 交给下一步做什么 → 为什么可能有效 → 对整体任务的作用
```

Preserve both technical accuracy and plain Chinese. Mark uncertainty instead of filling gaps.

### 4. Explain formulas and flows

Explain why each important formula appears, where every variable originates, how the result changes the next step, and why the design fits the problem. Create numeric examples only when context is sufficient. Label every invented case exactly:

> 用于辅助理解的示例，并非论文中的真实实验数据。

Record machine-checkable arithmetic in `formula.examples[].checks`, then run `scripts/validate_numeric_examples.py`.

Redraw the method around one concrete sample. Show intermediate artifacts, decisions, loops, and module handoffs. Do not merely reproduce the authors' framework figure.

### 5. Produce progressive outputs

Default to staged reading rather than one long answer:

1. task coordinates and abstract preview;
2. Introduction causal chain;
3. overall method map;
4. module cards;
5. formula examples and sample-centered flow;
6. verified related reading.

Generate a portable reader when a deliverable is useful:

```bash
python scripts/render_method_reader.py paper-model.json --output method-reader.html
```

Let the user request “再通俗一点”, “给数值例子”, “画数据流”, or “解释与上一模块的关系” without regenerating unrelated material.

## Quality gates

Before delivery:

- validate the reading profile;
- validate `paper-model.json` with `scripts/validate_analysis.py`;
- validate all numeric checks;
- ensure important claims have page/section/equation/figure locators;
- separate source facts, supported inference, and constructed examples;
- surface source conflicts and suspected typesetting errors;
- verify every recommended paper through real primary or authoritative sources;
- keep experiments secondary unless required to understand the method;
- confirm no sample-specific mechanism has leaked into a global profile rule.
