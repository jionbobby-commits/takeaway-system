# 数据库资料入口

## 第二天现状（2026-12-22）

- [第二天订单模型评审](第二天订单模型评审.md)：**提案，未实现**。没有 `apps.orders`、订单表或订单迁移；不改已有菜品模型。评审包含服务端定价、明细快照、状态机、幂等、待确认项及验收建议。
- 主后端当前实际只新增了 `accounts`（复用内置 User）与 `dishes` 应用；菜品模型从祁宁归档进入主工程，`Category(name 唯一、sort_order)`、`Dish(name、price、category 可空 FK、description、image、is_available、created_at、updated_at)` 字段未改。
- 已有迁移 `dishes.0001_initial` 已在本地忽略的 SQLite 库实际应用，Django 内置 auth/sessions 等也迁移；迁移文件是仓库交付，`db.sqlite3` 不提交。验收后真实库业务数据（用户/菜品/分类/临时 Session）已清空，只保留迁移结构与内置权限等表结构，无默认账号。
- 当前仍旧是 SQLite 开发基线；是否迁 MySQL 留待后续决定，第二天未引入。

## 第一天数据资料

- 第一天的数据边界、归档演示 fixture 与导入计划见 [database 目录说明](../../database/README.md)。归档种子不是主工程现有数据库，也未自动导入。
- 两份第一天数据库设计是计划稿，公开化名副本见阮清 DOCX 资料（仓库外原件不改）。
- 第一天两套工程差异与后续整合建议见 [第二天开发整合方案](../第二天开发整合方案.md)（历史审核稿；实际第二天实施见现行接口/评审文档）。
