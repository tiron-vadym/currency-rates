import os
import tempfile
from datetime import timedelta
from unittest.mock import patch, Mock

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from .models import Currency, ExchangeRate, CurrencyRate, MonitoredCurrency
from .tasks import fetch_exchange_rates, cleanup_old_rates


class CurrencyApiTests(TestCase):
	def setUp(self):
		self.client = APIClient()
		self.usd = Currency.objects.create(code='USD', name='US Dollar')
		self.eur = Currency.objects.create(code='EUR', name='Euro')
		ExchangeRate.objects.create(currency=self.usd, buy_rate=39.10, sell_rate=39.70)

	def test_currencies_with_rates(self):
		response = self.client.get('/api/v1/currencies/with_rates/')
		self.assertEqual(response.status_code, 200)
		self.assertEqual(len(response.data), 2)

	def test_available_currencies(self):
		MonitoredCurrency.objects.create(currency=self.usd, is_enabled=True)
		response = self.client.get('/api/v1/currencies/available/')
		self.assertEqual(response.status_code, 200)
		codes = {item['code'] for item in response.data}
		self.assertIn('EUR', codes)
		self.assertNotIn('USD', codes)

	def test_monitored_create_and_toggle(self):
		response = self.client.post('/api/v1/monitored/', {'currency_code': 'EUR'}, format='json')
		self.assertEqual(response.status_code, 201)
		monitored_id = response.data['id']

		toggle = self.client.patch(f'/api/v1/monitored/{monitored_id}/toggle_monitoring/')
		self.assertEqual(toggle.status_code, 200)
		self.assertFalse(toggle.data['is_enabled'])

	def test_monitored_duplicate_case_insensitive(self):
		MonitoredCurrency.objects.create(currency=self.usd, is_enabled=True)
		response = self.client.post('/api/v1/monitored/', {'currency_code': 'usd'}, format='json')
		self.assertEqual(response.status_code, 400)

	def test_history_requires_currency(self):
		response = self.client.get('/api/v1/history/')
		self.assertEqual(response.status_code, 400)


class FetchRatesTaskTests(TestCase):
	@patch('currency.tasks.requests.get')
	def test_fetch_exchange_rates_success(self, mocked_get):
		payload = [
			{
				'currencyCodeA': 840,
				'currencyCodeB': 980,
				'rateBuy': 39.25,
				'rateSell': 39.95,
			},
			{
				'currencyCodeA': 978,
				'currencyCodeB': 980,
				'rateCross': 42.10,
			},
			{
				'currencyCodeA': 840,
				'currencyCodeB': 978,
				'rateBuy': 1.2,
				'rateSell': 1.25,
			},
		]
		mocked_response = Mock()
		mocked_response.json.return_value = payload
		mocked_response.raise_for_status.return_value = None
		mocked_get.return_value = mocked_response

		result = fetch_exchange_rates()
		self.assertEqual(result['status'], 'success')
		self.assertEqual(Currency.objects.count(), 2)
		self.assertEqual(ExchangeRate.objects.count(), 2)
		self.assertEqual(CurrencyRate.objects.count(), 2)

	def test_cleanup_old_rates(self):
		currency = Currency.objects.create(code='GBP', name='Pound')
		old_rate = CurrencyRate.objects.create(currency=currency, buy_rate=10, sell_rate=11)
		new_rate = CurrencyRate.objects.create(currency=currency, buy_rate=12, sell_rate=13)

		CurrencyRate.objects.filter(pk=old_rate.pk).update(recorded_at=timezone.now() - timedelta(days=100))
		CurrencyRate.objects.filter(pk=new_rate.pk).update(recorded_at=timezone.now() - timedelta(days=1))

		result = cleanup_old_rates()
		self.assertEqual(result['status'], 'success')
		self.assertEqual(CurrencyRate.objects.count(), 1)


class ManagementCommandTests(TestCase):
	def setUp(self):
		self.usd = Currency.objects.create(code='USD', name='US Dollar')
		ExchangeRate.objects.create(currency=self.usd, buy_rate=39.0, sell_rate=39.5)

	def test_export_rates_csv(self):
		with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp_file:
			tmp_path = tmp_file.name
		try:
			call_command('export_rates_csv', output=tmp_path)
			self.assertTrue(os.path.exists(tmp_path))
			with open(tmp_path, 'r', encoding='utf-8') as fh:
				data = fh.read()
			self.assertIn('USD', data)
			self.assertIn('Buy Rate', data)
		finally:
			if os.path.exists(tmp_path):
				os.remove(tmp_path)
