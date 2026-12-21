from django.contrib.auth.models import AbstractUser
from django.db import models

# 说明：
# 外卖系统里，用户通常需要「用户名、手机号、收货地址」等。
# Django 自带 User 已经包含 username/password/email 等基础字段。
# 建议做法：继承 AbstractUser 扩展一个 Customer 模型，加手机号等字段。
# 但「是否要自定义用户模型、什么时候切到自定义模型」需要和张文博统一，
# 因为一旦数据库建好再改动成本较高，所以这里先不落地，只留说明占位。
#
# 后续接入步骤（供参考，今天不执行）：
#   1. 在 config/settings.py 加  AUTH_USER_MODEL = 'apps.users.Customer'
#   2. 下面这个 Customer 模型取消注释
#   3. 重新 makemigrations / migrate
#
# class Customer(AbstractUser):
#     phone = models.CharField('手机号', max_length=11, blank=True, default='')
#     address = models.CharField('收货地址', max_length=255, blank=True, default='')
#
#     class Meta:
#         verbose_name = '顾客'
#         verbose_name_plural = verbose_name
