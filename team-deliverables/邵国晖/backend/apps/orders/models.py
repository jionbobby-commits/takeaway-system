from django.db import models

# 说明：
# 订单模块通常需要「订单(Order)」和「订单明细(OrderItem)」两张表。
# 一张订单可以包含多道菜，所以是「一对多」关系。
# 因为订单要关联「用户」和「菜品」，这两块分别是 users 和 dishes 负责，
# 为避免前期设计不合理导致返工，今天先留占位说明，等和张文博对齐后再落地。
#
# 后续接入步骤（供参考，今天不执行）：
#   1. 定义 Order（关联用户、总价、状态、下单时间）
#   2. 定义 OrderItem（关联 Order 和 Dish、数量、单价）
#   3. makemigrations / migrate
#   4. 在 apps/orders/urls.py 编写订单相关接口，并在 config/urls.py 里 include
