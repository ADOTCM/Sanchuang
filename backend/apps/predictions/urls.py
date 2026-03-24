from django.urls import path
from .views import PredictionView, FactorAnalysisView

urlpatterns = [
    path('<int:product_id>/', PredictionView.as_view(), name='prediction'),
    path('analysis/factors/', FactorAnalysisView.as_view(), name='factor-analysis'),
]
