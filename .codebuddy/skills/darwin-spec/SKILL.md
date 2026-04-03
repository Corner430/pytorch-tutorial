---
name: darwin-spec
description: Use after darwin-clarify to convert clarified requirements into BDD behavior specifications (Given/When/Then). Requires clarify.md to exist in the active feature directory under .darwin/. (project)
---

# Darwin — Stage 2: Spec（BDD 规格定义）

将澄清后的需求转化为 BDD（Behavior-Driven Development）格式的行为规格文档。

**宣告**：开始时说 "我正在使用 darwin-spec skill 执行 BDD 规格定义阶段。"

## Artifact 依赖

```
requires: [clarify.md]
generates: spec.md
```

### 定位 Feature 目录

在开始前，确定当前活动的 feature 目录：

1. 扫描 `.darwin/` 下所有匹配 `NNN-*` 模式的子目录（N 是数字，如 `001-pipeline-engine`）
2. 使用编号最大的目录作为当前 feature 目录（最近创建的 feature）
3. 如果用户在调用时指定了特定 feature（如 "针对 feature 002" 或给出了目录名），使用用户指定的
4. **向后兼容**：如果没有找到任何编号子目录，但 `.darwin/` 下直接存在所需文件，则使用 `.darwin/` 本身作为 feature 目录

确定后，以下所有路径中的 `{feature_dir}` 即指该目录（如 `.darwin/003-api-route-layer`）。

**前置检查**：读取 `{feature_dir}/clarify.md`。如果不存在，停止并告知用户先调用 `darwin-clarify`。

## 工作流程

```dot
digraph spec {
    rankdir=TB;
    "读取 clarify.md" [shape=box];
    "读取仓库现有行为" [shape=box];
    "提取 Feature + Scenario" [shape=box];
    "编写正常流 Scenario" [shape=box];
    "编写异常流 Scenario" [shape=box];
    "编写边界 Scenario" [shape=box];
    "构建覆盖矩阵" [shape=box];
    "Gate 校验" [shape=diamond];
    "完成" [shape=doublecircle];

    "读取 clarify.md" -> "读取仓库现有行为";
    "读取仓库现有行为" -> "提取 Feature + Scenario";
    "提取 Feature + Scenario" -> "编写正常流 Scenario";
    "编写正常流 Scenario" -> "编写异常流 Scenario";
    "编写异常流 Scenario" -> "编写边界 Scenario";
    "编写边界 Scenario" -> "构建覆盖矩阵";
    "构建覆盖矩阵" -> "Gate 校验";
    "Gate 校验" -> "完成" [label="通过"];
    "Gate 校验" -> "编写正常流 Scenario" [label="覆盖不全，补充"];
}
```

### Step 1：读取输入

1. 完整读取 `{feature_dir}/clarify.md`
2. 提取所有 FR-*、NFR-*、AC-*
3. 读仓库中与需求相关的现有代码，理解已有行为

### Step 2：提取 Feature

每个功能领域定义一个 Feature。一个 Feature 包含多个 Scenario。

规则：
- 每个 FR-* 至少对应 1 个 Scenario
- 每个 AC-* 至少被 1 个 Scenario 的 Then 覆盖

### Step 3：编写 Scenario

**每个功能需求至少 2 个 Scenario**：
1. **正常流**（Happy Path）：用户按预期使用
2. **异常流**（Error Path）：用户做了错误的事，或系统遇到异常

**可选但鼓励**：
3. **边界场景**（Edge Case）：空输入、极端值、并发等

### BDD 语法规则

```
Scenario: {用业务语言描述的场景名}
  Given {系统处于什么状态}
  And {额外的前置条件}
  When {用户做了什么操作}
  And {额外的触发动作}
  Then {系统应该怎样响应}
  And {额外的期望结果}
```

**语言要求**：
- 用**业务语言**，不用技术语言
- Given 描述状态，不描述操作
- When 描述用户行为，不描述系统内部
- Then 描述可观察的结果，不描述实现细节

<Good>
```
Scenario: 用户邮箱登录成功
  Given 用户已注册邮箱 test@example.com
  When 用户提交正确的邮箱和密码
  Then 用户进入主页面
  And 用户看到自己的用户名
```
</Good>

<Bad>
```
Scenario: 登录测试
  Given 数据库中有用户记录
  When POST /api/login with email and password
  Then 返回 200 和 JWT token
```
技术语言（POST、JWT、200）、描述系统内部而非用户可观察行为
</Bad>

## 产出格式

写入 `{feature_dir}/spec.md`：

```markdown
# 行为规格文档

## 需求溯源
基于 clarify.md 生成。覆盖 FR-1 至 FR-{N}，AC-1 至 AC-{M}。

---

## Feature: {功能领域名称}

### Scenario: {正常流场景名}
- **Given** {前置条件}
- **When** {用户操作}
- **Then** {期望结果}
- **And** {额外断言}

### Scenario: {异常流场景名}
- **Given** {前置条件}
- **When** {异常操作}
- **Then** {错误处理行为}

### Scenario: {边界场景名}
- **Given** {边界条件}
- **When** {触发操作}
- **Then** {边界行为}

---

## Feature: {另一个功能领域}
...

---

## 覆盖矩阵

| 需求编号 | 需求描述 | 覆盖 Scenario | 状态 |
|---------|---------|--------------|------|
| FR-1    | ...     | Scenario 1, 2 | ✅ |
| FR-2    | ...     | Scenario 3    | ✅ |
| AC-1    | ...     | Scenario 1    | ✅ |
| NFR-1   | ...     | Scenario 5    | ✅ |

## 验收标准
- [ ] 所有 Scenario 将在 Implement 阶段有对应的自动化测试
- [ ] 所有 FR-* 至少被 1 个 Scenario 覆盖
- [ ] 所有 AC-* 至少被 1 个 Scenario 覆盖
- [ ] 无「待澄清」标记
```

## Gate 条件

1. ✅ `{feature_dir}/spec.md` 文件已写入
2. ✅ 至少 1 个 `### Scenario:` 段
3. ✅ 不存在 `[待澄清]` 或 `[TODO]` 标记
4. ✅ 包含 `## 覆盖矩阵` 段
5. ✅ 覆盖矩阵中每个 FR-* 至少对应 1 个 Scenario
6. ✅ 覆盖矩阵中每个 AC-* 至少对应 1 个 Scenario
7. ✅ 每个 Feature 至少有 2 个 Scenario（正常流 + 异常流）

## 禁止行为

- ❌ **不写代码或伪代码**。BDD 是业务语言，不是技术语言。
- ❌ **不用技术术语描述行为**。"返回 200" → "用户看到成功提示"；"写入数据库" → "信息被保存"。
- ❌ **不省略异常流**。每个 Feature 必须至少有 1 个异常/错误 Scenario。
- ❌ **不使用模糊断言**。"Then 系统正常工作" → 不行。必须是具体可观察的结果。
- ❌ **不省略覆盖矩阵**。必须显式证明每个需求都被 Scenario 覆盖。
- ❌ **不修改 clarify.md**。

## 反合理化

| 你想做的 | 为什么不行 |
|---------|-----------|
| "异常流太多写不完" | 每个 Feature 至少 1 个异常流。不需要穷举，但不能为零。 |
| "这些场景太相似可以合并" | 每个独立的行为变体是一个独立 Scenario。合并会丢失测试覆盖。 |
| "用技术语言更精确" | BDD 规格是给人（和测试框架）看的，不是给实现者看的。保持业务语言。 |
| "覆盖矩阵太麻烦" | 覆盖矩阵是你证明工作完整性的唯一方式。不可省略。 |
| "NFR 不需要 Scenario" | 性能、安全等 NFR 同样需要 Scenario（"Given 1000 并发用户 When... Then 响应 < 2s"）。 |

## 完成后

```
✅ Spec 阶段完成
📄 产出：{feature_dir}/spec.md
📊 Feature: 3 | Scenario: 12（正常: 5, 异常: 4, 边界: 3）
📊 覆盖率：FR 100% | AC 100% | NFR 80%
➡️ 下一步：如果 darwin-design 也完成了，调用 darwin-tasks
```
