# Currency Exchange Rates API

REST API for fetching and tracking currency exchange rates relative to Ukrainian hryvnia (UAH). The application uses Monobank API to fetch current rates and stores data in PostgreSQL with historical record keeping.

## 📋 Features

- ✅ **Periodic Rate Updates** - Automatically fetch currency rates from Monobank API every 10 minutes
- ✅ **REST API Endpoints** - Full set of endpoints for working with currencies and rates
- ✅ **Rate History** - Historical storage of exchange rates
- ✅ **Currency Monitoring** - Ability to select currencies for monitoring
- ✅ **CSV Export** - Management command for exporting current rates to CSV
- ✅ **Swagger Documentation** - Full API documentation via Swagger UI
- ✅ **Django Admin** - Admin panel for data management

## 🛠 Tech Stack

- **Python 3.12+**
- **Django 5.0+**
- **Django Rest Framework 3.14+**
- **Celery 5.3+** (for periodic tasks)
- **Redis** (as Celery broker)
- **PostgreSQL** (database)
- **drf-spectacular** (for Swagger/OpenAPI docs)

## 📦 Installation

### Prerequisites

- Python 3.12 or higher
- Docker and Docker Compose (for local PostgreSQL/Redis)
- Git

### Local Setup

1. **Clone repository**
```bash
git clone https://github.com/your-username/currency-rates.git
cd currency-rates
```

2. **Create virtual environment**
```bash
python -m venv .venv
```

3. **Activate virtual environment**

On Windows:
```bash
.venv\Scripts\activate
```

On Linux/macOS:
```bash
source .venv/bin/activate
```

4. **Install dependencies**
```bash
pip install -r requirements.txt
```

5. **Configure environment**

Copy `.env.example` to `.env` and update values:
```bash
cp .env.example .env
```

For Windows PowerShell:
```powershell
Copy-Item .env.example .env
```

Update `.env` values:
```dotenv
DEBUG=True
SECRET_KEY=your-secret-key-here
DB_ENGINE=django.db.backends.postgresql
DB_NAME=currency_rates
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
CELERY_BROKER_URL=redis://localhost:6379/0
```

6. **Start required services with Docker Compose**
```bash
docker-compose up -d
```

This starts:
- PostgreSQL on `localhost:5432`
- Redis on `localhost:6379`

7. **Run migrations**
```bash
python manage.py migrate
```

8. **Create superuser** (for Django Admin)
```bash
python manage.py createsuperuser
```

9. **Run application processes**

In terminal 1:
```bash
python manage.py runserver
```

In terminal 2 (Celery worker):
```bash
celery -A currency_project worker -l info
```

In terminal 3 (Celery Beat scheduler):
```bash
celery -A currency_project beat -l info
```

## 🚀 Usage

### API Access

- **Swagger UI**: http://localhost:8000/api/docs/swagger/
- **ReDoc**: http://localhost:8000/api/docs/redoc/
- **Django Admin**: http://localhost:8000/admin/

### API Endpoints

#### 1. Get currencies with current rates
```bash
GET /api/v1/currencies/with_rates/
```

Query params:
- `has_rate` (optional): `true` or `false`
- `search` (optional): search by currency code or name

Example:
```bash
curl "http://localhost:8000/api/v1/currencies/with_rates/?has_rate=true"
```

#### 2. Get currencies available for monitoring
```bash
GET /api/v1/currencies/available/
```

#### 3. Add currency to monitoring
```bash
POST /api/v1/monitored/
Content-Type: application/json

{
  "currency_code": "USD"
}
```

#### 4. Get rate history for a currency and period
```bash
GET /api/v1/history/?currency=USD&start_date=2026-01-01&end_date=2026-04-02
```

Query params:
- `currency` (required): currency code
- `start_date` (optional): start date (`YYYY-MM-DD`)
- `end_date` (optional): end date (`YYYY-MM-DD`)

#### 5. Toggle currency monitoring status
```bash
PATCH /api/v1/monitored/{id}/toggle_monitoring/
```

#### 6. Get enabled monitored currencies
```bash
GET /api/v1/monitored/enabled/
```

## 📝 Management Commands

### Export rates to CSV

```bash
# Export all currencies
python manage.py export_rates_csv --output rates.csv

# Export selected currencies
python manage.py export_rates_csv --output rates.csv --currencies USD,EUR,GBP
```

### Fetch rates manually

```bash
python manage.py fetch_rates_once
```

## 🔄 Periodic Tasks (Celery Beat)

The project runs these tasks automatically:

- **fetch_exchange_rates** - every 10 minutes
- **cleanup_old_rates** - once per day (removes records older than 90 days)
- **generate_rate_statistics** - once per hour

## 📊 Database Structure

### Tables

1. **Currency** - Currency reference data
   - `code`: `VARCHAR(6)`
   - `name`: `VARCHAR(100)`
   - `is_active`: `BOOLEAN`

2. **ExchangeRate** - Current exchange rate per currency
   - `currency_id`: FK to `Currency`
   - `buy_rate`: `DECIMAL`
   - `sell_rate`: `DECIMAL`
   - `updated_at`: `TIMESTAMP`

3. **CurrencyRate** - Historical rates
   - `currency_id`: FK to `Currency`
   - `buy_rate`: `DECIMAL`
   - `sell_rate`: `DECIMAL`
   - `recorded_at`: `TIMESTAMP`

4. **MonitoredCurrency** - Monitoring state
   - `currency_id`: FK to `Currency`
   - `is_enabled`: `BOOLEAN`

## 🧪 Testing

Run tests:
```bash
python manage.py test currency
```

## 📋 Environment Variables

See `.env.example` for the full list.

## 🐳 Docker

### Start services
```bash
docker-compose up -d
```

### Stop services
```bash
docker-compose down
```

## 📖 API Documentation

After starting the server, docs are available at:
- Swagger UI: http://localhost:8000/api/docs/swagger/
- ReDoc: http://localhost:8000/api/docs/redoc/
- OpenAPI schema: http://localhost:8000/api/schema/

## 🔐 Security Notes

- Change `SECRET_KEY` in `.env` before production use
- Set `DEBUG=False` in production
- Use HTTPS in production
- Configure `ALLOWED_HOSTS` for your domain

## 📧 Support

For issues or questions, create a GitHub Issue in the repository.

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- Monobank for the public currency API
- Django and DRF teams for the framework ecosystem
- Celery for reliable asynchronous task execution
