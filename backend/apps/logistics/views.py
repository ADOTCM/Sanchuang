from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from .models import LogisticsRecord, LogisticsEvent
from .serializers import LogisticsRecordSerializer


class LogisticsDetailView(APIView):
    """
    物流详情接口
    GET /api/logistics/{order_id}/ - 根据订单ID查询物流信息
    返回物流单号、当前状态、位置、预计到达时间等信息
    """
    permission_classes = [AllowAny]

    def get(self, request, order_id):
        try:
            logistics = LogisticsRecord.objects.get(order_id=order_id)
            serializer = LogisticsRecordSerializer(logistics)
            return Response(serializer.data)
        except LogisticsRecord.DoesNotExist:
            return Response(
                {'error': f'订单 {order_id} 的物流信息不存在'},
                status=status.HTTP_404_NOT_FOUND
            )


class LogisticsListView(APIView):
    """
    物流列表接口
    GET /api/logistics/ - 获取所有物流记录
    支持按状态筛选
    """
    permission_classes = [AllowAny]

    def get(self, request):
        queryset = LogisticsRecord.objects.all()
        status_filter = request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        serializer = LogisticsRecordSerializer(queryset, many=True)
        return Response({
            'count': queryset.count(),
            'results': serializer.data
        })


class LogisticsUpdateView(APIView):
    """
    物流状态更新接口
    PUT /api/logistics/{order_id}/update/ - 更新物流状态
    用于物流公司回传状态信息
    """
    permission_classes = [AllowAny]

    def put(self, request, order_id):
        try:
            logistics = LogisticsRecord.objects.get(order_id=order_id)
        except LogisticsRecord.DoesNotExist:
            return Response(
                {'error': '物流记录不存在'},
                status=status.HTTP_404_NOT_FOUND
            )

        new_status = request.data.get('status')
        current_location = request.data.get('current_location', '')

        if new_status:
            logistics.status = new_status
        if current_location:
            logistics.current_location = current_location
        logistics.save()

        # 记录物流事件
        event_desc = request.data.get('description', f'状态更新为：{logistics.get_status_display()}')
        LogisticsEvent.objects.create(
            logistics=logistics,
            event_time=__import__('django.utils.timezone', fromlist=['now']).now(),
            location=current_location or logistics.current_location,
            description=event_desc
        )

        return Response(LogisticsRecordSerializer(logistics).data)
