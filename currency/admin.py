from django.contrib import admin
from .models import Currency, ExchangeRate, CurrencyRate, MonitoredCurrency


@admin.register(Currency)
class CurrencyAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'is_active', 'created_at', 'updated_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['code', 'name']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['code']


@admin.register(ExchangeRate)
class ExchangeRateAdmin(admin.ModelAdmin):
    list_display = ['currency', 'buy_rate', 'sell_rate', 'updated_at']
    list_filter = ['updated_at']
    search_fields = ['currency__code', 'currency__name']
    readonly_fields = ['updated_at']
    ordering = ['-updated_at']


@admin.register(CurrencyRate)
class CurrencyRateAdmin(admin.ModelAdmin):
    list_display = ['currency', 'buy_rate', 'sell_rate', 'recorded_at']
    list_filter = ['currency', 'recorded_at']
    search_fields = ['currency__code']
    readonly_fields = ['recorded_at']
    ordering = ['-recorded_at']
    date_hierarchy = 'recorded_at'


@admin.register(MonitoredCurrency)
class MonitoredCurrencyAdmin(admin.ModelAdmin):
    list_display = ['currency', 'is_enabled', 'created_at', 'updated_at']
    list_filter = ['is_enabled', 'created_at']
    search_fields = ['currency__code']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['currency__code']
