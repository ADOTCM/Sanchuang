from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    扩展用户模型，支持多角色
    角色：cooperative（合作社）、buyer（采购商）、admin（管理员）
    """
    ROLE_CHOICES = [
        ('cooperative', '合作社'),
        ('buyer', '采购商'),
        ('admin', '管理员'),
    ]
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='cooperative',
        verbose_name='角色'
    )
    phone = models.CharField(max_length=20, blank=True, verbose_name='手机号')
    region = models.CharField(max_length=100, blank=True, verbose_name='所属产区')
    company = models.CharField(max_length=200, blank=True, verbose_name='公司名称')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'users'
        verbose_name = '用户'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.username} ({self.get_role_display()})'
