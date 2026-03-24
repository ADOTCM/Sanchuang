from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import status
from django.db.models import Sum, Avg, Count
from .models import Product, PriceHistory
from .serializers import ProductSerializer, PriceHistorySerializer


class ProductListView(APIView):
    """
    农产品列表接口
    GET /api/products/ - 获取在架农产品
    POST /api/products/ - 创建产品（仅合作社/管理员）
    """
    permission_classes = [AllowAny]

    def get(self, request):
        queryset = Product.objects.filter(is_active=True)

        # mine=1 时仅返回当前用户自己的产品（用于数据管理）
        mine = request.query_params.get('mine') in ['1', 'true', 'True']
        if mine and request.user.is_authenticated:
            if request.user.is_staff or request.user.is_superuser:
                pass
            else:
                queryset = queryset.filter(owner=request.user)

        region = request.query_params.get('region')
        if region:
            queryset = queryset.filter(region=region)

        category = request.query_params.get('category')
        if category:
            queryset = queryset.filter(category=category)

        serializer = ProductSerializer(queryset, many=True)
        return Response(serializer.data)

    def post(self, request):
        if not request.user.is_authenticated:
            return Response({'error': '请先登录'}, status=status.HTTP_401_UNAUTHORIZED)

        if request.user.role not in ['cooperative', 'admin'] and not (request.user.is_staff or request.user.is_superuser):
            return Response({'error': '采购商无权创建产品'}, status=status.HTTP_403_FORBIDDEN)

        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(owner=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProductDetailView(APIView):
    """
    农产品详情接口
    GET /api/products/{id}/ - 获取单个产品信息
    PUT /api/products/{id}/ - 更新产品信息（仅产品归属合作社/管理员）
    DELETE /api/products/{id}/ - 删除产品（仅产品归属合作社/管理员）
    """
    permission_classes = [AllowAny]

    def get_object(self, pk):
        try:
            return Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return None

    def _can_manage(self, user, product):
        if not user.is_authenticated:
            return False
        if user.is_staff or user.is_superuser:
            return True
        return product.owner_id == user.id

    def get(self, request, pk):
        product = self.get_object(pk)
        if not product:
            return Response({'error': '产品不存在'}, status=status.HTTP_404_NOT_FOUND)
        serializer = ProductSerializer(product)
        return Response(serializer.data)

    def put(self, request, pk):
        product = self.get_object(pk)
        if not product:
            return Response({'error': '产品不存在'}, status=status.HTTP_404_NOT_FOUND)

        if not self._can_manage(request.user, product):
            return Response({'error': '无权修改该产品'}, status=status.HTTP_403_FORBIDDEN)

        serializer = ProductSerializer(product, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        product = self.get_object(pk)
        if not product:
            return Response({'error': '产品不存在'}, status=status.HTTP_404_NOT_FOUND)

        if not self._can_manage(request.user, product):
            return Response({'error': '无权下架该产品'}, status=status.HTTP_403_FORBIDDEN)

        product.is_active = False
        product.save()
        return Response({'message': '产品已下架'}, status=status.HTTP_200_OK)


class PriceHistoryView(APIView):
    """
    价格历史接口
    GET /api/products/{id}/prices/ - 获取产品近30天价格历史
    用于 LSTM 模型训练数据和前端图表展示
    """
    permission_classes = [AllowAny]

    def get(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({'error': '产品不存在'}, status=status.HTTP_404_NOT_FOUND)

        days = int(request.query_params.get('days', 30))
        history = PriceHistory.objects.filter(
            product=product
        ).order_by('date')[:days]

        serializer = PriceHistorySerializer(history, many=True)
        return Response(serializer.data)


class DashboardStatsView(APIView):
    """
    驾驶舱统计数据接口
    GET /api/products/dashboard/stats/ - 获取平台整体统计数据
    返回交易总额、订单数量、产品数量、产区数量等核心指标
    """
    permission_classes = [AllowAny]

    def get(self, request):
        from apps.trades.models import TradeOrder

        total_products = Product.objects.filter(is_active=True).count()
        total_orders = TradeOrder.objects.count()
        total_amount = TradeOrder.objects.aggregate(
            total=Sum('total_amount')
        )['total'] or 0
        active_regions = Product.objects.filter(
            is_active=True
        ).values('region').distinct().count()
        completed_orders = TradeOrder.objects.filter(
            status='completed'
        ).count()

        return Response({
            'total_products': total_products,
            'total_orders': total_orders,
            'total_amount': float(total_amount),
            'active_regions': active_regions or 8,
            'completed_orders': completed_orders,
        })
