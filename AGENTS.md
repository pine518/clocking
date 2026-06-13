## 项目说明
本项目是一个基于 Python 开发的 **员工考勤管理系统 MVP**。

目标： 快速构建一个可运行、可演示、可迭代的考勤管理系统，用于管理员工日常上下班打卡和考勤统计。

当前阶段： MVP 验证阶段，优先保证：
* 功能能运行
* 代码结构清晰
* 易于后续扩展
* 避免过度设计

当前不追求：
* 微服务架构
* 高并发优化
* 分布式部署
* 企业级权限系统
* 前后端分离

---

## 技术栈

本项目必须遵循以下技术栈。

后端：

* Python 3.11+

Web框架：

* FastAPI

页面模板：

* Jinja2 Templates

前端：

* HTML
* Bootstrap 5
* 少量 Vanilla JavaScript（尽量避免复杂前端框架）

数据库：

* SQLite

ORM：

* SQLAlchemy 2.x

数据校验：

* Pydantic

测试：

* pytest

代码格式化：

* black

代码检查：

* ruff

数据库迁移：

* Alembic（可选）

禁止擅自替换为：

* Django
* Flask
* Vue
* React
* Redis
* MongoDB
* Celery
* Kafka

除非明确要求。

---

## 项目目录结构（必须遵守）

```text
attendance-system/

├── app/
│
│   ├── main.py                 # FastAPI入口
│
│   ├── views/                 # 页面路由（返回HTML）
│   │   ├── auth.py
│   │   ├── dashboard.py
│   │   ├── employee.py
│   │   └── attendance.py
│
│   ├── api/                   # API接口（JSON）
│   │   └── api_v1.py
│
│   ├── templates/             # HTML页面
│   │   ├── base.html
│   │   ├── login.html
│   │   ├── dashboard.html
│   │   ├── employees.html
│   │   └── attendance.html
│
│   ├── static/
│   │   ├── css/
│   │   ├── js/
│   │   └── images/
│
│   ├── models/               # SQLAlchemy模型
│   │   ├── user.py
│   │   ├── employee.py
│   │   └── attendance.py
│
│   ├── schemas/             # Pydantic模型
│   │
│   ├── services/            # 业务逻辑
│   │   ├── auth_service.py
│   │   ├── employee_service.py
│   │   └── attendance_service.py
│
│   ├── db/
│   │   ├── database.py
│   │   └── session.py
│
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│
│   └── utils/
│
├── data/
│   └── attendance.db
│
├── tests/
│
├── requirements.txt
│
└── AGENTS.md
```

不要随意改变目录结构。

---

## MVP功能范围（当前只做这些）

当前版本只允许开发以下功能。

### 1. 用户登录

功能：

* 用户名登录
* 密码验证
* Session保持登录状态

不要实现：

* OAuth
* 微信登录
* 手机验证码登录

---

### 2. 员工管理

功能：

* 新增员工
* 编辑员工
* 删除员工
* 查看员工列表

字段：

* 姓名
* 工号
* 部门
* 入职日期
* 状态

---

### 3. 上班打卡

功能：

* 员工点击上班打卡
* 记录打卡时间
* 每天只能打一次上班卡

字段：

* 员工ID
* 日期
* 上班时间

---

### 4. 下班打卡

功能：

* 员工点击下班打卡
* 记录下班时间

字段：

* 下班时间

---

### 5. 考勤记录查询

功能：

* 查看每日打卡记录
* 按员工筛选
* 按日期筛选

---

### 6. 月度统计

功能：

统计：

* 出勤天数
* 迟到次数
* 缺勤次数

---

## 当前禁止开发的功能

不要实现以下功能。

禁止：

* 请假审批
* 加班申请
* 审批流
* 多级权限系统
* 排班系统
* GPS定位打卡
* 人脸识别
* 微信通知
* 企业微信集成
* 消息队列
* Docker集群部署
* Redis缓存
* WebSocket实时推送

不要提前设计未来功能。

保持简单。

---

## 编码原则

遵循：

### 1. 简单优先

优先选择最简单实现。

不要过度设计。

错误：

```plain
 使用复杂设计模式
```

正确：

```plain
 直接写清晰函数
```

---

### 2. 小文件原则

单个Python文件尽量控制：

* 300行以内

超过则拆分。

---

### 3. 函数职责单一

错误：

```plain
一个函数完成查询、计算、写数据库、返回HTML
```

正确：

```plain
一个函数只做一件事
```

---

### 4. 不要提前抽象

禁止：

```plain
先写大量基类
先写复杂工厂模式
先设计插件系统
```

优先：

```plain
先实现功能
后期再重构
```

---

## 分层规则（必须遵守）

严格遵循：

### Views层

职责：

* 接收请求
* 调用service
* 返回HTML模板

禁止：

* 写SQL
* 写复杂业务逻辑

---

### API层

职责：

* 返回JSON

禁止：

* 直接访问数据库

---

### Service层

职责：

* 编写业务逻辑

例如：

* 打卡判断
* 判断是否迟到
* 月度统计计算

禁止：

* 返回HTML

---

### Models层

职责：

* 数据表定义

禁止：

* 写业务逻辑

---

## 数据库规则

数据库固定：

SQLite

数据库文件：

```text
/data/attendance.db
```

不要：

* 换成MySQL
* 换成MongoDB

除非明确要求。

修改表结构：

必须同步修改：

* models
* migration（如使用Alembic）

不要直接删除表。

---

## 页面开发规则

使用：

* Jinja2
* Bootstrap 5

页面尽量简单。

不允许：

* Vue
* React
* Angular
* ElementUI

页面示例：

```text
/login
/dashboard
/employees
/attendance/checkin
/attendance/history
/report/monthly
```

页面目标：

能用即可。

不要追求复杂UI。

---

## API规则

所有API返回统一格式。

统一：

```json
{
  "success": true,
  "message": "操作成功",
  "data": {}
}
```

错误：

```json
{
  "success": false,
  "message": "错误信息"
}
```

不要随意改变格式。

---

## 安全要求

必须：

* 密码加密存储（bcrypt）

禁止：

```python
password="123456"
```

禁止：

* 明文存储密码

禁止：

* 在代码中写死密钥

例如：

错误：

```plain
SECRET_KEY = "abc123"
```

应放：

```plain
.env
```

不要把：

* 数据库路径
* 密码
* Token

提交到Git。

---

## 测试要求

修改代码后必须执行：

```bash
pytest
```

代码格式化：

```bash
black .
```

代码检查：

```bash
ruff check .
```

如果修改以下功能：

* 登录
* 打卡
* 数据统计

必须补充测试。

---

## Git提交规范

格式：

```text
feat: 新增员工管理页面
fix: 修复下班打卡时间错误
refactor: 优化考勤统计逻辑
test: 增加登录接口测试
docs: 更新文档
```

不要：

```text
update code
fix bug
修改一下
test
```

---

## 编码禁止事项

禁止：

* 修改无关文件
* 大规模重构
* 删除数据库文件
* 删除测试代码
* 修改项目目录结构
* 引入复杂设计模式
* 引入不必要第三方依赖
* 破坏已有接口

不要为了“看起来高级”增加复杂度。

---

## 如果修改代码，最后必须检查

必须执行：

```bash
black .
ruff check .
pytest
```

最后输出：

```text
1. 修改了哪些文件
2. 修改了哪些功能
3. 为什么修改
4. 执行了哪些测试
5. 是否存在已知风险
```

---

## 工作原则（最重要）

始终遵循：

先实现功能
先保证能运行
代码简单可读
最小改动原则
不要过度设计
不要提前优化
不要增加未来功能
保持 MVP 思维

项目目标： 先做出来，再迭代。

```
先活下来，再变强。
```
