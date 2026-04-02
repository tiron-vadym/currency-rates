# Generated clean initial migration for the current final schema.

from django.core.validators import MinValueValidator
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Currency',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(db_index=True, max_length=6, unique=True)),
                ('name', models.CharField(max_length=100)),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'ordering': ['code'],
                'verbose_name_plural': 'Currencies',
            },
        ),
        migrations.CreateModel(
            name='ExchangeRate',
            fields=[
                ('currency', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, primary_key=True, related_name='exchange_rate', serialize=False, to='currency.currency')),
                ('buy_rate', models.DecimalField(decimal_places=2, max_digits=10, validators=[MinValueValidator(0)])),
                ('sell_rate', models.DecimalField(decimal_places=2, max_digits=10, validators=[MinValueValidator(0)])),
                ('updated_at', models.DateTimeField(auto_now=True, db_index=True)),
            ],
            options={
                'ordering': ['-updated_at'],
            },
        ),
        migrations.CreateModel(
            name='CurrencyRate',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('buy_rate', models.DecimalField(decimal_places=2, max_digits=10, validators=[MinValueValidator(0)])),
                ('sell_rate', models.DecimalField(decimal_places=2, max_digits=10, validators=[MinValueValidator(0)])),
                ('recorded_at', models.DateTimeField(auto_now_add=True, db_index=True)),
                ('currency', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='rates', to='currency.currency')),
            ],
            options={
                'ordering': ['-recorded_at'],
                'verbose_name_plural': 'Currency Rates',
                'indexes': [models.Index(fields=['currency', '-recorded_at'], name='currency_rate_curr_rec_idx')],
            },
        ),
        migrations.CreateModel(
            name='MonitoredCurrency',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('is_enabled', models.BooleanField(db_index=True, default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('currency', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='monitored', to='currency.currency')),
            ],
            options={
                'ordering': ['currency__code'],
                'verbose_name_plural': 'Monitored Currencies',
                'unique_together': {('currency',)},
            },
        ),
    ]

