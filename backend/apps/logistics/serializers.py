from rest_framework import serializers
from .models import LogisticsRecord, LogisticsEvent


class LogisticsEventSerializer(serializers.ModelSerializer):
    """
    物流事件序列化器
    序列化物流过程中的每个节点事件
    """
    class Meta:
        model = LogisticsEvent
        fields = ['id', 'event_time', 'location', 'description', 'operator']


class LogisticsRecordSerializer(serializers.ModelSerializer):
    """
    物流记录序列化器
    序列化完整的物流追踪信息，包含所有事件节点
    """
    events = LogisticsEventSerializer(many=True, read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    order_id = serializers.IntegerField(source='order.id', read_only=True)

    class Meta:
        model = LogisticsRecord
        fields = [
            'id', 'order_id', 'tracking_number', 'carrier',
            'origin', 'destination', 'status', 'status_display',
            'current_location', 'estimated_arrival', 'actual_arrival',
            'temperature', 'events', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
