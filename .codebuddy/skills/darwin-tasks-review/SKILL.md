---
name: darwin-tasks-review
description: Reviews the tasks.md produced by darwin-tasks for granularity, TDD compliance, dependency correctness, and scenario coverage. Outputs tasks-review.md with APPROVED/REJECTED verdict. (project)
---

# Darwin — Tasks Review（任务拆分评审）

独立评审 tasks.md 的质量，确保任务列表达到可执行标准。

**宣告**：开始时说 "我正在使用 darwin-tasks-review skill 对 tasks.md 进行评审。"

## Artifact 依赖

```
requires: [tasks.md, spec.md, design.md]
generates: tasks-review.md
```

## 特性目录定位

与其他 Darwin skill 相同：扫描 `.darwin/` 下所有匹配 `NNN-*` 的子目录，取编号最大的作为当前特性目录。

## 前置检查

1. 特性目录存在
2. `tasks.md` 存在于特性目录中
3. `spec.md` 存在于特性目录中（用于验证覆盖率）
4. `design.md` 存在于特性目录中（用于验证文件变更一致性）

如果前置检查不通过，输出错误信息并终止，不生成评审报告。

## 评审工作流程

```dot
digraph tasks_review {
    rankdir=TB;
    "读取 tasks/spec/design" [shape=box];
    "评审任务粒度" [shape=box];
    "评审 TDD 合规" [shape=box];
    "评审依赖正确性" [shape=box];
    "评审 Scenario 覆盖" [shape=box];
    "评审步骤质量" [shape=box];
    "生成评审报告" [shape=box];
    "写入 tasks-review.md" [shape=box];

    "读取 tasks/spec/design" -> "评审任务粒度";
    "评审任务粒度" -> "评审 TDD 合规";
    "评审 TDD 合规" -> "评审依赖正确性";
    "评审依赖正确性" -> "评审 Scenario 覆盖";
    "评审 Scenario 覆盖" -> "评审步骤质量";
    "评审步骤质量" -> "生成评审报告";
    "生成评审报告" -> "写入 tasks-review.md";
}
```

### Step 1：读取输入文件

- 完整读取 `tasks.md`
- 读取 `spec.md`（提取所有 Scenario 标题）
- 读取 `design.md`（提取文件变更清单）

### Step 2：评审任务粒度

逐个 Task 检查：

- 每个 Task 修改的文件数 ≤ 3 个？
- 每个 Task 的实现步骤 ≤ 6 步？
- 每个 Task 是否可独立测试（不依赖未实现的其他 Task 的输出）？
- 是否存在过大的 Task（修改 > 3 个文件，或步骤 > 6 步）？
- 是否存在过碎的 Task（如"创建空文件"）？

过大 Task → Critical。过碎 Task → Minor。

### Step 3：评审 TDD 合规

逐个非脚手架 Task 检查：

- 包含 `**RED**` 步骤（写失败测试）？
- 包含 `**GREEN**` 步骤（写最小实现）？
- RED 步骤在 GREEN 之前？
- 包含验证步骤（Verify RED / Verify GREEN）？
- 包含 `**COMMIT**` 步骤？

缺少 RED/GREEN → Critical。缺少验证或 COMMIT → Important。

### Step 4：评审依赖正确性

- 依赖图是否有环（A 依赖 B，B 又依赖 A）？
- 标记为 `[P]`（可并行）的 Task 是否真的无共享文件和数据依赖？
- 串行 Task 的前置依赖是否合理（是否有不必要的串行）？

循环依赖 → Critical。错误的并行标记 → Important。

### Step 5：评审 Scenario 覆盖

- `## Scenario 覆盖` 表是否存在？
- spec.md 中的每个 Scenario 是否在覆盖表中至少出现一次？
- 覆盖表中引用的 Task 编号是否存在？

缺少覆盖表 → Critical。未覆盖 Scenario → Critical。引用不存在的 Task → Important。

### Step 6：评审步骤质量

逐个 Task 的步骤检查：

- 每个步骤是否具体可执行（有文件路径、有代码骨架或明确操作）？
- 测试骨架是否有意义（不是空壳）？
- 步骤格式是否统一使用 `- [ ]` checkbox？

步骤不具体 → Important。格式不统一 → Minor。

## 评审结论判定规则

- **APPROVED**：无 Critical 问题，且 Important 问题不超过 3 个
- **REJECTED**：存在任何 Critical 问题，或 Important 问题超过 3 个

## 产出格式

写入特性目录下的 `tasks-review.md`：

```markdown
# Tasks 评审报告

## 评审概要
- **评审对象**：{tasks.md 路径}
- **评审轮次**：第 N 轮
- **评审结论**：APPROVED / REJECTED

## 评审维度

### 1. 任务粒度
- {逐 Task 评审结果}

### 2. TDD 合规
- {逐 Task 评审结果}

### 3. 依赖正确性
- {评审结果}

### 4. Scenario 覆盖
- {覆盖分析结果}
- 覆盖率：{已覆盖}/{总 Scenario}

### 5. 步骤质量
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

1. ✅ `tasks-review.md` 已写入特性目录
2. ✅ 包含 `## 评审结论` 段
3. ✅ 结论为 `APPROVED` 或 `REJECTED`（二选一，不得模糊）

## 禁止行为

- ❌ **不修改 tasks.md**。评审者只读、只报告，不改原文件。
- ❌ **不修改 spec.md 或 design.md**。
- ❌ **不修改仓库中的任何其他文件**（仅写 tasks-review.md）。
- ❌ **不写代码**。
- ❌ **不降低标准**。Critical 问题必须 REJECTED。
- ❌ **不无理拒绝**。符合标准的任务列表应当 APPROVED。

## 反合理化

| 你想做的 | 为什么不行 |
|---------|-----------|
| "帮忙修一下 tasks.md 吧" | 你是评审者，不是作者。写评审报告就好。 |
| "TDD 步骤差不多有就行" | 必须有明确的 RED → GREEN 顺序。"差不多"不算。 |
| "Scenario 覆盖太难验证" | 逐个 Scenario 去覆盖表里查。这是你的核心职责。 |
| "Task 粒度很主观" | 1-3 个文件、≤ 6 步是硬性标准，不主观。 |

## 完成后

输出：
```
✅ Tasks 评审完成
📄 评审报告：{tasks-review.md 路径}
📊 Critical: N | Important: N | Minor: N
🏷️ 结论：APPROVED / REJECTED
```
