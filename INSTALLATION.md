# Django Shopping Mall API - Installation Guide

Complete installation guide for setting up the Django REST Framework E-Commerce API.

## 📋 Prerequisites

### Required Software

- **Python**: 3.13 or higher
- **UV**: Python package manager (recommended)
- **Git**: For version control

### Installing UV (if not installed)

**Windows (PowerShell):**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Using pip:**
```bash
pip install uv
```

---

## 🚀 Quick Start

### 1. Clone or Download the Project

```bash
cd shopping-mall-django
```

### 2. Install Dependencies

UV will automatically create a virtual environment and install all dependencies:

```bash
uv sync
```

This will install:
- Django 6.0.1
- Django REST Framework 3.16.1
- djangorestframework-simplejwt 5.5.1
- python-dotenv 1.2.1

### 3. Run Database Migrations

```bash
uv run python manage.py migrate
```

This will create the SQLite database (`db.sqlite3`) and all necessary tables:
- users
- categories
- products
- cart
- orders
- order_items

### 4. Create a Superuser (Optional)

To access the Django admin interface:

```bash
uv run python manage.py createsuperuser
```

Follow the prompts:
- Email: your@email.com
- Name: Your Name
- Password: (minimum 6 characters)

### 5. Start the Development Server

```bash
uv run python manage.py runserver
```

The API will be available at: **http://localhost:8000**

---

## 🔧 Detailed Setup

### Project Structure

```
shopping-mall-django/
├── config/              # Django project settings
│   ├── settings.py      # Main settings
│   ├── urls.py          # Root URL configuration
│   ├── wsgi.py          # WSGI application
│   └── asgi.py          # ASGI application
│
├── users/               # User management & authentication
│   ├── models.py        # Custom User model
│   ├── serializers.py   # User & Auth serializers
│   ├── views.py         # Auth & User views
│   ├── urls.py          # User routes
│   └── admin.py         # Admin configuration
│
├── categories/          # Category management
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
├── products/            # Product management
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
├── cart/                # Shopping cart
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
├── orders/              # Order management
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
├── manage.py            # Django management script
├── pyproject.toml       # UV dependencies
├── db.sqlite3           # SQLite database (created after migrate)
├── test_api.py          # E2E test script
└── README.md            # Main documentation
```

### Database Configuration

The project uses SQLite by default (configured in `config/settings.py`):

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

**For Production (PostgreSQL):**

1. Install PostgreSQL adapter:
```bash
uv add psycopg2-binary
```

2. Update `config/settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'shopping_mall',
        'USER': 'your_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### Environment Variables (Optional)

Create a `.env` file in the project root:

```env
# Django Settings
DEBUG=True
SECRET_KEY=your-secret-key-here

# Database (if using PostgreSQL)
DB_NAME=shopping_mall
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432

# JWT Settings
JWT_ACCESS_TOKEN_LIFETIME_DAYS=1
JWT_REFRESH_TOKEN_LIFETIME_DAYS=7
```

Then update `config/settings.py` to use these variables:

```python
from dotenv import load_dotenv
import os

load_dotenv()

SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-default-key')
DEBUG = os.getenv('DEBUG', 'True') == 'True'
```

---

## 🧪 Testing the Installation

### 1. Run System Check

```bash
uv run python manage.py check
```

Expected output: `System check identified no issues (0 silenced).`

### 2. Run E2E Tests

With the server running in one terminal:

```bash
uv run python manage.py runserver
```

In another terminal, run the test script:

```bash
uv run python test_api.py
```

This will test the complete flow:
- ✅ User registration
- ✅ User login
- ✅ Get user profile
- ✅ Create category
- ✅ Create product
- ✅ Add to cart
- ✅ Create order from cart
- ✅ Order cancellation
- ✅ Stock management

### 3. Access Admin Interface

1. Start the server:
```bash
uv run python manage.py runserver
```

2. Navigate to: **http://localhost:8000/admin/**

3. Login with your superuser credentials

4. You can manage:
   - Users
   - Categories
   - Products
   - Cart items
   - Orders & Order items

---

## 📡 API Testing

### Using curl

**Register a new user:**
```bash
curl -X POST http://localhost:8000/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "test123456",
    "name": "John Doe"
  }'
```

**Login:**
```bash
curl -X POST http://localhost:8000/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "test123456"
  }'
```

**Get user profile (with token):**
```bash
curl http://localhost:8000/users/me/ \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### Using Python requests

```python
import requests

# Register
response = requests.post('http://localhost:8000/auth/register/', json={
    'email': 'test@example.com',
    'password': 'test123456',
    'name': 'Test User'
})
data = response.json()
token = data['access_token']

# Get profile
response = requests.get('http://localhost:8000/users/me/', 
    headers={'Authorization': f'Bearer {token}'})
print(response.json())
```

---

## 🔍 Troubleshooting

### Issue: "No module named 'rest_framework'"

**Solution:**
```bash
uv sync
```

### Issue: "Table doesn't exist"

**Solution:**
```bash
uv run python manage.py migrate
```

### Issue: "CSRF verification failed"

**Solution:** The API uses JWT authentication, not session-based auth. Make sure you're sending the JWT token in the Authorization header, not using cookies.

### Issue: Port 8000 already in use

**Solution:** Use a different port:
```bash
uv run python manage.py runserver 8080
```

### Issue: Permission denied errors

**Solution:** Make sure you're using the UV environment:
```bash
uv run python manage.py <command>
```

### Issue: Migration conflicts

**Solution:** Delete the database and recreate:
```bash
rm db.sqlite3
rm -rf */migrations/
uv run python manage.py makemigrations users
uv run python manage.py makemigrations categories products cart orders
uv run python manage.py migrate
```

---

## 🚀 Production Deployment

### Security Checklist

- [ ] Set `DEBUG = False` in production
- [ ] Use a strong `SECRET_KEY` (store in environment variable)
- [ ] Use PostgreSQL or MySQL instead of SQLite
- [ ] Configure `ALLOWED_HOSTS` properly
- [ ] Use HTTPS (configure SSL/TLS)
- [ ] Set up proper CORS headers
- [ ] Enable security middleware
- [ ] Use environment variables for sensitive data
- [ ] Set up logging and monitoring
- [ ] Configure static files serving (Whitenoise or CDN)

### Deployment Options

**1. Using Gunicorn (Linux/macOS):**

```bash
uv add gunicorn
uv run gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

**2. Using Waitress (Windows):**

```bash
uv add waitress
uv run waitress-serve --port=8000 config.wsgi:application
```

**3. Using Docker:**

Create `Dockerfile`:
```dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY pyproject.toml .
RUN pip install uv && uv sync

COPY . .

RUN uv run python manage.py collectstatic --noinput
RUN uv run python manage.py migrate

EXPOSE 8000

CMD ["uv", "run", "gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
```

Build and run:
```bash
docker build -t shopping-mall-api .
docker run -p 8000:8000 shopping-mall-api
```

---

## 📚 Additional Resources

### Django Commands Reference

```bash
# Create new app
uv run python manage.py startapp app_name

# Make migrations
uv run python manage.py makemigrations

# Apply migrations
uv run python manage.py migrate

# Create superuser
uv run python manage.py createsuperuser

# Run development server
uv run python manage.py runserver

# Open Django shell
uv run python manage.py shell

# Run tests
uv run python manage.py test

# Collect static files
uv run python manage.py collectstatic
```

### Useful Development Commands

```bash
# Check for issues
uv run python manage.py check

# Show migrations
uv run python manage.py showmigrations

# SQL for migration
uv run python manage.py sqlmigrate app_name migration_name

# Database shell
uv run python manage.py dbshell

# Clear database (SQLite only)
rm db.sqlite3
uv run python manage.py migrate
```

---

## 🤝 Support

If you encounter any issues:

1. Check the [README.md](README.md) for API documentation
2. Review Django logs in the console
3. Check `db.sqlite3` exists and has correct permissions
4. Verify UV environment is activated
5. Ensure all migrations are applied

---

## 📄 License

MIT License - See LICENSE file for details

---

**Happy Coding! 🎉**