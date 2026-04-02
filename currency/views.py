from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from datetime import datetime, time

from .models import Currency, CurrencyRate, MonitoredCurrency
from .serializers import (
    CurrencySerializer, CurrencyWithRateSerializer, CurrencyRateSerializer,
    MonitoredCurrencySerializer
)


class CurrencyViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for retrieving list of currencies.

    - GET /api/v1/currencies/ - List all currencies
    - GET /api/v1/currencies/{id}/ - Get specific currency details
    """
    queryset = Currency.objects.filter(is_active=True)
    serializer_class = CurrencySerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['code', 'name']
    ordering_fields = ['code', 'name', 'created_at']
    ordering = ['code']

    @action(detail=False, methods=['get'])
    def with_rates(self, request):
        """Get list of currencies with current rates"""
        queryset = self.filter_queryset(self.get_queryset()).select_related('exchange_rate')

        # Filter by rate availability
        has_rate = request.query_params.get('has_rate', None)
        if has_rate == 'true':
            queryset = queryset.filter(exchange_rate__isnull=False)
        elif has_rate == 'false':
            queryset = queryset.filter(exchange_rate__isnull=True)

        serializer = CurrencyWithRateSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def available(self, request):
        """Get list of currencies available for monitoring"""
        # Currencies not yet added to monitoring
        monitored_ids = MonitoredCurrency.objects.values_list('currency_id', flat=True)
        available_currencies = self.get_queryset().exclude(id__in=monitored_ids)

        serializer = self.get_serializer(available_currencies, many=True)
        return Response(serializer.data)


class CurrencyRateViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for retrieving rate history.

    GET /api/v1/history/ - Get rate history
    Query Parameters:
    - currency: Currency code (required)
    - start_date: Start date (YYYY-MM-DD)
    - end_date: End date (YYYY-MM-DD)
    - limit: Maximum records (default 100)
    """
    serializer_class = CurrencyRateSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    ordering_fields = ['recorded_at']
    ordering = ['-recorded_at']

    def get_queryset(self):
        """Filter by currency and date range"""
        queryset = CurrencyRate.objects.select_related('currency')

        # Filter by currency code
        currency_code = self.request.query_params.get('currency', None)
        if currency_code:
            queryset = queryset.filter(currency__code=currency_code)
        else:
            return queryset.none()

        # Filter by date range
        start_date = self.request.query_params.get('start_date', None)
        if start_date:
            try:
                start_dt = timezone.make_aware(datetime.combine(datetime.fromisoformat(start_date).date(), time.min))
                queryset = queryset.filter(recorded_at__gte=start_dt)
            except (ValueError, TypeError):
                pass

        end_date = self.request.query_params.get('end_date', None)
        if end_date:
            try:
                end_dt = timezone.make_aware(datetime.combine(datetime.fromisoformat(end_date).date(), time.max))
                queryset = queryset.filter(recorded_at__lte=end_dt)
            except (ValueError, TypeError):
                pass

        return queryset

    def list(self, request, *args, **kwargs):
        """Override list to add parameter validation"""
        if not request.query_params.get('currency'):
            return Response(
                {'error': 'Parameter "currency" is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().list(request, *args, **kwargs)


class MonitoredCurrencyViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing monitored currencies.

    - GET /api/v1/monitored/ - List monitored currencies
    - POST /api/v1/monitored/ - Add currency to monitoring
    - PATCH /api/v1/monitored/{id}/ - Update monitoring status
    - DELETE /api/v1/monitored/{id}/ - Remove currency from monitoring
    """
    queryset = MonitoredCurrency.objects.select_related('currency')
    serializer_class = MonitoredCurrencySerializer

    def create(self, request, *args, **kwargs):
        """Add new currency to monitoring list"""
        # Check if currency is already being monitored
        currency_code = request.data.get('currency_code')
        if currency_code:
            currency_code = str(currency_code).upper()
        if currency_code:
            existing = MonitoredCurrency.objects.filter(
                currency__code=currency_code
            ).exists()
            if existing:
                return Response(
                    {'error': f'Currency {currency_code} is already being monitored'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        mutable_data = request.data.copy()
        if currency_code:
            mutable_data['currency_code'] = currency_code

        serializer = self.get_serializer(data=mutable_data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    @action(detail=True, methods=['patch'])
    def toggle_monitoring(self, request, pk=None):
        """Toggle currency monitoring on/off"""
        monitored = self.get_object()
        monitored.is_enabled = not monitored.is_enabled
        monitored.save()

        serializer = self.get_serializer(monitored)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def enabled(self, request):
        """Get list of enabled monitored currencies"""
        queryset = self.get_queryset().filter(is_enabled=True)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
