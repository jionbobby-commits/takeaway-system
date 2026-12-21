# 数据库资料入口

- 第一天的数据边界、种子说明与导入计划：[database 目录说明](../../database/README.md)。
- 两份第一天数据库设计是计划稿，公开化名副本见阮清的 DOCX 资料（仓库外原件不改）；当前没有已执行的业务表迁移。
- 祁宁独立工程真实模型：Category(name 唯一、sort_order)、Dish(name、price、category 可空 FK、description、image、is_available、created_at、updated_at)。主负责人工程尚未合入这些模型。
- 统一建议与迁移风险见 [第二天开发整合方案](../第二天开发整合方案.md)。SQLite 适合当前开发；是否改 MySQL 待负责人/教师确认，不在第二天默认引入。