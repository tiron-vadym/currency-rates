from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CurrencyViewSet, CurrencyRateViewSet, MonitoredCurrencyViewSet

router = DefaultRouter()
router.register(r'currencies', CurrencyViewSet, basename='currency')
router.register(r'history', CurrencyRateViewSet, basename='currency-rate')
router.register(r'monitored', MonitoredCurrencyViewSet, basename='monitored-currency')

urlpatterns = [
    path('', include(router.urls)),
]
