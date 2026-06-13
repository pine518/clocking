# 员工考勤管理系统 MVP

基于 Python + FastAPI + Jinja2 + SQLite 的员工考勤管理系统 MVP，用于演示员工管理、上下班打卡、考勤记录查询和月度统计。

## 技术栈

- Python 3.11+
- FastAPI
- Jinja2 Templates
- Bootstrap 5
- SQLite
- SQLAlchemy 2.x
- Pydantic
- pytest
- black
- ruff

## 功能范围

已实现：

- 用户登录与 Session 保持
- 员工新增、编辑、删除、列表查看
- 上班打卡，每名员工每天只能打一次
- 下班打卡，必须先完成上班打卡
- 考勤记录按员工和日期筛选
- 月度统计：出勤天数、迟到次数、缺勤次数
- 基础 JSON API

未实现：

- 请假审批
- 加班申请
- 审批流
- 多级权限系统
- 排班系统
- GPS 定位
- 人脸识别
- 微信或企业微信通知
- 消息队列
- 分布式部署

## 目录结构

```text
app/
  main.py
  views/
  api/
  templates/
  static/
  models/
  schemas/
  services/
  db/
  core/
  utils/
data/
tests/
requirements.txt
PLAN.md
README.md
```

## 环境要求

- Python 3.11 或更高版本
- Windows PowerShell、CMD 或其他终端均可

查看 Python 版本：

```bash
python --version
```

## 安装依赖

建议使用虚拟环境：

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

如果网络较慢，可使用内部镜像源安装依赖。

## 环境变量

开发环境可以直接运行。可选环境变量：

```bash
set SECRET_KEY=your-secret-key
set DEFAULT_ADMIN_USERNAME=admin
set DEFAULT_ADMIN_PASSWORD=admin123
```

PowerShell 写法：

```powershell
$env:SECRET_KEY="your-secret-key"
$env:DEFAULT_ADMIN_USERNAME="admin"
$env:DEFAULT_ADMIN_PASSWORD="admin123"
```

说明：

- `SECRET_KEY` 用于 Session 签名，生产环境必须改成强随机值。
- 默认管理员账号会在首次启动时创建。
- 密码会使用 bcrypt 哈希后存储。

## 启动系统

```bash
uvicorn app.main:app --reload
```

启动后访问：

```text
http://127.0.0.1:8000
```

默认账号：

```text
用户名：admin
密码：admin123
```

首次启动会自动创建 SQLite 数据库：

```text
data/attendance.db
```

## 页面路径

- `/login`：登录
- `/dashboard`：首页
- `/employees`：员工管理
- `/attendance/checkin`：上下班打卡
- `/attendance/history`：考勤记录
- `/report/monthly`：月度统计

## API 示例

员工列表：

```text
GET /api/v1/employees
```

考勤记录：

```text
GET /api/v1/attendance
GET /api/v1/attendance?employee_id=1
GET /api/v1/attendance?work_date=2026-06-01
```

月度统计：

```text
GET /api/v1/report/monthly?year=2026&month=6
```

API 返回格式：

```json
{
  "success": true,
  "message": "操作成功",
  "data": {}
}
```

## 测试与检查

运行测试：

```bash
pytest
```

格式化：

```bash
black .
```

代码检查：

```bash
ruff check .
```

## 业务规则

- 工号必须唯一。
- 员工状态为“在职”或“离职”。
- 离职员工不能打卡。
- 每名员工每天只能有一条上班打卡记录。
- 下班打卡必须在当天已完成上班打卡后进行。
- 下班时间不能早于上班时间。
- 上班时间晚于 09:00 记为迟到。
- 月度缺勤按周一至周五工作日估算，不包含节假日和调休。
- 已有关联考勤记录的员工不能删除。

## 已知限制与风险

- 本系统是 MVP，适合单机演示和后续迭代，不适合直接作为企业生产系统。
- SQLite 不适合高并发场景。
- 未实现多角色权限，登录后默认具备管理能力。
- 缺勤统计不包含节假日、调休和排班规则。
- Bootstrap 使用 CDN 地址，离线环境下页面样式可能受影响。

## 下一步

1. 启动系统并使用默认管理员登录。
2. 新增员工后测试上下班打卡。
3. 查看考勤记录和月度统计是否符合演示需求。
