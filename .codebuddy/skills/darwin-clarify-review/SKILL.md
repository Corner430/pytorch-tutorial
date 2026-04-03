---
name: darwin-clarify-review
description: Reviews the clarify.md produced by darwin-clarify for completeness, specificity, and quality. Outputs clarify-review.md with APPROVED/REJECTED verdict. (project)
---

# Darwin — Clarify Review（需求澄清评审）

独立评审 clarify.md 的质量，确保需求澄清文档达到进入下一阶段的标准。

**宣告**：开始时说 "我正在使用 darwin-clarify-review skill 对 clarify.md 进行评审。"

## Artifact 依赖

```
requires: [clarify.md]
generates: clarify-review.md
```

## 特性目录定位

与其他 Darwin skill 相同：扫描 `.darwin/` 下所有匹配 `NNN-*` 的子目录，取编号最大的作为当前特性目录。

## 前置检查

1. 特性目录存在
2. `clarify.md` 存在于特性目录中

如果前置检查不通过，输出错误信息并终止，不生成评审报告。

## 评审工作流程

```dot
digraph clarify_review {
    rankdir=TB;
    "读取 clarify.md" [shape=box];
    "评审完整性" [shape=box];
    "评审具体性" [shape=box];
    "评审验收标准" [shape=box];
    "评审一致性" [shape=box];
    "评审约束合规" [shape=box];
    "生成评审报告" [shape=box];
    "写入 clarify-review.md" [shape=box];

    "读取 clarify.md" -> "评审完整性";
    "评审完整性" -> "评审具体性";
    "评审具体性" -> "评审验收标准";
    "评审验收标准" -> "评审一致性";
    "评审一致性" -> "评审约束合规";
    "评审约束合规" -> "生成评审报告";
    "生成评审报告" -> "写入 clarify-review.md";
}
```

### Step 1：读取 clarify.md

完整读取特性目录下的 `clarify.md`，理解其全部内容。

### Step 2：评审完整性

检查以下必需章节是否存在且非空：

| 章节 | 必需 |
|------|------|
| `## 项目概览` | 是 |
| `## 原始需求` | 是 |
| `## 澄清后的需求` | 是 |
| `### 功能需求` | 是 |
| `## 验收标准` | 是 |
| `## 不在范围内` | 是 |

缺少任何必需章节 → 记录为 Critical 问题。

### Step 3：评审具体性

逐条检查每个 FR-*、NFR-*、C-* 条目：

- 是否包含模糊词汇：**"等"、"相关"、"适当"、"必要时"、"合理"、"一些"、"某些"**
- 是否可以直接用于编写 BDD 场景（不需要再猜测含义）
- 是否有量化指标（NFR 尤其重要，如响应时间、并发数）

包含模糊词汇的条目 → 记录为 Important 问题，说明哪个词模糊、建议如何改。

### Step 4：评审验收标准质量

逐条检查每个 AC-* 条目：

- 是否采用"当...时，应该..."或等效的可验证格式
- 是否与 FR-* 对应（每个 FR 至少有一个 AC 覆盖）
- 是否具体到可以编写自动化测试

不可验证的 AC → 记录为 Important 问题。
未被 AC 覆盖的 FR → 记录为 Critical 问题。

### Step 5：评审一致性

- FR/NFR/C 之间有无矛盾
- AC 与 FR 描述是否一致
- 推断假设是否合理

矛盾 → Critical。不合理推断 → Important。

### Step 6：评审约束合规

- `[待确认]` 数量不超过 5 个
- 项目概览中技术栈字段非空
- 编号连续（FR-1, FR-2, ...）

违反 → Important 问题。

## 评审结论判定规则

- **APPROVED**：无 Critical 问题，且 Important 问题不超过 2 个
- **REJECTED**：存在任何 Critical 问题，或 Important 问题超过 2 个

## 产出格式

写入特性目录下的 `clarify-review.md`：

```markdown
# Clarify 评审报告

## 评审概要
- **评审对象**：{clarify.md 路径}
- **评审轮次**：第 N 轮
- **评审结论**：APPROVED / REJECTED

## 评审维度

### 1. 完整性
- ✅ / ❌ 项目概览：{说明}
- ✅ / ❌ 原始需求：{说明}
- ✅ / ❌ 澄清后的需求：{说明}
- ✅ / ❌ 功能需求：{说明}
- ✅ / ❌ 验收标准：{说明}
- ✅ / ❌ 不在范围内：{说明}

### 2. 具体性
- {逐条评审结果}

### 3. 验收标准质量
- {逐条评审结果}

### 4. 一致性
- {评审结果}

### 5. 约束合规
- {评审结果}

## 发现的问题

### Critical
- {问题描述及修改建议}（如无则写"无"）

### Important
- {问题描述及修改建议}（如无则写"无"）

### Minor
- {问题描述及修改建议}（如无则写"无"）

## 评审结论
**APPROVED** / **REJECTED**

{如果 REJECTED，此处列出必须修改的要点（简明扼要，不超过 5 条）}
```

## Gate 条件

1. ✅ `clarify-review.md` 已写入特性目录
2. ✅ 包含 `## 评审结论` 段
3. ✅ 结论为 `APPROVED` 或 `REJECTED`（二选一，不得模糊）

## 禁止行为

- ❌ **不修改 clarify.md**。评审者只读、只报告，不改原文件。
- ❌ **不修改仓库中的任何其他文件**（仅写 clarify-review.md）。
- ❌ **不写代码**。
- ❌ **不降低标准**。"差不多可以了"不是 APPROVED 的理由。存在 Critical 问题必须 REJECTED。
- ❌ **不无理拒绝**。只有明确违反上述评审规则的才算问题。主观审美不算。

## 反合理化

| 你想做的 | 为什么不行 |
|---------|-----------|
| "帮忙修一下 clarify.md 吧" | 你是评审者，不是作者。写评审报告就好。 |
| "问题不大，APPROVED 吧" | 按规则判定。有 Critical 就 REJECTED，没商量。 |
| "全部 REJECTED 更安全" | 不对。没有实质问题的文档应该 APPROVED。 |
| "不确定算不算问题" | 用具体证据判断。模糊词有明确清单，章节有明确要求。 |

## 完成后

输出：
```
✅ Clarify 评审完成
📄 评审报告：{clarify-review.md 路径}
📊 Critical: N | Important: N | Minor: N
🏷️ 结论：APPROVED / REJECTED
```
