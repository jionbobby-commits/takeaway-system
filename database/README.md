# database/：数据说明与第一天演示种子

## 公开仓库不放数据库文件

- 负责人主工程本地的 `db.sqlite3` 只含 Django 内置 auth/admin/contenttypes/sessions 等表，没有业务演示数据，不是交付源码，未上传。
- 邵国晖独立工程的 `db.sqlite3` 经只读核对：只有 `dishes_category` 2 条（热菜、饮料）和 `dishes_dish` 3 条（宫保鸡丁、可乐、酸辣汤），没有 `auth_user`、会话或管理员日志记录。原库不上传。

## day1-demo-data.json 是什么

这是用 Django `dumpdata dishes --indent 2` 从邵国晖演示库的副本只读导出的标准 fixture，体积 1148 字节。保留真实演示菜名/描述/价格和 `is_available`（酸辣汤为 false），不含用户口令、Token、密码、会话信息。它是归档种子，不是主工程现有数据库，也未自动载入。

内容：

- `dishes.category`：id=1 热菜（sort_order=1）、id=2 饮料（sort_order=2）。
- `dishes.dish`：id=1 宫保鸡丁，¥28.00，热菜，上架；id=2 可乐，¥5.00，饮料，上架；id=3 酸辣汤，¥15.00，热菜，下架。价格是两位小数字符串。
- 导出时模型 app_label 为 `dishes`；邵独立 app 是 `apps.dishes`，其默认 label 也是 `dishes`。若第二天合入主工程并保持该 label，fixture 可继续使用；若改了 app label，需重新生成并测试。

## 计划中的使用方式（尚未验证 loaddata）

在完成迁移的新 SQLite 测试库中，第二天负责人可试运行：

~~~powershell
cd backend
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py loaddata ../database/day1-demo-data.json
~~~

注意：当前主工程还没有 dishes app，立刻执行 loaddata 会失败。本次只验证了只读导出与 JSON 内容；载入、主工程合并和前后端联调属于第二天的实际运行任务，不能当作第一天已完成。