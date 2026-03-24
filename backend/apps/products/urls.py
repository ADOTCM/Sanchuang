from django.urls import path
from .views import ProductListView, ProductDetailView, PriceHistoryView, DashboardStatsView

urlpatterns = [
    path('', ProductListView.as_view(), name='product-list'),
    path('<int:pk>/', ProductDetailView.as_view(), name='product-detail'),
    path('<int:pk>/prices/', PriceHistoryView.as_view(), name='price-history'),
    path('dashboard/stats/', DashboardStatsView.as_view(), name='dashboard-stats'),
]
