from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Product, PriceHistory

User = get_user_model()


class ProductSerializer(serializers.ModelSerializer):
    """
    农产品序列化器
    将 Product 模型转换为 JSON 格式，支持前端展示
    """
    category_display = serializers.CharField(
        source='get_category_display',
        read_only=True
    )
    owner_name = serializers.CharField(source='owner.username', read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'category', 'category_display',
            'region', 'current_price', 'stock', 'unit',
            'description', 'owner', 'owner_name', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'owner', 'owner_name', 'created_at', 'updated_at']


class PriceHistorySerializer(serializers.ModelSerializer):
    """
    历史价格序列化器
    用于返回价格历史数据，支持 LSTM 模型训练和前端图表展示
    """
    class Meta:
        model = PriceHistory
        fields = ['id', 'product', 'date', 'price', 'volume', 'source']
        read_only_fields = ['id']
