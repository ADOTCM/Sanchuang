from django.db import models
from apps.products.models import Product


class PredictionResult(models.Model):
    """
    AI 价格预测结果缓存模型
    存储 LSTM 模型的预测结果，避免重复计算
    """
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='predictions',
        verbose_name='产品'
    )
    prediction_date = models.DateField(verbose_name='预测日期')
    predicted_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='预测价格(元/kg)'
    )
    confidence = models.FloatField(verbose_name='置信度', default=0.9)
    lower_bound = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='置信区间下限'
    )
    upper_bound = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='置信区间上限'
    )
    model_version = models.CharField(
        max_length=50,
        default='lstm-v1.0',
        verbose_name='模型版本'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'prediction_results'
        verbose_name = '预测结果'
        verbose_name_plural = verbose_name
        ordering = ['prediction_date']
        unique_together = ['product', 'prediction_date', 'model_version']

    def __str__(self):
        return f'{self.product.name} {self.prediction_date}: ¥{self.predicted_price}'
