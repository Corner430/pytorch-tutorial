# 需求澄清文档

## 项目概览
- **仓库**：https://github.com/Corner430/pytorch-tutorial
- **技术栈**：Python 2.7/3.5+, PyTorch 0.4.0+
- **现有模块**：
  - `tutorials/01-basics/` - 基础教程（pytorch_basics, linear_regression, logistic_regression, feedforward_neural_network）
  - `tutorials/02-intermediate/` - 中级教程（convolutional_neural_network, deep_residual_network, recurrent_neural_network, bidirectional_recurrent_neural_network, language_model）
  - `tutorials/03-advanced/` - 高级教程（generative_adversarial_network, variational_autoencoder, neural_style_transfer, image_captioning）
  - `tutorials/04-utils/` - 工具教程（tensorboard）
  - `logo/` - 项目 logo 资源

## 原始需求
> 为本项目添加一个可视化 Dashboard 功能：
> 1. 后端：在项目根目录创建 server/ 目录，使用 Flask 实现一个 REST API 服务，提供 GET /api/tutorials 接口，返回项目中所有教程目录的列表（名称和路径）；提供 GET /api/health 接口返回服务状态。
> 2. 前端：在项目根目录创建 web/ 目录，使用纯 HTML + JavaScript（无需框架）实现一个单页面，展示教程列表，页面标题为 'PyTorch Tutorial Dashboard'。
> 3. 测试：编写后端单元测试 tests/test_server.py，以及使用 Playwright 编写 E2E 测试 e2e/tests/dashboard.spec.ts，验证页面标题和教程列表加载。
> 4. 在根目录提供 start.sh 脚本一键启动前后端服务。

## 澄清后的需求

### 功能需求
- FR-1: 创建 `server/` 目录，使用 Flask 实现 REST API 服务
- FR-2: 实现 `GET /api/tutorials` 接口，返回项目中所有教程目录的列表，每个条目包含名称和路径
- FR-3: 实现 `GET /api/health` 接口，返回服务状态（JSON 格式）
- FR-4: 创建 `web/` 目录，使用纯 HTML + JavaScript（无框架）实现单页面应用
- FR-5: 前端页面标题为 'PyTorch Tutorial Dashboard'
- FR-6: 前端页面展示教程列表，从后端 API 获取数据
- FR-7: 创建 `tests/test_server.py` 进行后端单元测试
- FR-8: 创建 `e2e/tests/dashboard.spec.ts` 使用 Playwright 进行 E2E 测试，验证页面标题和教程列表加载
- FR-9: 创建 `start.sh` 脚本实现一键启动前后端服务

### 非功能需求
- NFR-1: 后端服务应支持跨域请求（CORS），以便前端页面可以正常调用 API
- NFR-2: API 响应应使用标准 JSON 格式
- NFR-3: 前端页面应具备基本的错误处理能力（如 API 调用失败时显示提示）

### 约束条件
- C-1: 后端使用 Flask 框架（用户明确指定）
- C-2: 前端使用纯 HTML + JavaScript，不使用任何前端框架（用户明确指定）
- C-3: E2E 测试使用 Playwright 框架（用户明确指定）
- C-4: 教程列表数据来源于 `tutorials/` 目录下的子目录结构

### 推断与假设
- [推断] 后端服务默认端口为 5000 — 依据：Flask 默认端口
- [推断] 前端页面通过静态文件方式提供（如 Flask 的 static_folder 或独立 HTTP 服务器）— 依据：纯 HTML + JavaScript 无需构建
- [推断] `/api/tutorials` 返回的教程列表应包含教程分类信息（如 basics, intermediate, advanced, utils）— 依据：现有 tutorials 目录结构
- [推断] `GET /api/health` 返回格式为 `{"status": "ok"}` 或类似结构 — 依据：常见的 health check 接口惯例
- [推断] 教程名称从目录名自动生成（如 `01-basics/pytorch_basics` → 名称: "PyTorch Basics"）— 依据：README 中的展示格式
- [推断] `start.sh` 脚本同时启动后端服务和前端服务 — 依据：用户描述"一键启动前后端服务"
- [推断] 项目使用 Python 3（而非 Python 2.7）— 依据：Python 2.7 已 EOL，现代项目应使用 Python 3

### 待确认项
- [待确认] Q1: 前端静态文件如何提供服务？选项：A) Flask 提供 static 文件服务；B) 使用独立 HTTP 服务器（如 Python http.server）
- [待确认] Q2: `start.sh` 脚本启动前端服务的方式？选项：A) 后台运行；B) 前台运行并输出日志

## 验收标准
- AC-1: 当访问 `GET /api/tutorials` 时，应返回 JSON 数组，包含所有教程目录的名称和路径
- AC-2: 当访问 `GET /api/health` 时，应返回 JSON 格式的服务状态信息
- AC-3: 当打开前端页面时，页面标题应显示为 'PyTorch Tutorial Dashboard'
- AC-4: 当打开前端页面时，应从后端 API 获取教程列表并正确展示
- AC-5: 当运行 `tests/test_server.py` 时，所有后端单元测试应通过
- AC-6: 当运行 Playwright E2E 测试时，应验证页面标题和教程列表加载正常
- AC-7: 当执行 `start.sh` 脚本时，前后端服务应成功启动并可访问

## 不在范围内
- 用户认证与授权功能
- 教程内容的详细展示（仅展示目录列表）
- 教程的增删改功能（只读展示）
- 前端页面的复杂样式设计
- 生产环境部署配置（如 Nginx、Docker 等）
