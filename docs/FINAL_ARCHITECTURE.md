# 最终整合架构（2026-12-22）

## 1. 运行边界

```text
Chrome（用户端/管理端 Vue SPA）
        │ 同源 /api，HttpOnly Session Cookie + X-CSRFToken
        ▼
Vite dev:5173 / preview:4173 ── proxy /api ──► Django 6.1.4 runserver 127.0.0.1:8000
                                                 ├─ takeaway_backend 路由/API封装/设置/异常中间件
                                                 ├─ apps.accounts  认证+用户管理+stats
                                                 ├─ apps.dishes    Category/Dish/Tag + seed_demo
                                                 ├─ apps.orders    Order/OrderItem/计价/状态机
                                                 └─ SQLite backend/db.sqlite3（本地演示，生成物）
```

- `最终整合项目` 是完整独立交付根：backend/frontend/docs/screenshots/scripts/课程资料/测试报告。无 .venv/node_modules/dist/db 入包，无嵌套.git；不复用归档内独立工程直接运行。
- 用户文档目录下原只读本地仓库（不在交付包内）仍为 feature/user-auth@7259d57 clean；最终目录本轮由本地文件整合产生，未改变该仓库。

## 2. 模块职责

| 模块 | 职责与关键边界 |
| --- | --- |
| backend/takeaway_backend/api.py | ok/api_error/api_methods/api_login_required/api_admin_required；统一 codes；管理员条件含活跃；不隐藏权限失败 |
| backend/takeaway_backend/middleware.py | /api未知异常日志并脱敏500，其他非API不吞 |
| accounts | User来自Django内置auth；注册/登录/退出/me/csrf；admin用户列表/详情/启停/stats；无密码哈希输出 |
| dishes | Category(name,sort_order) 1:N Dish(SET_NULL)；Tag M2M Dish；公开分页过滤、detail、分类/标签列表；admin CRUD白名单校验；PROTECT引用禁删；management seed_demo幂等 |
| orders | Order(user PROTECT, order_no unique, status,total_amount,收货信息,时间戳)；OrderItem(order CASCADE,dish PROTECT,名称/单价/小计快照,quantity,order+dish unique)；本人接口与admin动作；事务/行锁 |
| frontend/api | Axios withCredentials同源，ensureCsrf自动X-CSRFToken；401清缓存并派发过期事件；errorText统一后端message/errors；adminAuth仅缓存安全字段，以服务端me/is_admin核验 |
| frontend用户端 | Home真实列表、DishDetail、Cart(localStorage)、Register/Login、UserCenter、OrderList/Detail；无真实凭据写入存储 |
| frontend管理端 | AdminLogin、AdminLayout守卫、Dashboard真实统计、Dish/Category/Tag CRUD、Order展开/状态动作、User启停；无静默假按钮 |
| frontend/composables/useCart.js | 本地购物车state与存储；服务端仅接收ID数量并重新定价，不信任本地金额 |

## 3. 核心数据关系和状态

- Category 删除：Dish.category SET_NULL；保留菜品为未分类。Tag 删除：中间表 M2M 级联清除关联，Dish保留其他标签。Dish 删除：若被OrderItem引用则PROTECT阻止，建议下架；未被引用才可物理删除。
- Order不提供删除API；OrderItem保留快照名/单价/小计，历史不受菜品改价改名影响，数据库单价/小计与原菜品当前值解耦。
- 订单状态只允许服务端动作：pending→accepted(admin accept)→delivering(admin deliver)→completed(admin complete或本人confirm，仅delivering)；pending→cancelled(本人或admin cancel)。非法迁移40910，无任意PATCH status。
- 下单：校验请求白名单→原子事务锁定并读取当前上架菜品→Decimal逐项算小计、累计→生成唯一order_no→Order+OrderItem bulk创建→返回201 DTO。冲突重试仅针对订单号唯一冲突；未实现客户端幂等键。
- 管理写事务：目录写原子；删除冲突转换为业务409/40903；不泄露内部栈，状态异常/方法不允许/未知路由都有JSON错误。

## 4. 部署/运行现状

本地开发/演示：SQLite + Django runserver + Vite；无Docker、Redis、Celery、消息队列、对象存储、支付网关。生产化未实施，需要在后续单独决策反向代理、HTTPS、Cookie Secure、静态构建部署、数据库备份/并发、密钥托管、日志监控、限流与备份。
本机交付不包含backend/.venv及frontend/node_modules/dist或测试数据库。README/DEMO_GUIDE说明依赖安装、migrate、seed_demo和创建管理员；最终zip审核排除这些生成物。
## 5. 提前冲刺来源采用边界（2026-12-22 最后冲刺复核）

- **单一运行入口不变**：最终仍只运行 `backend/takeaway_backend` 与 `backend/apps/{accounts,dishes,orders}`、根 `frontend/src`；来源邵独立 config、郭 Mock store/占位路由、吕计划初稿均不形成第二运行工程或第二契约。
- **祁宁→菜品数据层**：Tag、Dish.tags、0002及模型/admin等与最终基线字节一致，已纳入真实目录与订单保护；公开/管理契约以最终统一 API 为准，旧视图/独立认证不覆盖。
- **裴安→前端界面层**：其最终 Vue 页面方向在最终前端保留/改造，Axios request 统一同源 Session/CSRF；移除 Mock 数据层/占位页，订单状态、标签、删除等改由真实后端驱动。
- **阮清→课程文档结构**：按需求、模块、数据库、安装、测试、问题与演示重写为 docs/course 和最终报告；初稿待补/计划旧技术栈不作为完成证据。负责人 baseline 的认证/订单/统一后端继续为技术主干。
- 来源审计与逐文件取舍见 [DELIVERY_INVENTORY.md](DELIVERY_INVENTORY.md)，最新验证见 [TEST_REPORT.md](../TEST_REPORT.md)。没有复制旧凭据或旧数据库副本；来源原件仍只读留存。