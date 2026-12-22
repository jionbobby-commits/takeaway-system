from django.db import models


class Category(models.Model):
    """菜品分类，例如：热菜、凉菜、主食、饮料。"""
    name = models.CharField('分类名称', max_length=50, unique=True)
    sort_order = models.IntegerField('排序', default=0, help_text='数字越小越靠前')

    class Meta:
        verbose_name = '菜品分类'
        verbose_name_plural = verbose_name
        ordering = ['sort_order', 'id']

    def __str__(self):
        return self.name


class Tag(models.Model):
    """标签，例如：辣、招牌、素食、新品。一道菜可以有多个标签。"""
    name = models.CharField('标签名称', max_length=50, unique=True)

    class Meta:
        verbose_name = '标签'
        verbose_name_plural = verbose_name
        ordering = ['id']

    def __str__(self):
        return self.name


class Dish(models.Model):
    """菜品，外卖系统里可被点选的一道菜。"""
    name = models.CharField('菜品名称', max_length=100)
    price = models.DecimalField('价格', max_digits=8, decimal_places=2)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='dishes',
        verbose_name='所属分类',
    )
    tags = models.ManyToManyField(
        Tag,
        blank=True,
        related_name='dishes',
        verbose_name='标签',
    )
    description = models.TextField('描述', blank=True, default='')
    image = models.CharField('图片地址', max_length=255, blank=True, default='')
    is_available = models.BooleanField('是否在售', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '菜品'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.name
