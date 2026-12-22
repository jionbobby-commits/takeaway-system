# 外卖点餐系统 · 最终统一 API 契约（v2）

> 基线：2026-12-22“最终整合项目”backend 实际代码。旧 `docs/api-design/` 为历史，本文件与 `docs/api/README.md` 为当前联调入口。

## 1. 通用约定

- 基址本地 `http://127.0.0.1:8000`；前端经同源 `/api` Vite 代理调用。业务数据路径为 `/api/v1/`；`/api/health/` 保留 `{"status":"ok","message":"Takeaway System Backend Running"}`，是唯一不使用统一封装的接口。
- 请求/响应 JSON 字段小写 snake_case；金额为两位小数字符串（Decimal，不使用浮点）；时间为 UTC ISO8601 并以 Z 结尾；空值为 null。
- 成功：`{"code":0,"message":"ok","data":...}`；201 创建、204 不用于本 API。错误：`{"code":40001,"message":"…","errors":{"field":["…"]}}`，`errors` 仅字段错误时出现。
- 错误码：40001 参数/业务校验失败；40100 未登录或账号不可用；40101 用户名或密码错误；40300 需要管理员；40301 CSRF 校验失败；40400 API 路由不存在；40401 菜品不存在；40402 分类不存在；40403 标签不存在；40405 用户不存在；40410 订单不存在（含非本人订单）；40501 方法不允许；40901 用户名已存在；40902 分类名已存在；40903 菜品被订单引用；40904 标签名已存在；40910 订单状态不允许该操作；50001 服务端异常（脱敏）。
- 405 响应带 `Allow` 头；未知 `/api/` 即使 DEBUG=True 也返回 JSON 404/40400（业务 `/api/v1/` 未知路径同样是该错误）。
- 分页参数 `page` 默认1、正整数；`page_size` 默认10、范围1..100。列表 `data={"items":[...],"total":整数,"page":整数,"page_size":整数}`。非法值一般 40001，并在 `errors` 指出字段。
- 认证为 Django Session Cookie（HttpOnly、SameSite=Lax），无 JWT/Token 字段。所有不安全的写请求需要 Cookie `csrftoken` 对应的 `X-CSRFToken` 头，且浏览器以同源凭证携带 Cookie。先 GET `/api/v1/auth/csrf/` 取得 CSRF Cookie；注册、登录、退出及管理写请求都需该头。
- CSRF 校验先于未登录判断的地方可能对匿名写返回 403/40301；取得 CSRF 后匿名受保护访问为 401/40100。CORS 未启用，建议同源代理。错误字段只做 UI 提示，不得绕过后端授权。

## 2. 认证与角色接口

| 方法 | 路径 | 权限 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/v1/auth/csrf/` | 公开 | 设置 CSRF Cookie，`data.csrf_token` 同值（只用于写请求头） |
| POST | `/api/v1/auth/register/` | 公开+CSRF | 请求仅 `username,password`；201 创建普通用户，不自动登录；响应 data 仅 `id,username,is_admin`。重复 409/40901；弱密/缺字段/非字符串 400/40001。提权字段被忽略，不接受客户端角色。 |
| POST | `/api/v1/auth/login/` | 公开+CSRF | `{username,password}`；成功 200 `data={"id","username","is_admin"}`，Session 登录并轮换 CSRF；失败统一 401/40101 `用户名或密码错误`；停用账号不可登录。 |
| POST | `/api/v1/auth/logout/` | 已登录+CSRF | 注销 Session，`data:null`；缺 CSRF 403/40301；退出后 me 401。 |
| GET | `/api/v1/auth/me/` | 已登录 | `data={"id","username","is_admin"}`；未登录 401/40100。密码哈希永不在响应。 |

管理员判定：`is_authenticated and is_active and (is_staff or is_superuser)`；普通注册永远不是管理员。管理员在 Django 本机创建：backend 目录执行 `.venv\Scripts\python.exe manage.py createsuperuser`。

## 3. 公开目录接口（GET，无需登录）

### GET `/api/v1/dishes/`

查询参数（均可选）：`page,page_size,category_id,tag_id,keyword,is_available,sort`。`category_id/tag_id` 必须为正整数，仅作筛选，未知 ID 返回空列表；`keyword` 去空格后按名称包含，大小写不敏感；`is_available` 仅 `true|false` 字符串；`sort` 可 `default|price_asc|price_desc`，默认按 `-created_at,-id`。**不传 is_available 时包含下架菜品；首页显式传 `is_available=true`。**

菜品 DTO 示例：

```json
{"code":0,"message":"ok","data":{"items":[{"id":5,"name":"南瓜小米粥","price":"6.00","category_id":3,"category_name":"素食轻食","description":"软糯南瓜与小米熬煮的暖胃粥。","image":"","is_available":true,"tags":[{"id":2,"name":"素食"}],"created_at":"2026-12-22T12:15:10.000000Z","updated_at":"2026-12-22T12:15:10.000000Z"}],"total":5,"page":1,"page_size":10}}
```

- `GET /api/v1/dishes/{id}/`：DTO `data` 直接为菜品对象；不存在 404/40401。
- `GET /api/v1/categories/`：分页，item `{"id","name","sort_order"}`，按 sort_order,id；包括未关联菜品的分类，供筛选和后台使用。
- `GET /api/v1/tags/`：分页，item `{"id","name"}`，按 id；支持 `page,page_size`。
- 公开只读集合路径若用 POST 等返回 405/40501 并说明 Allow；管理写权限不因 GET 的 csrf_exempt 而放开。

## 4. 管理员目录接口

全部 `/api/v1/admin/...` 要求登录管理员；匿名 401/40100，已登录非管理员 403/40300。写 POST/PATCH/DELETE 还需 `X-CSRFToken`（缺失 403/40301，且不写入）；仅 GET 列表/详情/统计不要求 CSRF。

| 资源 | 路径与方法 | 可写字段/语义 |
| --- | --- | --- |
| 菜品 | GET/POST `/api/v1/admin/dishes/`；GET/PATCH/DELETE `/api/v1/admin/dishes/{id}/` | POST 必填 name,price；可选 category_id,description,image,is_available,tag_ids。PATCH 为部分更新，空对象 400/40001；不能修改未知字段。 |
| 分类 | GET/POST `/api/v1/admin/categories/`；GET/PATCH/DELETE `/api/v1/admin/categories/{id}/` | name（必填新增，唯一，strip 非空≤50）；sort_order 整数 0..1000000，默认0；重名40902。删除分类 SET_NULL，菜品保留且 category_id/category_name 为 null；分类40402。 |
| 标签 | GET/POST `/api/v1/admin/tags/`；GET/PATCH/DELETE `/api/v1/admin/tags/{id}/` | name 必填唯一≤50，重名40904；值非字符串/仅空白400；删除解除 M2M 关联，菜品及其他标签保留；标签40403。 |

菜品可写字段细节：`name` 非空字符串去首尾空白≤100；`price` 必填，不得 bool，允许字符串/整数/有限浮点转 Decimal，范围 `0 <= price < 1000000.00` 且最多两位小数，成功响应统一两位字符串；`category_id` 为 null 或存在的正整数；`description` 字符串去空白≤2000；`image` 字符串≤255（只保存 URL 或路径，不上传）；`is_available` 严格布尔；`tag_ids` 数组≤100、每项正整数且不重复、全部真实存在。未知字段、错误类型/越界返回400/40001并带 errors；PATCH 全部或全不改，禁止空对象。

- 新增成功 201，响应 `data` 是完整菜品/分类/标签 DTO；编辑成功 200 完整 DTO；删除成功 200 `{"id":被删除id}`。
- 删除未被引用菜品成功；被 OrderItem 引用返回409/40903：message「菜品已被订单引用，不能删除，请改为下架」，errors.id 提示引用订单。应通过 PATCH `is_available:false` 下架。
- 分类 DTO `{"id","name","sort_order"}`；标签 DTO `{"id","name"}`；菜品 DTO 同公开结构的完整字段含 `tags` 数组，时间 UTC Z。
- 管理员列表支持可选 `page/page_size`；菜品条件同公开 filter；标签通常一次分页；分类按 sort_order,id。若请求体 JSON 不是对象、字段类型不符、多写未知字段，返回400/40001。

### 管理员用户与统计

- `GET /api/v1/admin/stats/`：`data` 含 `dishes,categories,tags,orders,users,pending_orders` 实时 count。
- `GET /api/v1/admin/users/?page=&page_size=&keyword=`：安全 DTO `id,username,is_active,is_admin,is_staff,is_superuser,date_joined`，不含密码哈希/token；keyword 按用户名包含。
- `GET /api/v1/admin/users/{id}/` 详情安全 DTO；`PATCH` 仅接受 `{"is_active":布尔}`，必须为 bool 且不能把当前登录账号停用（400/40001），非 superuser 不能修改 superuser 账号（403/40300）。用户不存在40405。

## 5. 用户订单接口（本人）

所有路径需要登录；POST 需要 CSRF。订单只允许属于 request.user，管理员角色不意味着能通过用户接口读取别人订单；管理员使用 `/api/v1/admin/orders/`。

### 创建 POST `/api/v1/orders/`

请求体只允许 `items,recipient,phone,address,remark`（未知顶层字段拒绝）：

```json
{"items":[{"dish_id":5,"quantity":2},{"dish_id":1,"quantity":1}],"recipient":"课程演示同学","phone":"13800000000","address":"校园演示地址 A 栋 101","remark":"少辣"}
```

- items 非空数组≤50；每项仅 `dish_id,quantity`，都是整数且非 bool；dish_id>0；quantity 1..99；同一 dish_id 不重复。recipient≤50非空；phone 匹配 `^[0-9+\- ]{6,20}$`；address≤255非空；remark≤500可为空。
- 后端只按数据库当前 Dish.price × quantity 逐项 Decimal 计算，total_amount 由后端产生；不在白名单里的 total_amount、unit_price 等客户端金额会造成400/40001。菜品不存在/下架、字段非法返回400/40001和errors（字段 items 等）。累计总价必须 < 100000000.00。
- 成功201：message「下单成功」，`data` 完整订单；新订单 status=pending，所属当前 user；创建订单与 snapshots 同一 transaction.atomic，订单号 `TK+本地时间yyyyMMddHHmmss+6位随机hex大写`，冲突最多重试5次。未做幂等键，重复提交可能产生多单。

订单 DTO：

```json
{"id":5,"order_no":"TK20261222203507B94546","user_id":4,"username":"student_ui_cf4342","status":"pending","total_amount":"36.80","recipient":"课程演示同学","phone":"13800000000","address":"校园演示地址 A 栋 101","remark":"少辣","created_at":"…Z","updated_at":"…Z","accepted_at":null,"delivering_at":null,"completed_at":null,"cancelled_at":null,"items":[{"id":1,"dish_id":5,"dish_name":"南瓜小米粥","unit_price":"6.00","quantity":2,"subtotal":"12.00"}]}
```

OrderItem 保存 `dish_name`、`unit_price`、`subtotal` 快照；以后菜品改名/改价/下架不会改变历史订单。展示时以 Decimal 字符串计算，不使用 JS 浮点作最终金额。

- `GET /api/v1/orders/?status=&page=&page_size=`：仅当前用户订单，按 -created_at,-id；可选合法 status（pending/accepted/delivering/completed/cancelled）过滤，非法400/40001；分页。
- `GET /api/v1/orders/{id}/`：仅本人，否则或不存在统一404/40410「订单不存在」；data完整订单。
- `POST /api/v1/orders/{id}/cancel/`：无请求体；仅本人 pending → cancelled，写 cancelled_at；其它状态409/40910「订单状态不允许该操作」。
- `POST /api/v1/orders/{id}/confirm/`：无请求体；仅本人 delivering → completed，写 completed_at；其它状态409/40910。
- 用户 GET/DELETE 订单集合按路由405；不存在任意删除订单 API。用户写请求仍需要 CSRF；被修改后立即以数据库状态为准。

## 6. 管理员订单接口与状态机

- `GET /api/v1/admin/orders/?status=&keyword=&page=&page_size=`：可查看全部订单含 items；status 合法枚举；keyword 匹配订单号/用户名/收货人/电话；分页。
- `GET /api/v1/admin/orders/{id}/`：完整 DTO；不存在404/40410。
- `POST /api/v1/admin/orders/{id}/accept/`：只允许 pending→accepted，写 accepted_at；message 已接单。
- `POST /api/v1/admin/orders/{id}/deliver/`：只允许 accepted→delivering，写 delivering_at；message 已开始配送。
- `POST /api/v1/admin/orders/{id}/complete/`：只允许 delivering→completed，写 completed_at；message 订单已完成。
- `POST /api/v1/admin/orders/{id}/cancel/`：只允许 pending→cancelled，写 cancelled_at；message 订单已取消。已接单后用户与管理员均不能通过取消接口取消。

允许路径：`pending → accepted → delivering → completed`；`pending → cancelled`；`delivering → completed` 也可由本人调用用户 confirm。非法跳转、回退、重复完成/取消、accepted 后取消 → 409/40910，无状态变化。动作接口使用 POST、需管理员+CSRF、事务+select_for_update，不提供任意 PATCH status。订单不可删除，菜品被订单明细引用受 PROTECT。

## 7. 联调示例（PowerShell 本地）

```powershell
curl.exe -c cookies.txt http://127.0.0.1:8000/api/v1/auth/csrf/
# 读取 cookies.txt 的 csrftoken 值作为 $token；前端由 Axios ensureCsrf 自动发 X-CSRFToken
curl.exe -b cookies.txt -c cookies.txt -H "X-CSRFToken: $token" -H "Content-Type: application/json" -d '{"username":"my_user","password":"自己设定的强密码"}' http://127.0.0.1:8000/api/v1/auth/login/
curl.exe -b cookies.txt "http://127.0.0.1:8000/api/v1/orders/?status=pending&page=1&page_size=10"
```

前端 Axios 设置 `withCredentials: true`；先问 `/auth/csrf/`，写请求统一带 `X-CSRFToken`；收到401会清理本地缓存的用户信息并通知界面。浏览器的 `localStorage.waimai_user` 只是安全字段缓存，不是认证凭证；鉴权只看 Django Session。购物车 `localStorage.takeaway_cart` 仅 dishId/name/emoji/color/price/quantity 列表，不进数据库、不携带价格参与服务端结算。

## 8. 已确认不包含的接口

支付/退款/发票、优惠券、库存、评论、收藏、地址簿、找回密码/短信/邮箱验证、菜品图片上传、标签颜色/启停、审计日志、运营/系统设置、WebSocket 推送均未实现。不得在联调中依赖或伪造这些能力。


## 9. 最后冲刺复核（2026-12-22）

- 本契约对应当前最终整合项目 backend/ 的生效路由与模型；提前冲刺三包的独立接口/字段差异不覆盖本契约。最终统一响应/权限/金额快照/订单归属约定未变，本轮未改运行源码或依赖。
- 复核实测：85 项 Django 自动测试通过；隔离一次性 SQLite 库的真实 HTTP 断言 139/139 通过，覆盖认证、RBAC、目录 CRUD、订单状态机、快照与引用保护。真实 Chrome 截图证据来自同一最终基线。字段请以本文件为准，不再实现的支付/退款等仍不在契约中。
