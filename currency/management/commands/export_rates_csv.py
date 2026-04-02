import csv
import os
from django.core.management.base import BaseCommand, CommandError
from currency.models import Currency, ExchangeRate


class Command(BaseCommand):
    help = 'Export currency rates to CSV file'

    def add_arguments(self, parser):
        parser.add_argument(
            '--output',
            type=str,
            default='currency_rates.csv',
            help='Output file path (default: currency_rates.csv)'
        )

        parser.add_argument(
            '--currencies',
            type=str,
            default='',
            help='Comma-separated currency codes to export (default: all)'
        )

    def handle(self, *args, **options):
        output_file = options['output']
        currencies_filter = options['currencies']

        try:
            # Get currencies to export
            if currencies_filter:
                currency_codes = [code.strip().upper() for code in currencies_filter.split(',')]
                currencies = Currency.objects.filter(code__in=currency_codes)
            else:
                currencies = Currency.objects.all()

            if not currencies.exists():
                raise CommandError('No currencies found to export')

            # Prepare output directory if needed
            output_dir = os.path.dirname(output_file)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)

            # Write CSV file
            with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['Currency Code', 'Currency Name', 'Buy Rate', 'Sell Rate', 'Last Updated']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                writer.writeheader()

                for currency in currencies:
                    try:
                        exchange_rate = currency.exchange_rate
                        writer.writerow({
                            'Currency Code': currency.code,
                            'Currency Name': currency.name,
                            'Buy Rate': exchange_rate.buy_rate,
                            'Sell Rate': exchange_rate.sell_rate,
                            'Last Updated': exchange_rate.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
                        })
                    except ExchangeRate.DoesNotExist:
                        # Currency doesn't have exchange rate yet
                        writer.writerow({
                            'Currency Code': currency.code,
                            'Currency Name': currency.name,
                            'Buy Rate': 'N/A',
                            'Sell Rate': 'N/A',
                            'Last Updated': 'N/A',
                        })

            self.stdout.write(
                self.style.SUCCESS(f'Successfully exported {currencies.count()} currencies to {output_file}')
            )

        except Exception as e:
            raise CommandError(f'Error exporting currencies: {str(e)}')

