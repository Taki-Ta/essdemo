# FastAPI 后端订单服务系统 Demo 设计文档

## 1. 背景与目标

本项目计划实现一个基于 FastAPI 的后端订单服务系统 demo，用于演示订单业务、JWT Bearer Token 授权、权限控制、PostgreSQL 数据持久化、SQLAlchemy ORM 以及日志中间件等后端基础能力。


## 2. 技术栈

- Web 框架：FastAPI
- ASGI Server：Uvicorn
- 数据库：PostgreSQL
- ORM：SQLAlchemy
- 数据迁移：Alembic
- 鉴权方式：Bearer Token + JWT
- 密码哈希：Passlib / bcrypt
- 数据校验：Pydantic
- 日志：Python logging + 自定义 FastAPI Middleware

## 3. 核心功能范围

### 3.1 用户与认证

- 用户注册
- 用户登录
- 登录成功后签发 JWT access token
- 接口通过 `Authorization: Bearer <token>` 访问
- JWT 中包含用户身份与权限范围

### 3.2 权限模型

系统权限分为两类：

- 个人权限：用户只能访问或操作自己创建的资源。
- 全部权限：用户可以访问或操作系统内所有用户的资源。

建议使用枚举或常量定义权限范围：

```text
personal
all
```

权限控制示例：

- `personal` 用户只能查看自己的订单。
- `all` 用户可以查看全部订单。
- `personal` 用户只能修改自己的订单。
- `all` 用户可以修改任意订单。

### 3.3 订单管理

- 创建订单
- 查询订单列表
- 查询订单详情
- 更新订单状态
- 删除或取消订单

订单状态建议包括：

```text
pending
paid
shipped
completed
cancelled
```

## 4. 系统架构

推荐采用分层结构：

```text
app/
  main.py
  core/
    config.py
    security.py
    logging.py
  db/
    session.py
    base.py
  models/
    user.py
    order.py
  schemas/
    auth.py
    user.py
    order.py
  api/
    deps.py
    routers/
      auth.py
      users.py
      orders.py
  services/
    auth_service.py
    order_service.py
  middleware/
    logging_middleware.py
```

职责说明：

- `core`：配置、JWT、安全、日志基础能力。
- `db`：数据库连接、Session 管理、Declarative Base。
- `models`：SQLAlchemy 数据模型。
- `schemas`：Pydantic 请求与响应模型。
- `api`：路由层与依赖注入。
- `services`：业务逻辑层。
- `middleware`：请求日志、响应日志、异常耗时记录。

## 5. 数据模型设计

### 5.1 users

| 字段             | 类型          | 说明                         |
| ---------------- | ------------- | ---------------------------- |
| id               | UUID / BIGINT | 用户 ID                      |
| username         | VARCHAR       | 用户名，唯一                 |
| password_hash    | VARCHAR       | 密码哈希                     |
| permission_scope | VARCHAR       | 权限范围：`personal` / `all` |
| is_active        | BOOLEAN       | 是否启用                     |
| created_at       | TIMESTAMP     | 创建时间                     |
| updated_at       | TIMESTAMP     | 更新时间                     |

### 5.2 orders

| 字段       | 类型          | 说明              |
| ---------- | ------------- | ----------------- |
| id         | UUID / BIGINT | 订单 ID           |
| owner_id   | UUID / BIGINT | 创建订单的用户 ID |
| order_no   | VARCHAR       | 订单编号，唯一    |
| title      | VARCHAR       | 订单标题          |
| amount     | NUMERIC       | 订单金额          |
| status     | VARCHAR       | 订单状态          |
| remark     | TEXT          | 备注              |
| created_at | TIMESTAMP     | 创建时间          |
| updated_at | TIMESTAMP     | 更新时间          |

关系：

- 一个用户可以拥有多个订单。
- 一个订单只属于一个用户。

## 6. JWT 鉴权设计

### 6.1 Token 载荷

JWT payload 建议包含：

```json
{
  "sub": "user_id",
  "username": "demo_user",
  "scope": "personal",
  "exp": 1760000000
}
```

字段说明：

- `sub`：用户唯一标识。
- `username`：用户名，便于日志记录。
- `scope`：权限范围，支持 `personal` / `all`。
- `exp`：过期时间。

### 6.2 接口依赖

通过 FastAPI dependency 统一解析当前用户：

- 读取 `Authorization` 请求头。
- 校验 Bearer Token 格式。
- 验证 JWT 签名与过期时间。
- 根据 `sub` 查询用户。
- 检查用户是否启用。
- 返回当前用户对象。

订单接口在业务层根据当前用户权限决定查询范围。

## 7. 权限控制设计

权限判断建议集中在服务层，避免散落在多个路由函数中。

订单查询逻辑：

```text
if current_user.permission_scope == "all":
    查询全部订单
else:
    只查询 owner_id == current_user.id 的订单
```

订单详情、更新、取消逻辑：

```text
if order.owner_id == current_user.id:
    允许操作
elif current_user.permission_scope == "all":
    允许操作
else:
    拒绝访问，返回 403
```

## 8. API 设计

### 8.1 认证接口

| 方法 | 路径                    | 权限     | 说明                        |
| ---- | ----------------------- | -------- | --------------------------- |
| POST | `/api/v1/auth/register` | 无       | 用户注册                    |
| POST | `/api/v1/auth/login`    | 无       | 用户登录并返回 access token |
| GET  | `/api/v1/auth/me`       | 登录用户 | 获取当前用户信息            |

### 8.2 订单接口

| 方法   | 路径                               | 权限                 | 说明         |
| ------ | ---------------------------------- | -------------------- | ------------ |
| POST   | `/api/v1/orders`                   | 登录用户             | 创建订单     |
| GET    | `/api/v1/orders`                   | 登录用户             | 查询订单列表 |
| GET    | `/api/v1/orders/{order_id}`        | 登录用户             | 查询订单详情 |
| PATCH  | `/api/v1/orders/{order_id}`        | 资源拥有者或全部权限 | 更新订单     |
| POST   | `/api/v1/orders/{order_id}/cancel` | 资源拥有者或全部权限 | 取消订单     |
| DELETE | `/api/v1/orders/{order_id}`        | 资源拥有者或全部权限 | 删除订单     |

## 9. 日志中间件设计

日志中间件用于记录每个 HTTP 请求的关键信息：

- 请求方法
- 请求路径
- 客户端 IP
- 当前用户 ID，如果已认证
- 响应状态码
- 请求耗时
- 异常信息

建议日志格式：

```text
method=GET path=/api/v1/orders status_code=200 duration_ms=12 client_ip=127.0.0.1 user_id=1
```

异常场景：

- 中间件捕获异常并记录堆栈。
- 继续交给 FastAPI 全局异常处理返回统一响应。

注意事项：

- 不记录明文密码。
- 不记录完整 JWT。
- 对请求体日志保持克制，避免敏感信息进入日志。

## 10. 配置设计

建议通过环境变量管理配置：

| 配置项                        | 示例                                                    | 说明                  |
| ----------------------------- | ------------------------------------------------------- | --------------------- |
| `DATABASE_URL`                | `postgresql+psycopg://user:pass@localhost:5432/essdemo` | PostgreSQL 连接串     |
| `JWT_SECRET_KEY`              | `change-me`                                             | JWT 签名密钥          |
| `JWT_ALGORITHM`               | `HS256`                                                 | JWT 算法              |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60`                                                    | access token 过期时间 |
| `LOG_LEVEL`                   | `INFO`                                                  | 日志级别              |

## 11. 错误响应设计

统一错误响应格式：

```json
{
  "code": "FORBIDDEN",
  "message": "Permission denied",
  "details": null
}
```

常见错误码：

| HTTP 状态码 | code             | 说明                |
| ----------- | ---------------- | ------------------- |
| 400         | `BAD_REQUEST`    | 请求参数错误        |
| 401         | `UNAUTHORIZED`   | 未登录或 token 无效 |
| 403         | `FORBIDDEN`      | 无权限访问          |
| 404         | `NOT_FOUND`      | 资源不存在          |
| 409         | `CONFLICT`       | 数据冲突            |
| 500         | `INTERNAL_ERROR` | 服务端错误          |

## 12. 后续实现建议

推荐按以下顺序实现：

1. 初始化 FastAPI 项目结构。
2. 增加配置管理与 PostgreSQL 连接。
3. 增加 SQLAlchemy 模型和 Alembic 迁移。
4. 实现用户注册、登录和 JWT 签发。
5. 实现当前用户依赖和 Bearer Token 校验。
6. 实现订单 CRUD。
7. 实现个人权限和全部权限控制。
8. 增加日志中间件。
9. 补充单元测试和接口测试。

## 13. 测试建议

重点覆盖：

- 登录成功后能获取 JWT。
- 无 token 访问受保护接口返回 401。
- 无效 token 返回 401。
- `personal` 用户只能看到自己的订单。
- `personal` 用户访问他人订单返回 403。
- `all` 用户可以访问全部订单。
- 创建、查询、更新、取消订单流程正常。
- 日志中间件不会记录密码和完整 token。
