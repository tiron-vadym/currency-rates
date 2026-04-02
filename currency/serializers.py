from rest_framework import serializers
from .models import Currency, CurrencyRate, MonitoredCurrency, ExchangeRate


class CurrencySerializer(serializers.ModelSerializer):
    """Serializer for basic currency information"""

    class Meta:
        model = Currency
        fields = ['id', 'code', 'name', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class ExchangeRateSerializer(serializers.ModelSerializer):
    """Serializer for current exchange rate"""
    currency_code = serializers.CharField(source='currency.code', read_only=True)
    currency_name = serializers.CharField(source='currency.name', read_only=True)

    class Meta:
        model = ExchangeRate
        fields = ['currency_code', 'currency_name', 'buy_rate', 'sell_rate', 'updated_at']
        read_only_fields = ['updated_at']


class CurrencyWithRateSerializer(serializers.ModelSerializer):
    """Serializer for currency with current rate"""
    exchange_rate = ExchangeRateSerializer(read_only=True)

    class Meta:
        model = Currency
        fields = ['id', 'code', 'name', 'is_active', 'exchange_rate', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class CurrencyRateSerializer(serializers.ModelSerializer):
    """Serializer for rate history"""
    currency_code = serializers.CharField(source='currency.code', read_only=True)

    class Meta:
        model = CurrencyRate
        fields = ['id', 'currency_code', 'buy_rate', 'sell_rate', 'recorded_at']
        read_only_fields = ['recorded_at']


class MonitoredCurrencySerializer(serializers.ModelSerializer):
    """Serializer for monitored currencies"""
    currency = CurrencySerializer(read_only=True)
    currency_code = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = MonitoredCurrency
        fields = ['id', 'currency', 'currency_code', 'is_enabled', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

    def create(self, validated_data):
        """Create monitored currency record by code"""
        currency_code = validated_data.pop('currency_code').upper()
        try:
            currency = Currency.objects.get(code=currency_code)
            validated_data['currency'] = currency
        except Currency.DoesNotExist:
            raise serializers.ValidationError({'currency_code': f'Currency with code {currency_code} not found'})

        return super().create(validated_data)
