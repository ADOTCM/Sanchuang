from django.urls import path
from .views import LogisticsDetailView, LogisticsListView, LogisticsUpdateView

urlpatterns = [
    path('', LogisticsListView.as_view(), name='logistics-list'),
    path('<int:order_id>/', LogisticsDetailView.as_view(), name='logistics-detail'),
    path('<int:order_id>/update/', LogisticsUpdateView.as_view(), name='logistics-update'),
]
