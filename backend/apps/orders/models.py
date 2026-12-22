from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.dishes.models import Dish


class Order(models.Model):
    PENDING = 'pending'
    ACCEPTED = 'accepted'
    DELIVERING = 'delivering'
    COMPLETED = 'completed'
    CANCELLED = 'cancelled'
    STATUS_CHOICES = [
        (PENDING, '待接单'),
        (ACCEPTED, '已接单'),
        (DELIVERING, '配送中'),
        (COMPLETED, '已完成'),
        (CANCELLED, '已取消'),
    ]

    order_no = models.CharField('订单号', max_length=32, unique=True, db_index=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='orders', verbose_name='下单用户')
    status = models.CharField('订单状态', max_length=16, choices=STATUS_CHOICES, default=PENDING, db_index=True)
    total_amount = models.DecimalField('订单总金额', max_digits=10, decimal_places=2, default=Decimal('0.00'))
    recipient = models.CharField('收货人', max_length=50)
    phone = models.CharField('收货电话', max_length=30)
    address = models.CharField('收货地址', max_length=255)
    remark = models.CharField('订单备注', max_length=500, blank=True, default='')
    created_at = models.DateTimeField('下单时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    accepted_at = models.DateTimeField('接单时间', null=True, blank=True)
    delivering_at = models.DateTimeField('配送时间', null=True, blank=True)
    completed_at = models.DateTimeField('完成时间', null=True, blank=True)
    cancelled_at = models.DateTimeField('取消时间', null=True, blank=True)

    class Meta:
        verbose_name = '订单'
        verbose_name_plural = verbose_name
        ordering = ['-created_at', '-id']

    def __str__(self):
        return self.order_no


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name='所属订单')
    dish = models.ForeignKey(Dish, on_delete=models.PROTECT, related_name='order_items', verbose_name='菜品')
    dish_name = models.CharField('菜品名称快照', max_length=100)
    unit_price = models.DecimalField('单价快照', max_digits=8, decimal_places=2)
    quantity = models.PositiveSmallIntegerField('数量')
    subtotal = models.DecimalField('小计', max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = '订单明细'
        verbose_name_plural = verbose_name
        ordering = ['id']
        constraints = [models.UniqueConstraint(fields=['order', 'dish'], name='unique_order_dish')]

    def __str__(self):
        return f'{self.order.order_no} / {self.dish_name} x{self.quantity}'
