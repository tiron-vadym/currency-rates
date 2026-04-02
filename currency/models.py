from django.db import models
from django.core.validators import MinValueValidator

class Currency(models.Model):
    """Model for storing currencies"""
    code = models.CharField(max_length=6, unique=True, db_index=True)  # ISO alpha-3 or fallback CUR###
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['code']
        verbose_name_plural = "Currencies"

    def __str__(self):
        return f"{self.code} - {self.name}"


class ExchangeRate(models.Model):
    """Model for storing current exchange rates"""
    currency = models.OneToOneField(
        Currency,
        on_delete=models.CASCADE,
        related_name='exchange_rate',
        primary_key=True
    )
    buy_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    sell_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    updated_at = models.DateTimeField(auto_now=True, db_index=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.currency.code}: B={self.buy_rate}, S={self.sell_rate}"


class CurrencyRate(models.Model):
    """Model for storing rate history"""
    currency = models.ForeignKey(
        Currency,
        on_delete=models.CASCADE,
        related_name='rates'
    )
    buy_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    sell_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    recorded_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-recorded_at']
        indexes = [
            models.Index(fields=['currency', '-recorded_at']),
        ]
        verbose_name_plural = "Currency Rates"

    def __str__(self):
        return f"{self.currency.code} @ {self.recorded_at}: B={self.buy_rate}, S={self.sell_rate}"


class MonitoredCurrency(models.Model):
    """Model for storing user-monitored currencies"""
    currency = models.ForeignKey(
        Currency,
        on_delete=models.CASCADE,
        related_name='monitored'
    )
    is_enabled = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['currency__code']
        verbose_name_plural = "Monitored Currencies"
        unique_together = ['currency']

    def __str__(self):
        return f"{self.currency.code} - {'Enabled' if self.is_enabled else 'Disabled'}"
