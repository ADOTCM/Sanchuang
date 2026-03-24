from django.db import models
from apps.trades.models import TradeOrder


class LogisticsRecord(models.Model):
    """
    物流追踪记录模型
    记录每笔订单的物流全链路信息
    """
    STATUS_CHOICES = [
        ('preparing', '备货中'),
        ('picked_up', '已揽收'),
        ('in_transit', '运输中'),
        ('arrived', '已到达'),
        ('delivered', '已签收'),
    ]

    order = models.OneToOneField(
        TradeOrder,
        on_delete=models.CASCADE,
        related_name='logistics',
        verbose_name='关联订单'
    )
    tracking_number = models.CharField(
        max_length=100,
        unique=True,
        verbose_name='物流单号'
    )
    carrier = models.CharField(
        max_length=100,
        default='新疆冷链物流',
        verbose_name='承运商'
    )
    origin = models.CharField(max_length=200, verbose_name='起点')
    destination = models.CharField(max_length=200, verbose_name='终点')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='preparing',
        verbose_name='物流状态'
    )
    current_location = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='当前位置'
    )
    estimated_arrival = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='预计到达时间'
    )
    actual_arrival = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='实际到达时间'
    )
    temperature = models.FloatField(
        null=True,
        blank=True,
        verbose_name='运输温度(℃)'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'logistics_records'
        verbose_name = '物流记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'物流{self.tracking_number} - {self.get_status_display()}'


class LogisticsEvent(models.Model):
    """
    物流事件记录
    记录物流过程中的每个节点事件
    """
    logistics = models.ForeignKey(
        LogisticsRecord,
        on_delete=models.CASCADE,
        related_name='events',
        verbose_name='物流记录'
    )
    event_time = models.DateTimeField(verbose_name='事件时间')
    location = models.CharField(max_length=200, verbose_name='事件地点')
    description = models.CharField(max_length=500, verbose_name='事件描述')
    operator = models.CharField(max_length=100, blank=True, verbose_name='操作人')

    class Meta:
        db_table = 'logistics_events'
        verbose_name = '物流事件'
        verbose_name_plural = verbose_name
        ordering = ['-event_time']

    def __str__(self):
        return f'{self.logistics.tracking_number} - {self.description}'
