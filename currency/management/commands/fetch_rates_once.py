from django.core.management.base import BaseCommand, CommandError
from currency.tasks import fetch_exchange_rates


class Command(BaseCommand):
    help = 'Manually fetch exchange rates from Monobank API'

    def handle(self, *args, **options):
        try:
            self.stdout.write('Starting manual exchange rates fetch...')
            result = fetch_exchange_rates()

            if result.get('status') == 'success':
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Successfully fetched rates: {result.get('updated')} updated, {result.get('created')} created"
                    )
                )
            else:
                self.stdout.write(
                    self.style.ERROR(f"Failed to fetch rates: {result.get('error')}")
                )

        except Exception as e:
            raise CommandError(f'Error fetching exchange rates: {str(e)}')
