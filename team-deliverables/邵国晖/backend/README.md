# 外卖点餐系统（后端）

基于 Python + Django 开发的外卖点餐系统后端。

## 团队成员

| 姓名 | 职责 |
|------|------|
| 张文博 | 项目负责人，整体架构 + 后端核心 |
| 邵国晖 | 后端开发 |
| 吕典 | 项目文档 |
| 郭成祖 | 前端 |

## 环境要求

- Python 3.14+
- Django 6.1.4

## 快速启动

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 初始化数据库（首次运行）

```bash
python manage.py migrate
```

### 3. 启动开发服务器

```bash
python manage.py runserver
```

浏览器访问：<http://127.0.0.1:8000/>

### 4. 创建管理员账号（可选，用于后台管理菜品）

```bash
python manage.py createsuperuser
```

后台地址：<http://127.0.0.1:8000/admin/>

## 项目结构

```
food_delivery/
├── manage.py            # Django 总开关
├── requirements.txt     # 依赖清单
├── db.sqlite3           # SQLite 数据库（自动生成）
├── config/              # 项目配置（张文博负责核心配置）
│   ├── settings.py      # 项目设置
│   ├── urls.py          # 总路由（分发到各 App）
│   └── ...
└── apps/                # 业务 App
    ├── users/           # 用户模块（预留）
    ├── dishes/          # 菜品模块（已实现）
    └── orders/          # 订单模块（预留）
```

## 已实现的接口（菜品查询 API）

基地址：`http://127.0.0.1:8000`

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/dishes/` | 菜品列表，支持筛选 |
| GET | `/api/dishes/<id>/` | 菜品详情 |
| GET | `/api/categories/` | 分类列表 |

### 菜品列表的查询参数

| 参数 | 说明 | 示例 |
|------|------|------|
| `category_id` | 按分类 ID 筛选 | `?category_id=1` |
| `keyword` | 按菜名模糊搜索 | `?keyword=鸡` |
| `available` | 1=只查在售，0=只查下架 | `?available=1` |

### 返回格式

```json
{
  "code": 0,
  "message": "ok",
  "data": [ ... ]
}
```

- `code` 为 0 表示成功；非 0 表示失败（如 404 菜品不存在）。
- `data` 是具体的菜品数据。

## 运行测试

```bash
python manage.py test apps.dishes
```

## 说明

- 用户（users）、订单（orders）模块目前只做了结构预留，业务逻辑待后续开发。
- 数据库默认使用 SQLite，零配置即可运行。
