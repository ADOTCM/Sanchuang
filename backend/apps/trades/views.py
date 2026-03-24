from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .models import TradeOrder
from .serializers import TradeOrderSerializer, TradeOrderCreateSerializer


class TradeOrderListView(APIView):
    """
    交易订单列表接口
    GET /api/trades/ - 获取当前用户可见订单
    POST /api/trades/ - 创建新订单（仅采购商）
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.is_staff or request.user.is_superuser:
            queryset = TradeOrder.objects.all()
        elif request.user.role == 'buyer':
            queryset = TradeOrder.objects.filter(buyer=request.user)
        elif request.user.role == 'cooperative':
            queryset = TradeOrder.objects.filter(seller=request.user)
        else:
            queryset = TradeOrder.objects.none()

        status_filter = request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        serializer = TradeOrderSerializer(queryset, many=True)
        return Response({
            'count': queryset.count(),
            'results': serializer.data
        })

    def post(self, request):
        serializer = TradeOrderCreateSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            order = serializer.save()
            return Response(
                TradeOrderSerializer(order).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TradeOrderDetailView(APIView):
    """
    交易订单详情接口
    GET /api/trades/{id}/ - 获取订单详情（仅买方/卖方/管理员）
    PUT /api/trades/{id}/ - 更新订单状态
    """
    permission_classes = [IsAuthenticated]

    def get_object(self, pk):
        try:
            return TradeOrder.objects.get(pk=pk)
        except TradeOrder.DoesNotExist:
            return None

    def _can_view(self, user, order):
        if user.is_staff or user.is_superuser:
            return True
        return order.buyer_id == user.id or order.seller_id == user.id

    def get(self, request, pk):
        order = self.get_object(pk)
        if not order:
            return Response({'error': '订单不存在'}, status=status.HTTP_404_NOT_FOUND)
        if not self._can_view(request.user, order):
            return Response({'error': '无权查看该订单'}, status=status.HTTP_403_FORBIDDEN)

        serializer = TradeOrderSerializer(order)
        return Response(serializer.data)

    def put(self, request, pk):
        order = self.get_object(pk)
        if not order:
            return Response({'error': '订单不存在'}, status=status.HTTP_404_NOT_FOUND)
        if not self._can_view(request.user, order):
            return Response({'error': '无权操作该订单'}, status=status.HTTP_403_FORBIDDEN)

        new_status = request.data.get('status')
        if new_status not in dict(TradeOrder.STATUS_CHOICES):
            return Response({'error': '无效的订单状态'}, status=status.HTTP_400_BAD_REQUEST)

        # 关键规则：接单/发货仅卖方（合作社）或管理员
        if new_status in ['confirmed', 'shipping']:
            if not (request.user.is_staff or request.user.is_superuser or order.seller_id == request.user.id):
                return Response({'error': '仅卖方可进行接单/发货操作'}, status=status.HTTP_403_FORBIDDEN)

        order.status = new_status
        order.save()
        return Response(TradeOrderSerializer(order).data)
