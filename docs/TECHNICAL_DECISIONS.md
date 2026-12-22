# 最终技术方案与决策（2026-12-22）

## 已生效决策

1. **后端纯 Django 6.1.4 原生 JsonResponse，不引 DRF/JWT**：课程第一天原生工程和第二天负责人/祁宁合并后的实现已统一在 `backend/takeaway_backend` 与 `backend/apps`，85项后端自动测试及139项真实 HTTP 断言通过；加依赖无必要。
2. **数据库保持 SQLite，不切 MySQL**：本机无外部数据库服务依赖，课程演示单机足够；金额用 Decimal，订单事务/行锁在支持范围内；生产数据库迁移是未来决策，不是已实现。
3. **认证用 Django Session + CSRF，不用 localStorage Token**：Cookie HttpOnly/SameSite Lax，前端只缓存安全用户字段，写请求 X-CSRFToken；注册、登录、角色由服务端判定。
4. **业务接口前缀 `/api/v1/`，统一 JSON envelope**：成功 `{code:0,message,data}`、错误 `{code,message,errors?}`；health 保留裸 JSON；未知 `/api/` 即使 DEBUG 也 JSON404；405 JSON带 Allow；5xx脱敏。
5. **代码归属单一**：`backend/apps/accounts` 管认证和后台用户/统计；`dishes` 管 Category/Dish/Tag 及种子命令；`orders` 管 Order/OrderItem/计价/状态机；`takeaway_backend` 放路由/配置/公共响应与异常中间件。前端唯一 `frontend/`。原成员归档保留在 `team-deliverables/`/`docs/history/`，运行不引用重复 Django 工程。
6. **权限在服务端**：is_admin=活跃且(staff或superuser)；管理 API 装饰器统一校验；用户订单查询按 user 过滤、他人订单返回404，不能靠前端隐藏路由；用户管理不可停用自己/非super修改super，订单动作仅状态机允许的前向迁移。
7. **订单服务端算价及快照**：POST只收dish_id/quantity及收货信息；逐项按数据库当前价 Decimal 计算，OrderItem保存名称/单价/小计快照，总价后端算并持久化。订单+明细原子事务，Order.order_no unique；菜品被引用PROTECT禁删→前台提示下架，分类删除SET_NULL，标签多对多删除只清关联。
8. **前端只走真实 API**：Vue3.5.48/Vue Router4.6.5/Axios1.22.0/Vite6.4.6；dev/preview同源代理，withCredentials，ensureCsrf自动写X-CSRFToken；无Mock开关，首页/详情/购物车/认证/订单/后台都真实联调。购物车只本地临时，不存用户数据库。
9. **继续用第一天成品作为公开仓库基线，第二天成果先在最终整合目录验收**：不覆盖原归档；本地Git不动是本次硬约束。最终整合目录无.git，方便交付/拷贝，但尚未成为新的Git提交。

## 与旧计划冲突的裁决

- 旧DOCX/草案计划DRF+SimpleJWT+MySQL+其他接口形状，未实际采用；以生效代码和 API_CONTRACT 为准，旧稿保留在 docs/api-design 与原始DOCX中仅供追溯。
- 第一天采用健康检查裸JSON保持兼容；业务响应后来统一 envelope；第一天三个公开 dishes/categories 接口已升级到 /api/v1/ 并加入 tags/分页/统一错误，不继续依赖祁宁独立工程旧 /api/dishes/ 路由。
- 第二天负责人原始分支的认证+菜品版本在首次评审时订单只是提案；最终整合新增 orders 模块并实现服务端状态机、后台管理订单、标签 CRUD，文档已标注真实节点与最终结果。
- `create_date`、备注等计划字段以当前模型为准；没有销量、评分、优惠、支付、库存等无后端字段的假数据。

## 验收优先级/仍需决定

用户需决定：是否接受最终整合目录作为第三天基线；GitHub Desktop阶段如何把变更整理为可合并分支并解决本地feature/user-auth与最终目录的分歧；是否仍保持SQLite/Session原生方案；第三天功能优先级（建议先正式E2E/安全加固/幂等，再考虑图片上传、评论、地址簿；不建议在课程范围内接入真实支付）；公开项目隐私命名继续沿用化名。


## 最后冲刺复核记录（2026-12-22，不改变决策）

- 三包审计后继续以现有可运行工程为唯一入口：祁宁最终数据层（Dish.tags/Category/Tag）保留在主 apps.dishes；裴安最终 Vue 源码只采纳与真实 API/Session 一致的界面部分，旧 Mock/localStorage 登录/假销量不采用；阮清初稿只用于课程材料大纲，重写内容以代码和实际测试为准。
- 复核未改变模型、数据库、接口契约、依赖或安全边界；不因成员文档中的早期 DRF/SimpleJWT/MySQL 计划改换已验证方案。原生 Django + Sqlite + Session/CSRF + 服务端计价/快照 + 角色校验仍是当前技术决策，详见最终交付盘点、API_CONTRACT 与最新复核测试记录。
