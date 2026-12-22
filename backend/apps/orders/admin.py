from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('dish', 'dish_name', 'unit_price', 'quantity', 'subtotal')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_no', 'user', 'status', 'total_amount', 'recipient', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('order_no', 'recipient', 'phone', 'user__username')
    readonly_fields = ('order_no', 'user', 'total_amount', 'recipient', 'phone', 'address', 'remark', 'accepted_at', 'delivering_at', 'completed_at', 'cancelled_at', 'created_at', 'updated_at')
    inlines = [OrderItemInline]
