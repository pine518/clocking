# 员工考勤管理系统 MVP 开发计划

## 1. 目标

使用 Python + FastAPI 开发一个可运行、可演示、可迭代的员工考勤管理系统 MVP。

系统最终效果：

- 界面简洁，布局清晰，基于 Bootstrap 5 实现基础美化。
- 操作简便，管理员可完成登录、员工管理、打卡、记录查询、月度统计。
- 逻辑合理，限制重复上班打卡，支持下班打卡补充，统计结果可解释。
- 稳定可靠，核心业务逻辑有 pytest 测试覆盖。

本阶段只实现 AGENTS.md 规定的 MVP 范围，不扩展审批、排班、通知、定位、人脸识别、复杂权限等未来功能。

## 2. 技术方案

### 2.1 技术栈

- 后端：Python 3.11+
- Web 框架：FastAPI
- 页面模板：Jinja2 Templates
- 前端：HTML + Bootstrap 5 + 少量 Vanilla JavaScript
- 数据库：SQLite
- ORM：SQLAlchemy 2.x
- 数据校验：Pydantic
- 登录状态：SessionMiddleware
- 密码安全：bcrypt 哈希存储
- 测试：pytest
- 格式化：black
- 检查：ruff

### 2.2 不采用的技术

- 不使用 Django、Flask。
- 不使用 Vue、React、Angular、ElementUI。
- 不使用 Redis、MongoDB、Celery、Kafka。
- 不引入微服务、复杂权限、消息队列、WebSocket、Docker 集群部署。

## 3. 目录结构计划

按 AGENTS.md 指定结构创建项目文件：

```text
app/
  main.py
  views/
    auth.py
    dashboard.py
    employee.py
    attendance.py
  api/
    api_v1.py
  templates/
    base.html
    login.html
    dashboard.html
    employees.html
    attendance.html
  static/
    css/
      app.css
    js/
      app.js
    images/
  models/
    user.py
    employee.py
    attendance.py
  schemas/
    auth.py
    employee.py
    attendance.py
  services/
    auth_service.py
    employee_service.py
    attendance_service.py
  db/
    database.py
    session.py
  core/
    config.py
    security.py
  utils/
data/
tests/
requirements.txt
README.md
```

说明：

- `README.md` 在构建完成后生成，包含安装、运行、初始化、测试、常见问题。
- `data/attendance.db` 运行时生成，不在计划阶段创建数据库内容。
- 如无必要，暂不引入 Alembic，MVP 使用 SQLAlchemy `create_all` 初始化表结构。

## 4. 功能模块计划

### 4.1 用户登录

实现内容：

- 登录页 `/login`
- 用户名和密码登录
- bcrypt 校验密码
- Session 保持登录状态
- 退出登录 `/logout`
- 未登录访问业务页面时跳转登录页

初始化策略：

- 首次启动时创建默认管理员账号。
- 默认账号信息写入 README.md 说明。
- 密码以 bcrypt 哈希存储，不明文写入数据库。

配置策略：

- `SECRET_KEY` 从环境变量读取。
- 未配置时使用开发环境默认值，并在 README.md 标注生产使用风险。

### 4.2 员工管理

实现内容：

- 员工列表 `/employees`
- 新增员工
- 编辑员工
- 删除员工
- 字段：姓名、工号、部门、入职日期、状态

业务规则：

- 工号唯一。
- 员工状态使用简单枚举：在职、离职。
- 删除员工前检查关联考勤记录；为保持 MVP 简单，优先采用软删除或阻止删除有记录员工，具体实现阶段按最小复杂度选择。

### 4.3 上班打卡

实现内容：

- 打卡页面 `/attendance/checkin`
- 员工选择后点击上班打卡
- 记录员工 ID、日期、上班时间
- 每名员工每天只能打一次上班卡

业务规则：

- 若当天已存在上班时间，返回明确错误提示。
- 非在职员工不可打卡。

### 4.4 下班打卡

实现内容：

- 员工选择后点击下班打卡
- 更新当天考勤记录的下班时间

业务规则：

- 必须先有当天上班打卡记录。
- 下班时间可覆盖或禁止重复提交需在实现阶段选择；优先采用禁止重复下班打卡，减少误操作。
- 下班时间早于上班时间时返回错误提示。

### 4.5 考勤记录查询

实现内容：

- 考勤记录页面 `/attendance/history`
- 查看每日打卡记录
- 按员工筛选
- 按日期筛选
- 展示员工姓名、工号、日期、上班时间、下班时间、状态

### 4.6 月度统计

实现内容：

- 月度统计页面 `/report/monthly`
- 按月份查看统计
- 统计出勤天数、迟到次数、缺勤次数

统计规则：

- 出勤天数：当月有上班打卡记录的天数。
- 迟到次数：上班时间晚于 09:00 的次数。
- 缺勤次数：按员工入职后、当前月工作日估算，减去出勤天数。
- MVP 阶段不实现节假日、调休、排班规则。

## 5. 数据模型计划

### 5.1 User

字段：

- `id`
- `username`
- `password_hash`
- `is_active`
- `created_at`

### 5.2 Employee

字段：

- `id`
- `name`
- `employee_no`
- `department`
- `hire_date`
- `status`
- `created_at`
- `updated_at`

### 5.3 AttendanceRecord

字段：

- `id`
- `employee_id`
- `work_date`
- `check_in_time`
- `check_out_time`
- `created_at`
- `updated_at`

约束：

- `employee_id + work_date` 唯一，保证每天只能有一条考勤记录。

## 6. 分层实现计划

### 6.1 Views 层

职责：

- 接收表单请求。
- 调用 service。
- 返回 HTML 模板。
- 处理页面跳转和提示信息。

禁止：

- 不在 view 中写 SQL。
- 不在 view 中堆复杂统计逻辑。

### 6.2 Service 层

职责：

- 登录校验。
- 员工增删改查业务。
- 打卡业务规则判断。
- 月度统计计算。

### 6.3 Models 层

职责：

- 定义 SQLAlchemy 表结构。
- 不写业务逻辑。

### 6.4 API 层

职责：

- 提供基础 JSON 接口。
- 返回统一格式：

```json
{
  "success": true,
  "message": "操作成功",
  "data": {}
}
```

MVP 阶段 API 作为辅助能力，页面功能以服务端模板为主。

## 7. 页面设计计划

### 7.1 页面清单

- `/login`：登录页
- `/dashboard`：系统首页，展示员工数、今日打卡数、迟到数等概览
- `/employees`：员工管理
- `/attendance/checkin`：上下班打卡
- `/attendance/history`：考勤记录查询
- `/report/monthly`：月度统计

### 7.2 UI 风格

- 使用 Bootstrap 5 容器、表格、表单、按钮、导航栏。
- 页面顶部统一导航。
- 表单使用清晰标签和校验提示。
- 操作按钮保持位置一致。
- 移动端可基本浏览，不做复杂响应式交互。

## 8. 测试计划

必须补充测试的部分：

- 登录密码校验
- 员工新增与工号唯一校验
- 上班打卡重复限制
- 下班打卡前置校验
- 月度统计计算

计划测试文件：

```text
tests/
  test_auth_service.py
  test_employee_service.py
  test_attendance_service.py
```

测试策略：

- 使用临时 SQLite 数据库。
- 优先测试 service 层，减少页面测试复杂度。
- 核心业务规则必须可重复执行。

## 9. 文档计划

构建完成后生成 `README.md`，至少包含：

- 项目简介
- 技术栈
- 目录结构
- 环境要求
- 安装依赖
- 环境变量配置
- 启动系统
- 默认管理员账号
- 功能说明
- 测试命令
- 代码格式化与检查命令
- 已知限制与风险

## 10. 可复用性、可测试性、文档评估

### 10.1 可复用性

- 业务规则放在 service 层，页面和 API 可复用同一套逻辑。
- 数据库 session 统一封装，便于测试替换。
- 密码处理放在 `core/security.py`，避免重复实现。

### 10.2 可测试性

- 核心逻辑不依赖 HTML 模板。
- service 函数接收数据库 session，方便使用测试数据库。
- 统计规则集中在 `attendance_service.py`，便于断言。

### 10.3 说明文档

- 构建完成后提供 `README.md`。
- README 必须让用户按步骤完成安装、运行、测试。
- 已知限制直接写明，避免误认为具备企业级能力。

## 11. 执行步骤

确认后按以下顺序构建：

1. 创建项目目录、依赖文件、基础配置。
2. 实现数据库连接、模型、初始化逻辑。
3. 实现安全模块、登录服务、Session 登录页面。
4. 实现员工管理 service、view、模板。
5. 实现上下班打卡 service、view、模板。
6. 实现考勤记录查询和月度统计。
7. 实现基础 JSON API 统一返回格式。
8. 补充 pytest 测试。
9. 优化 Bootstrap 页面样式和交互提示。
10. 生成 README.md。
11. 执行 `black .`、`ruff check .`、`pytest`。
12. 汇总修改文件、实现功能、测试结果和已知风险。

## 12. 风险与错误提示

### 12.1 执行风险

- 当前仓库几乎为空，需要从基础结构开始构建，首次实现文件数量较多。
- Windows PowerShell 可能存在命令执行策略或编码显示问题，需优先使用稳定命令。
- 如果本地 Python 版本低于 3.11，运行可能失败。
- 如果网络不可用，安装依赖可能失败，需要使用本地缓存或镜像源。

### 12.2 设计限制

- MVP 不处理节假日、调休、排班，因此缺勤统计只是基础工作日估算。
- 默认管理员初始化适合演示环境，不等同于生产账号管理。
- SQLite 适合单机演示，不适合高并发企业部署。
- 未实现复杂权限，登录后默认具备管理能力。

### 12.3 错误处理

- 表单错误将通过页面提示反馈。
- API 错误统一返回 `success=false` 和错误信息。
- 重复打卡、工号重复、无上班记录下班打卡等业务错误必须有明确提示。

## 13. 需要确认的事项

请确认是否按本计划开始构建。

默认实现选择如下：

1. 默认管理员账号：`admin`，默认密码：`admin123`，首次启动时写入数据库并哈希存储。
2. 上班迟到阈值：09:00。
3. 有考勤记录的员工删除策略：禁止删除，提示先保留历史记录。
4. 月度缺勤：按周一至周五工作日估算，不包含节假日。

确认后我将开始实现代码，并在完成后生成 `README.md` 与执行验证命令。
