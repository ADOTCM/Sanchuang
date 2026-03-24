from rest_framework import serializers
from .models import TradeOrder
from apps.products.serializers import ProductSerializer


class TradeOrderSerializer(serializers.ModelSerializer):
    """
    交易订单序列化器
    序列化订单数据，包含关联的买卖方和产品信息
    """
    buyer_name = serializers.CharField(source='buyer.username', read_only=True)
    seller_name = serializers.CharField(source='seller.username', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_region = serializers.CharField(source='product.region', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = TradeOrder
        fields = [
            'id', 'buyer', 'buyer_name', 'seller', 'seller_name',
            'product', 'product_name', 'product_region',
            'quantity', 'price', 'total_amount',
            'status', 'status_display', 'remark',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'total_amount', 'created_at', 'updated_at']


class TradeOrderCreateSerializer(serializers.ModelSerializer):
    """
    创建订单序列化器
    用于处理新订单的创建请求
    """
    class Meta:
        model = TradeOrder
        fields = ['buyer', 'seller', 'product', 'quantity', 'price', 'remark']
        extra_kwargs = {
            'buyer': {'required': False},
        }

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError('数量必须大于0')
        return value

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError('价格必须大于0')
        return value

    def validate(self, attrs):
        request = self.context.get('request')
        product = attrs.get('product')
        buyer = attrs.get('buyer')
        seller = attrs.get('seller')

        if request and request.user.is_authenticated:
            # 订单创建者必须是采购商，且 buyer 必须是自己
            if request.user.role != 'buyer' and not (request.user.is_staff or request.user.is_superuser):
                raise serializers.ValidationError('仅采购商可创建订单')
            if not (request.user.is_staff or request.user.is_superuser):
                attrs['buyer'] = request.user

        if buyer and buyer.role != 'buyer' and not (buyer.is_staff or buyer.is_superuser):
            raise serializers.ValidationError('买方必须是采购商')

        if seller and seller.role != 'cooperative' and not (seller.is_staff or seller.is_superuser):
            raise serializers.ValidationError('卖方必须是合作社')

        if product and product.owner_id and seller and product.owner_id != seller.id:
            raise serializers.ValidationError('卖方与产品归属不一致')

        return attrs
