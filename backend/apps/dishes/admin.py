from django.contrib import admin

from .models import Category, Dish, Tag


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'sort_order')
    list_editable = ('sort_order',)
    search_fields = ('name',)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price', 'category', 'is_available', 'created_at')
    list_filter = ('is_available', 'category', 'tags')
    search_fields = ('name', 'description')
    list_editable = ('price', 'is_available')
    filter_horizontal = ('tags',)
