# Leez Burger House ERP - Django Backend

Complete Restaurant ERP & POS system backend built with Django REST Framework.

## Features

- ✅ Multi-outlet management
- ✅ Complete POS system (Orders, Menu, Items)
- ✅ Inventory management
- ✅ Customer management with loyalty points
- ✅ Daily settlements & reporting
- ✅ Expense tracking
- ✅ Audit logging
- ✅ RESTful API with comprehensive documentation
- ✅ JWT/Token authentication
- ✅ CORS enabled for frontend integration

## Quick Start

### Prerequisites
- Python 3.9+
- pip
- Virtual environment (recommended)
- MySQL (optional) or SQLite (default)

### Installation

1. **Create Virtual Environment**
```bash
python -m venv .venv

# Windows
.\.venv\Scripts\Activate.ps1

# Linux/Mac
source .venv/bin/activate
```

2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure Environment**
```bash
# Copy .env.example to .env and update values
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac
```

4. **Run Migrations**
```bash
python manage.py migrate
```

5. **Create Superuser**
```bash
python manage.py createsuperuser
# Username: admin
# Email: admin@leez.com
# Password: (set your password)
```

6. **Initialize Sample Data**
```bash
python manage.py init_data
```

7. **Start Development Server**
```bash
python manage.py runserver 8000
```

Access:
- API: http://localhost:8000/api/
- Admin: http://localhost:8000/admin/
- API Token: http://localhost:8000/api-token-auth/

## API Endpoints

### Authentication
- `POST /api-token-auth/` - Get authentication token

### Outlets
- `GET /api/outlets/` - List all outlets
- `POST /api/outlets/` - Create outlet
- `GET /api/outlets/{id}/` - Get outlet details
- `GET /api/outlets/{id}/dashboard_summary/` - Dashboard summary

### Menu Management
- `GET /api/categories/` - List categories
- `POST /api/categories/` - Create category
- `GET /api/menu-items/` - List menu items
- `POST /api/menu-items/` - Create menu item

### Orders (POS)
- `GET /api/orders/` - List orders
- `POST /api/orders/` - Create order
- `GET /api/orders/{id}/` - Get order details
- `POST /api/orders/{id}/update_status/` - Update order status
- `POST /api/orders/{id}/update_payment_status/` - Update payment
- `GET /api/orders/daily_summary/` - Daily summary

### Customers
- `GET /api/customers/` - List customers
- `POST /api/customers/` - Create customer
- `GET /api/customers/{id}/` - Get customer details

### Inventory
- `GET /api/inventory/` - List inventory items
- `POST /api/inventory/` - Add inventory
- `GET /api/inventory/?low_stock=true` - Low stock items

### Financial
- `GET /api/settlements/` - List settlements
- `POST /api/settlements/create_settlement/` - Create daily settlement
- `GET /api/expenses/` - List expenses
- `POST /api/expenses/` - Create expense

### Audit
- `GET /api/audit-logs/` - View audit logs (read-only)

## Project Structure

```
backend/
├── manage.py
├── requirements.txt
├── .env
├── leez_erp/
│   ├── __init__.py
│   ├── settings.py          # Django settings
│   ├── urls.py              # Main URL routing
│   ├── wsgi.py              # WSGI application
│
├── api/
│   ├── __init__.py
│   ├── apps.py
│   ├── models.py            # Database models
│   ├── serializers.py       # DRF serializers
│   ├── views.py             # ViewSets & API endpoints
│   ├── urls.py              # API URL routing
│   ├── admin.py             # Django admin configuration
│   ├── tests.py             # Unit tests
│   │
│   ├── management/
│   │   ├── commands/
│   │   │   ├── init_data.py # Initialize sample data
```

## Database Configuration

### Using SQLite (Development - Default)
```env
DB_ENGINE=sqlite3
```

### Using MySQL (Production)
```bash
# Install MySQL
pip install mysqlclient

# Create database
mysql -u root -p
CREATE DATABASE leez_erp;
```

```env
DB_ENGINE=mysql
DB_NAME=leez_erp
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=127.0.0.1
DB_PORT=3306
```

## API Query Examples

### Get Outlets
```bash
curl -H "Authorization: Token YOUR_TOKEN" \
  http://localhost:8000/api/outlets/
```

### Create Order
```bash
curl -X POST http://localhost:8000/api/orders/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "outlet": 1,
    "customer": 1,
    "order_type": "dine_in",
    "table_number": 5,
    "subtotal": 500,
    "tax": 50,
    "total": 550
  }'
```

### Get Daily Summary
```bash
curl -H "Authorization: Token YOUR_TOKEN" \
  http://localhost:8000/api/orders/daily_summary/?outlet_id=1
```

## Running Tests

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test api

# Run with verbosity
python manage.py test api -v 2
```

## Frontend Integration

The backend is configured for CORS integration with Next.js frontend.

### Environment Variables
```env
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001
```

### Connect Frontend

In Next.js, use the API:
```javascript
// src/lib/api.ts
const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function getOutlets() {
  const response = await fetch(`${API_URL}/api/outlets/`, {
    headers: {
      'Authorization': `Token ${token}`,
    }
  });
  return response.json();
}
```

## Deployment

### Production Checklist
- [ ] Set `DEBUG=False` in .env
- [ ] Update `SECRET_KEY` with strong value
- [ ] Use MySQL/PostgreSQL database
- [ ] Configure email settings
- [ ] Set up Redis for Celery (optional)
- [ ] Use Gunicorn as WSGI server

### Deploy with Gunicorn
```bash
gunicorn leez_erp.wsgi:application --bind 0.0.0.0:8000
```

### Deploy with Docker
```bash
docker build -t leez-erp-backend .
docker run -p 8000:8000 leez-erp-backend
```

## Troubleshooting

### CORS Issues
Update `CORS_ALLOWED_ORIGINS` in `.env` with your frontend URL.

### Database Connection Error
- Ensure MySQL is running (if using MySQL)
- Check credentials in `.env`
- Run migrations: `python manage.py migrate`

### Migrations Not Applied
```bash
python manage.py makemigrations
python manage.py migrate
```

## Performance Tips

1. **Enable Caching**: Configure Redis for caching
2. **Database Indexing**: Already set up in models
3. **Pagination**: Default 20 items per page
4. **API Throttling**: Configure in settings if needed

## Security

- ✅ CORS validation
- ✅ Token-based authentication
- ✅ SQL injection protection (ORM)
- ✅ CSRF protection
- ✅ Password hashing
- ✅ Audit logging

## Support

For issues or questions:
1. Check Django documentation: https://docs.djangoproject.com/
2. DRF docs: https://www.django-rest-framework.org/
3. Contact: admin@leez.com

---

**Built with ❤️ for Leez Burger House**
# leez_CRM
