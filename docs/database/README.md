# 数据库资料入口（最终整合状态）

> 历史：下方“第二天现状”在7259d57节点时订单仍是提案；最终整合已实现订单。现行为准以根 README、docs/API_CONTRACT.md、TEST_REPORT.md。

- 最终 backend/apps/orders：Order/OrderItem 与 orders.0001 已迁移。Order状态/归属/总金额/收货信息/时间戳，OrderItem保存dish_name/unit_price/quantity/subtotal快照及dish PROTECT。detail见 ../API_CONTRACT.md。
- dishes 多标签已生效：Tag、Dish.tags、dishes.0002，原Category/Dish字段沿用；Category删SET_NULL，Tag删清M2M，被订单引用Dish不可删应下架。
- 已实现的模型和迁移基于SQLite最终本地库；用户/订单/库存等实际表不含种子账号。seed_demo只写5菜3类3标签演示目录，不建用户/订单。
- 旧评审文档 [第二天订单模型评审](第二天订单模型评审.md) 保留为当时的提案历史；其中的幂等、数据库约束等建议不全是最终实现，详见KNOWN_ISSUES。

## 更早资料

- [第一天数据说明](../../database/README.md)：演示fixture/归档，不是最终SQLite数据库副本。
- [第一天整合方案](../第二天开发整合方案.md) 是历史审核建议。


## 最后冲刺复核

- 本轮只读审计三份成员最终包并重跑主项目，不改模型/迁移。实际表/关系/约束/快照请结合 [课程数据库设计](../course/03-数据库设计.md) 与 [API_CONTRACT](../API_CONTRACT.md)。
- 最终目录 backend/db.sqlite3 是干净种子菜单库（5菜/3类/3标签、0用户、0订单），本机保留供演示且不入 ZIP；任何测试库不入交付包。来源/采用边界见 [DELIVERY_INVENTORY](../DELIVERY_INVENTORY.md)。
