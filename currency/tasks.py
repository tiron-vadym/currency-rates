import logging
import requests
from decimal import Decimal
from datetime import timedelta
from django.utils import timezone
from django.conf import settings
from celery import shared_task
from .models import Currency, ExchangeRate, CurrencyRate, MonitoredCurrency

logger = logging.getLogger(__name__)

MONOBANK_API_URL = getattr(settings, 'MONOBANK_API_URL', 'https://api.monobank.ua/bank/currency')
UAH_ISO_NUMERIC = 980

# Currency codes mapping by ISO numeric
CURRENCY_NAMES_MAP = {
    '840': 'USD',   # US Dollar
    '978': 'EUR',   # Euro
    '826': 'GBP',   # British Pound
    '392': 'JPY',   # Japanese Yen
    '756': 'CHF',   # Swiss Franc
    '36': 'AUD',    # Australian Dollar
    '124': 'CAD',   # Canadian Dollar
    '578': 'NOK',   # Norwegian Krone
    '752': 'SEK',   # Swedish Krona
    '208': 'DKK',   # Danish Krone
    '348': 'HUF',   # Hungarian Forint
    '203': 'CZK',   # Czech Koruna
    '616': 'PLN',   # Polish Zloty
    '642': 'RON',   # Romanian Leu
    '974': 'BGN',   # Bulgarian Lev
    '191': 'HRK',   # Croatian Kuna
    '496': 'MNT',   # Mongolian Tugrik
    '686': 'PKR',   # Pakistani Rupee
    '344': 'HKD',   # Hong Kong Dollar
    '360': 'IDR',   # Indonesian Rupiah
    '901': 'TWD',   # Taiwan Dollar
    '934': 'TND',   # Tunisian Dinar
    '949': 'TRY',   # Turkish Lira
    '971': 'AED',   # UAE Dirham
    '972': 'ILS',   # Israeli Shekel
    '960': 'XDR',   # SDR
}


def get_currency_code_by_iso(iso_num):
    """Get currency code by ISO numeric"""
    return CURRENCY_NAMES_MAP.get(str(iso_num), f'CUR{iso_num}')


@shared_task
def fetch_exchange_rates():
    """
    Periodic task to fetch currency rates from Monobank API
    and save them to the database
    """
    try:
        logger.info("Starting fetch_exchange_rates task")

        # Fetch data from API
        response = requests.get(MONOBANK_API_URL, timeout=10)
        response.raise_for_status()

        rates_data = response.json()
        updated_count = 0
        created_count = 0

        # Process each currency from response
        for rate_info in rates_data:
            if rate_info.get('currencyCodeB') != UAH_ISO_NUMERIC:
                continue

            iso_code_num = rate_info.get('currencyCodeA')
            currency_code = get_currency_code_by_iso(iso_code_num)

            rate_buy = rate_info.get('rateBuy')
            rate_sell = rate_info.get('rateSell')
            rate_cross = rate_info.get('rateCross')

            buy_rate = Decimal(str(rate_buy if rate_buy is not None else rate_cross or 0))
            sell_rate = Decimal(str(rate_sell if rate_sell is not None else rate_cross or 0))

            # Skip if rate is 0
            if buy_rate == 0 or sell_rate == 0:
                continue

            try:
                # Get or create currency
                currency, created = Currency.objects.get_or_create(
                    code=currency_code,
                    defaults={'name': f'{currency_code} Currency'}
                )

                # Update current rate
                exchange_rate, created = ExchangeRate.objects.get_or_create(
                    currency=currency,
                    defaults={'buy_rate': buy_rate, 'sell_rate': sell_rate}
                )

                if not created:
                    exchange_rate.buy_rate = buy_rate
                    exchange_rate.sell_rate = sell_rate
                    exchange_rate.save()
                    updated_count += 1
                else:
                    created_count += 1

                # Save historical data
                CurrencyRate.objects.create(
                    currency=currency,
                    buy_rate=buy_rate,
                    sell_rate=sell_rate
                )

            except Exception as e:
                logger.error(f"Error processing currency {currency_code}: {str(e)}")
                continue

        logger.info(f"Fetch completed: {updated_count} updated, {created_count} created")
        return {
            'status': 'success',
            'updated': updated_count,
            'created': created_count
        }

    except requests.RequestException as e:
        logger.error(f"API request failed: {str(e)}")
        return {'status': 'failed', 'error': str(e)}
    except Exception as e:
        logger.error(f"Unexpected error in fetch_exchange_rates: {str(e)}")
        return {'status': 'failed', 'error': str(e)}


@shared_task
def cleanup_old_rates():
    """
    Periodic task to delete old rate records
    Keep records for the last 90 days
    """
    try:
        logger.info("Starting cleanup_old_rates task")

        cutoff_date = timezone.now() - timedelta(days=90)
        deleted_count, _ = CurrencyRate.objects.filter(
            recorded_at__lt=cutoff_date
        ).delete()

        logger.info(f"Deleted {deleted_count} old currency rate records")
        return {'status': 'success', 'deleted': deleted_count}

    except Exception as e:
        logger.error(f"Error in cleanup_old_rates: {str(e)}")
        return {'status': 'failed', 'error': str(e)}


@shared_task
def generate_rate_statistics():
    """
    Periodic task to calculate statistics for rates
    Can be used for caching and analytics
    """
    try:
        logger.info("Starting generate_rate_statistics task")

        monitored = MonitoredCurrency.objects.filter(is_enabled=True)
        stats = {}

        for m in monitored:
            rates = CurrencyRate.objects.filter(currency=m.currency).order_by('-recorded_at')[:30]
            if rates:
                rates_list = [float(r.buy_rate) for r in rates]
                stats[m.currency.code] = {
                    'avg_buy': sum(rates_list) / len(rates_list),
                    'min_buy': min(rates_list),
                    'max_buy': max(rates_list)
                }

        logger.info(f"Generated statistics for {len(stats)} currencies")
        return {'status': 'success', 'currencies': len(stats)}

    except Exception as e:
        logger.error(f"Error in generate_rate_statistics: {str(e)}")
        return {'status': 'failed', 'error': str(e)}
