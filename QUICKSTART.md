# Quick Start Guide - Django Shopping Mall API

Get up and running in 5 minutes! 🚀

## Prerequisites

- Python 3.13+
- UV package manager installed

## Installation Steps

### 1. Navigate to Project

```bash
cd shopping-mall-django
```

### 2. Install Dependencies

```bash
uv sync
```

### 3. Setup Database

```bash
uv run python manage.py migrate
```

### 4. Run Server

```bash
uv run python manage.py runserver
```

Server will start at: **http://localhost:8000**

## Test the API

### Option 1: Run E2E Test Script

In a new terminal (keep server running):

```bash
uv run python test_api.py
```

This will automatically test all endpoints!

### Option 2: Manual Testing

**1. Register a User:**

```bash
curl -X POST http://localhost:8000/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "test123",
    "name": "Test User"
  }'
```

**2. Login:**

```bash
curl -X POST http://localhost:8000/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "test123"
  }'
```

Copy the `access_token` from the response.

**3. Get Your Profile:**

```bash
curl http://localhost:8000/users/me/ \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## API Endpoints

| Endpoint | Method | Auth Required | Description |
|----------|--------|---------------|-------------|
| `/auth/register/` | POST | ❌ | Register new user |
| `/auth/login/` | POST | ❌ | Login user |
| `/users/me/` | GET | ✅ | Get current user profile |
| `/categories/` | GET/POST | ❌ | List/Create categories |
| `/products/` | GET/POST | ❌ | List/Create products |
| `/cart/` | GET/POST | ✅ | View/Add to cart |
| `/orders/from_cart/` | POST | ✅ | Create order from cart |
| `/orders/my_orders/` | GET | ✅ | View my orders |
| `/orders/{id}/cancel/` | PUT | ✅ | Cancel order |

## Complete Flow Example

```bash
# 1. Register
curl -X POST http://localhost:8000/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"email":"user@test.com","password":"pass123","name":"User"}'

# 2. Create Category
curl -X POST http://localhost:8000/categories/ \
  -H "Content-Type: application/json" \
  -d '{"name":"Electronics","description":"Electronic items"}'

# 3. Create Product
curl -X POST http://localhost:8000/products/ \
  -H "Content-Type: application/json" \
  -d '{"name":"iPhone","price":"1000","stock":50,"category_id":1}'

# 4. Add to Cart (use your token)
curl -X POST http://localhost:8000/cart/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"product_id":1,"quantity":2}'

# 5. Create Order
curl -X POST http://localhost:8000/orders/from_cart/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"shipping_address":"123 Main St"}'
```

## Access Admin Panel

1. Create superuser:
```bash
uv run python manage.py createsuperuser
```

2. Visit: **http://localhost:8000/admin/**

3. Login with superuser credentials

## Project Features

✅ JWT Authentication
✅ User Management
✅ Category & Product CRUD
✅ Shopping Cart
✅ Order Management
✅ Stock Management
✅ Automatic Stock Updates
✅ Order Cancellation with Stock Restoration

## Tech Stack

- **Django**: 6.0.1
- **Django REST Framework**: 3.16.1
- **JWT**: djangorestframework-simplejwt
- **Database**: SQLite (development)
- **Package Manager**: UV

## Next Steps

📖 Read [README.md](README.md) for full API documentation
📖 Read [INSTALLATION.md](INSTALLATION.md) for detailed setup
🧪 Run `uv run python test_api.py` for E2E tests
🔒 Configure production settings for deployment

## Troubleshooting

**Server won't start?**
```bash
uv run python manage.py check
```

**Database errors?**
```bash
uv run python manage.py migrate
```

**Dependencies missing?**
```bash
uv sync
```

---

**Happy coding! 🎉**

For full documentation, see [README.md](README.md)