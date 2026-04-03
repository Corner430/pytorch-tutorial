# 行为规格文档

## 需求溯源
基于 clarify.md 生成。覆盖 FR-1 至 FR-9，AC-1 至 AC-7，NFR-1 至 NFR-3。

---

## Feature: 后端 API 服务

后端提供 REST API 服务，支持教程列表查询和健康检查。

### Scenario: 用户获取教程列表成功（正常流）
- **Given** 后端服务已启动并运行正常
- **When** 用户请求获取教程列表
- **Then** 用户收到包含所有教程目录的 JSON 数组
- **And** 每个教程条目包含名称和路径信息
- **And** 列表包含 basics、intermediate、advanced、utils 四个分类下的所有教程

### Scenario: 用户获取教程列表时服务未启动（异常流）
- **Given** 后端服务未启动
- **When** 用户请求获取教程列表
- **Then** 用户收到连接错误提示
- **And** 请求无法到达服务器

### Scenario: 用户检查服务健康状态（正常流）
- **Given** 后端服务已启动并运行正常
- **When** 用户请求检查服务健康状态
- **Then** 用户收到 JSON 格式的状态信息
- **And** 状态信息显示服务正常

### Scenario: 跨域请求被正确处理（边界场景）
- **Given** 前端页面运行在不同端口或域名
- **When** 前端页面请求后端 API
- **Then** 请求被成功处理
- **And** 响应头包含正确的 CORS 信息

---

## Feature: 前端 Dashboard 页面

前端页面展示 PyTorch 教程列表，提供用户友好的浏览界面。

### Scenario: 用户打开 Dashboard 页面（正常流）
- **Given** 后端服务已启动并可访问
- **When** 用户打开前端页面
- **Then** 页面标题显示为 "PyTorch Tutorial Dashboard"
- **And** 页面展示从后端获取的教程列表
- **And** 教程列表按分类组织展示

### Scenario: 用户打开页面时后端服务不可用（异常流）
- **Given** 后端服务未启动或不可访问
- **When** 用户打开前端页面
- **Then** 页面显示错误提示信息
- **And** 用户了解到教程列表加载失败

### Scenario: 教程列表为空时的展示（边界场景）
- **Given** 后端服务已启动
- **And** tutorials 目录下没有教程
- **When** 用户打开前端页面
- **Then** 页面显示空列表提示
- **And** 不显示任何教程条目

---

## Feature: 后端单元测试

后端代码有完整的单元测试覆盖，确保 API 行为正确。

### Scenario: 运行后端单元测试全部通过（正常流）
- **Given** 后端代码已实现
- **When** 开发者运行后端单元测试
- **Then** 所有测试用例通过
- **And** 测试覆盖 /api/tutorials 接口
- **And** 测试覆盖 /api/health 接口

### Scenario: API 返回格式不正确导致测试失败（异常流）
- **Given** 后端 API 返回格式与预期不符
- **When** 开发者运行后端单元测试
- **Then** 相关测试用例失败
- **And** 测试报告显示具体的断言错误信息

---

## Feature: E2E 端到端测试

端到端测试验证用户实际使用场景，确保前后端集成正常。

### Scenario: E2E 测试验证页面标题和教程列表（正常流）
- **Given** 前后端服务已启动
- **When** 运行 Playwright E2E 测试
- **Then** 测试验证页面标题为 "PyTorch Tutorial Dashboard"
- **And** 测试验证教程列表正确加载并显示

### Scenario: E2E 测试验证页面加载超时（异常流）
- **Given** 前后端服务响应缓慢
- **When** 运行 Playwright E2E 测试
- **Then** 测试在超时时间内失败
- **And** 测试报告显示超时错误

---

## Feature: 一键启动脚本

提供便捷的启动脚本，简化前后端服务的启动流程。

### Scenario: 用户执行启动脚本成功启动服务（正常流）
- **Given** 系统环境已配置好 Python 和所需依赖
- **When** 用户执行 start.sh 脚本
- **Then** 后端服务成功启动在 5000 端口
- **And** 前端服务成功启动并可访问
- **And** 用户可以访问 Dashboard 页面

### Scenario: 启动脚本执行时端口被占用（异常流）
- **Given** 5000 端口已被其他程序占用
- **When** 用户执行 start.sh 脚本
- **Then** 脚本报告端口占用错误
- **And** 服务启动失败

### Scenario: 启动脚本执行时缺少依赖（边界场景）
- **Given** 系统缺少必要的依赖包
- **When** 用户执行 start.sh 脚本
- **Then** 脚本报告依赖缺失错误
- **And** 提示用户安装缺失的依赖

---

## 覆盖矩阵

| 需求编号 | 需求描述 | 覆盖 Scenario | 状态 |
|---------|---------|--------------|------|
| FR-1 | 创建 server/ 目录，使用 Flask 实现 REST API 服务 | Scenario 1, 2, 3 | ✅ |
| FR-2 | 实现 GET /api/tutorials 接口 | Scenario 1, 2 | ✅ |
| FR-3 | 实现 GET /api/health 接口 | Scenario 3 | ✅ |
| FR-4 | 创建 web/ 目录，实现单页面应用 | Scenario 4, 5, 6 | ✅ |
| FR-5 | 前端页面标题为 'PyTorch Tutorial Dashboard' | Scenario 4, 7 | ✅ |
| FR-6 | 前端页面展示教程列表 | Scenario 4, 5, 6 | ✅ |
| FR-7 | 创建 tests/test_server.py 后端单元测试 | Scenario 7, 8 | ✅ |
| FR-8 | 创建 e2e/tests/dashboard.spec.ts E2E 测试 | Scenario 9, 10 | ✅ |
| FR-9 | 创建 start.sh 脚本 | Scenario 11, 12, 13 | ✅ |
| AC-1 | GET /api/tutorials 返回 JSON 数组 | Scenario 1 | ✅ |
| AC-2 | GET /api/health 返回 JSON 状态信息 | Scenario 3 | ✅ |
| AC-3 | 页面标题显示为 'PyTorch Tutorial Dashboard' | Scenario 4, 9 | ✅ |
| AC-4 | 前端从后端 API 获取教程列表并展示 | Scenario 4, 5 | ✅ |
| AC-5 | 运行 tests/test_server.py 所有测试通过 | Scenario 7 | ✅ |
| AC-6 | 运行 Playwright E2E 测试验证标题和列表 | Scenario 9 | ✅ |
| AC-7 | 执行 start.sh 前后端服务成功启动 | Scenario 11 | ✅ |
| NFR-1 | 后端支持跨域请求（CORS） | Scenario 4 (后端 Feature) | ✅ |
| NFR-2 | API 响应使用标准 JSON 格式 | Scenario 1, 3 | ✅ |
| NFR-3 | 前端具备基本错误处理能力 | Scenario 5 | ✅ |

## 验收标准
- [x] 所有 Scenario 将在 Implement 阶段有对应的自动化测试
- [x] 所有 FR-* 至少被 1 个 Scenario 覆盖
- [x] 所有 AC-* 至少被 1 个 Scenario 覆盖
- [x] 无「待澄清」标记
