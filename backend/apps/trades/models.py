from django.db import models
from apps.users.models import User
from apps.products.models import Product


class TradeOrder(models.Model):
    """
    交易订单模型
    记录买卖双方的撮合交易信息
    """
    STATUS_CHOICES = [
        ('pending', '待确认'),
        ('confirmed', '已确认'),
        ('shipping', '配送中'),
        ('completed', '已完成'),
        ('cancelled', '已取消'),
    ]

    buyer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='buy_orders',
        verbose_name='采购方'
    )
    seller = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sell_orders',
        verbose_name='供应方'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        verbose_name='产品'
    )
    quantity = models.IntegerField(verbose_name='数量(kg)')
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='成交单价(元/kg)'
    )
    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name='总金额(元)'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='状态'
    )
    remark = models.TextField(blank=True, verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'trade_orders'
        verbose_name = '交易订单'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'订单#{self.id} {self.product.name} {self.quantity}kg'

    def save(self, *args, **kwargs):
        # 自动计算总金额
        if self.quantity and self.price:
            self.total_amount = self.quantity * self.price
        super().save(*args, **kwargs)
