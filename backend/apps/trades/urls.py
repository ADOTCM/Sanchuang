from django.urls import path
from .views import TradeOrderListView, TradeOrderDetailView

urlpatterns = [
    path('', TradeOrderListView.as_view(), name='trade-list'),
    path('<int:pk>/', TradeOrderDetailView.as_view(), name='trade-detail'),
]
