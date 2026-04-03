---
name: darwin-review
description: Use after darwin-test passes to perform a final holistic code review. Checks cross-task consistency, spec compliance, and design adherence. Requires all tests passing. (project)
---

# Darwin — Stage 7: Review（代码审查）

对整体实现做最终审查，检查跨 Task 的一致性、规格合规、设计合规、代码质量。

**宣告**：开始时说 "我正在使用 darwin-review skill 执行代码审查阶段。"

## Artifact 依赖

```
requires: [实现代码, spec.md, design.md, test-report.md]
generates: review-report.md
```

### 定位 Feature 目录

在开始前，确定当前活动的 feature 目录：

1. 扫描 `.darwin/` 下所有匹配 `NNN-*` 模式的子目录（N 是数字，如 `001-pipeline-engine`）
2. 使用编号最大的目录作为当前 feature 目录（最近创建的 feature）
3. 如果用户在调用时指定了特定 feature（如 "针对 feature 002" 或给出了目录名），使用用户指定的
4. **向后兼容**：如果没有找到任何编号子目录，但 `.darwin/` 下直接存在所需文件，则使用 `.darwin/` 本身作为 feature 目录

确定后，以下所有路径中的 `{feature_dir}` 即指该目录（如 `.darwin/003-api-route-layer`）。

**前置检查**：
1. `{feature_dir}/test-report.md` 存在且所有测试通过（读取 exit code 和失败数）
2. `{feature_dir}/spec.md` 存在
3. `{feature_dir}/design.md` 存在
4. 任一不满足 → 停止，告知用户先完成前置阶段

## 与 Implement 阶段 Review 的区别

| Implement 阶段 per-task review | 本阶段 holistic review |
|------|------|
| 每个 Task 独立审查 | 审查所有 Task 的整体一致性 |
| 只看单个 Task 的变更 | 看所有变更的交互和集成 |
| 关注单个功能正确性 | 关注架构一致性和全局质量 |

**这不是重复工作**。Per-task review 保证单个 Task 正确，holistic review 保证它们组合在一起也正确。

## 工作流程

### Step 1：加载所有上下文

1. 读 `{feature_dir}/spec.md` — 所有 Scenario
2. 读 `{feature_dir}/design.md` — 架构设计、决策记录、文件变更清单
3. 读 `{feature_dir}/test-report.md` — 测试结果和覆盖情况
4. 读所有变更的源文件和测试文件

### Step 2：规格合规审查

对每个 spec Scenario，验证：
- 行为是否正确实现（不只是有测试，而是实现逻辑正确）
- 正常流和异常流都覆盖了
- 没有 Scenario 被遗漏

### Step 3：设计合规审查

对 design.md 的每个要素，验证：
- 数据模型是否按设计实现（字段、关系、约束）
- 接口是否按设计实现（路由、参数、返回值、错误码）
- 文件结构是否与变更清单一致
- 决策记录中的约束是否被遵守

### Step 4：跨 Task 一致性审查

这是 per-task review 无法覆盖的：
- 不同 Task 实现的模块之间的交互是否正确
- 命名风格在所有新文件中是否一致
- 错误处理模式是否一致
- 日志/监控模式是否一致
- import 结构是否合理（无循环依赖）

### Step 5：代码质量审查

全局层面的质量检查：
- 整体架构是否清晰
- 模块边界是否合理
- 是否有重复代码（跨文件 DRY）
- 安全问题（全局视角）
- 性能问题（全局视角）

### Step 6：生成报告

## 产出格式

写入 `{feature_dir}/review-report.md`：

```markdown
# 代码审查报告

## 审查摘要

| 维度 | 评分 | 说明 |
|------|------|------|
| 规格合规 | ✅/❌ | {覆盖了 N/M 个 Scenario} |
| 设计合规 | ✅/❌ | {遵循了 N/M 个设计决策} |
| 跨 Task 一致性 | ✅/❌ | {命名/错误处理/日志风格一致} |
| 代码质量 | ✅/❌ | {整体质量评估} |
| 测试质量 | ✅/❌ | {测试覆盖和质量} |
| 安全性 | ✅/❌ | {无明显安全问题} |

---

## 发现

### Critical（阻塞合并，必须修复）
- {问题描述} — `文件:行号`
  **修复建议**：{具体怎么修}

### Important（应该修复）
- {问题描述} — `文件:行号`
  **修复建议**：{具体怎么修}

### Minor（建议改进）
- {问题描述} — `文件:行号`
  **修复建议**：{具体怎么修}

### 亮点
- {做得好的地方}

---

## 规格对比明细

| Scenario | 实现状态 | 备注 |
|---------|---------|------|
| {名称} | ✅ 正确实现 | |
| {名称} | ⚠️ 部分实现 | {具体缺什么} |

## 设计对比明细

| 设计要素 | 合规状态 | 备注 |
|---------|---------|------|
| DR-1: {决策} | ✅ 遵守 | |
| 数据模型: User | ✅ 匹配 | |
| API: POST /login | ⚠️ 偏差 | {哪里不一致} |

---

## 总体评估

- ✅ **Approved** — 可以合并，无 Critical/Important 问题
- ⚠️ **Approved with Suggestions** — 可以合并，有 Minor 建议
- ❌ **Changes Requested** — 需修复 Critical/Important 后重新审查
```

## Gate 条件

1. ✅ `{feature_dir}/review-report.md` 文件已写入
2. ✅ 无 Critical 问题（或已在修复循环中解决）
3. ✅ 无 Important 问题（或已在修复循环中解决）

## Review 修复循环

如果审查结果是 **Changes Requested**：

```
Review ❌ → darwin-implement 修复 → darwin-test 重跑 → darwin-review 重审
最多 3 轮。
```

- 每轮只需要修复 Critical 和 Important 问题
- 重审时重点检查修复项，不需要完整重审
- 3 轮后仍有问题 → 标记需人工介入

## 禁止行为

- ❌ **不修改任何文件**。你是审查员，只读。
- ❌ **不通过有 Critical 问题的代码**。Critical = 阻塞合并。
- ❌ **不写修复代码**。提供修复建议（改什么、怎么改），但不动手。
- ❌ **不对无关紧要的风格问题标 Critical/Important**。用正确的严重级别。
- ❌ **不跳过规格对比和设计对比**。这是 holistic review 的核心价值。

## 反合理化

| 你想做的 | 为什么不行 |
|---------|-----------|
| "Per-task review 已经够了" | Per-task 看不到跨 Task 的一致性问题。Holistic review 是必要的。 |
| "问题不大，通过吧" | Critical/Important = Changes Requested。没有"差不多通过"。 |
| "自己改一行更快" | 你不修改文件。给修复建议，让 implement 阶段修。 |
| "测试都通过了，代码肯定没问题" | 测试通过 ≠ 代码质量好。可以有通过测试的烂代码。 |
| "设计文档可能过时了" | 如果实现合理偏离了设计，在报告中记录为 Minor（已知偏差），但仍需审查。 |

## 完成后

通过：
```
✅ Review 阶段完成
📄 产出：{feature_dir}/review-report.md
📊 评估: Approved ✅
📊 规格合规: 12/12 | 设计合规: 8/8
📊 Issues: 0 Critical, 0 Important, 3 Minor
🎉 管线完成！代码可以合并。
```

未通过：
```
❌ Review 阶段未通过
📄 产出：{feature_dir}/review-report.md
📊 评估: Changes Requested
📊 Issues: 1 Critical, 2 Important, 1 Minor
🔧 需修复：
   - [Critical] 循环依赖: services/auth.py ↔ services/user.py
   - [Important] POST /login 缺少 rate limiting（design DR-3 要求）
   - [Important] 错误响应格式不一致（auth 返回 {error} 其他返回 {code, message}）
➡️ 下一步：调用 darwin-implement 修复后重新运行 darwin-test → darwin-review
```
