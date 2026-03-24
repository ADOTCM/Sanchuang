from django.db import models
from django.conf import settings


class Product(models.Model):
    """
    农产品数据模型
    记录新疆各产区农产品的基本信息和当前价格
    """
    CATEGORY_CHOICES = [
        ('fruit', '水果'),
        ('vegetable', '蔬菜'),
        ('grain', '粮食'),
        ('livestock', '畜牧'),
        ('dryfruit', '干果'),
    ]
    name = models.CharField(max_length=100, verbose_name='产品名称')
    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        verbose_name='品类'
    )
    region = models.CharField(max_length=100, verbose_name='产区')
    current_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='当前价格(元/kg)'
    )
    stock = models.IntegerField(default=0, verbose_name='库存(kg)')
    unit = models.CharField(max_length=20, default='kg', verbose_name='单位')
    description = models.TextField(blank=True, verbose_name='产品描述')
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='owned_products',
        verbose_name='归属合作社'
    )
    is_active = models.BooleanField(default=True, verbose_name='是否上架')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'products'
        verbose_name = '农产品'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} ({self.region})'


class PriceHistory(models.Model):
    """
    历史价格记录模型
    用于存储每日价格快照，支持 LSTM 价格预测
    """
    SOURCE_CHOICES = [
        ('market', '市场数据'),
        ('platform', '平台成交'),
        ('manual', '人工录入'),
    ]
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='price_history',
        verbose_name='产品'
    )
    date = models.DateField(verbose_name='日期')
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='价格(元/kg)'
    )
    volume = models.IntegerField(default=0, verbose_name='成交量(kg)')
    source = models.CharField(
        max_length=20,
        choices=SOURCE_CHOICES,
        default='market',
        verbose_name='数据来源'
    )

    class Meta:
        db_table = 'price_history'
        verbose_name = '价格历史'
        verbose_name_plural = verbose_name
        ordering = ['-date']
        unique_together = ['product', 'date']

    def __str__(self):
        return f'{self.product.name} {self.date}: ¥{self.price}'
