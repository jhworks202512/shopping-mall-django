# Shopping Mall API - Django REST Framework

E-Commerce RESTful API built with Django REST Framework, following the E-Commerce API implementation specification.

## 🚀 Tech Stack

- **Python**: 3.13+
- **Framework**: Django 6.0.1
- **REST API**: Django REST Framework 3.16.1
- **Authentication**: JWT (djangorestframework-simplejwt)
- **Database**: SQLite (development)
- **Package Manager**: UV

## 📋 Features

- ✅ JWT-based authentication & authorization
- ✅ User management (registration, login, profile)
- ✅ Category management
- ✅ Product management with category relations
- ✅ Shopping cart functionality
- ✅ Order creation from cart
- ✅ Order status management
- ✅ Stock management with transactions
- ✅ Automatic price snapshots in orders
- ✅ Admin interface

## 🛠️ Installation

### Prerequisites

- Python 3.13+
- UV package manager

### Setup

```bash
# Clone the repository
cd shopping-mall-django

# UV will automatically create virtual environment and install dependencies
uv sync

# Run migrations
uv run python manage.py migrate

# Create superuser (optional)
uv run python manage.py createsuperuser

# Run development server
uv run python manage.py runserver
```

The API will be available at `http://localhost:8000`

## 📚 API Documentation

### Base URL
```
http://localhost:8000
```

### Authentication

#### Register
```http
POST /auth/register/
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123",
  "name": "John Doe",
  "phone": "010-1234-5678",
  "address": "Seoul, Korea"
}
```

#### Login
```http
POST /auth/login/
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "name": "John Doe"
  }
}
```

### Users (🔒 Authentication Required)

#### Get All Users
```http
GET /users/
Authorization: Bearer {token}
```

#### Get My Profile
```http
GET /users/me/
Authorization: Bearer {token}
```

#### Update User
```http
PUT /users/{id}/
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "Jane Doe",
  "phone": "010-9999-8888"
}
```

#### Delete User
```http
DELETE /users/{id}/
Authorization: Bearer {token}
```

### Categories

#### Create Category
```http
POST /categories/
Content-Type: application/json

{
  "name": "Electronics",
  "description": "Electronic devices and accessories"
}
```

#### Get All Categories
```http
GET /categories/
```

#### Get Category Detail
```http
GET /categories/{id}/
```

#### Update Category
```http
PUT /categories/{id}/
Content-Type: application/json

{
  "name": "Updated Name",
  "description": "Updated description"
}
```

#### Delete Category
```http
DELETE /categories/{id}/
```

### Products

#### Create Product
```http
POST /products/
Content-Type: application/json

{
  "name": "iPhone 15 Pro",
  "description": "Latest iPhone",
  "price": 1500000,
  "stock": 50,
  "category_id": 1,
  "image_url": "https://example.com/image.jpg"
}
```

#### Get All Products
```http
GET /products/
GET /products/?categoryId=1  # Filter by category
```

#### Get Product Detail
```http
GET /products/{id}/
```

#### Update Product
```http
PUT /products/{id}/
Content-Type: application/json

{
  "price": 1450000,
  "stock": 45
}
```

#### Delete Product
```http
DELETE /products/{id}/
```

### Cart (🔒 Authentication Required)

#### Add to Cart
```http
POST /cart/
Authorization: Bearer {token}
Content-Type: application/json

{
  "product_id": 1,
  "quantity": 2
}
```

#### Get My Cart
```http
GET /cart/
Authorization: Bearer {token}
```

#### Update Cart Item
```http
PUT /cart/{id}/
Authorization: Bearer {token}
Content-Type: application/json

{
  "quantity": 3
}
```

#### Remove from Cart
```http
DELETE /cart/{id}/
Authorization: Bearer {token}
```

#### Clear Cart
```http
DELETE /cart/clear/
Authorization: Bearer {token}
```

### Orders (🔒 Authentication Required)

#### Create Order from Cart
```http
POST /orders/from_cart/
Authorization: Bearer {token}
Content-Type: application/json

{
  "shipping_address": "Seoul, Gangnam-gu"
}
```

#### Create Order Directly
```http
POST /orders/
Authorization: Bearer {token}
Content-Type: application/json

{
  "shipping_address": "Seoul, Gangnam-gu",
  "items": [
    {
      "product_id": 1,
      "quantity": 2,
      "price": 1500000
    }
  ]
}
```

#### Get All Orders
```http
GET /orders/
Authorization: Bearer {token}
```

#### Get My Orders
```http
GET /orders/my_orders/
Authorization: Bearer {token}
```

#### Get Order Detail
```http
GET /orders/{id}/
Authorization: Bearer {token}
```

#### Update Order Status
```http
PUT /orders/{id}/update_status/
Authorization: Bearer {token}
Content-Type: application/json

{
  "status": "paid"
}
```

**Valid Status Values:** `pending`, `paid`, `shipped`, `delivered`, `cancelled`

#### Cancel Order
```http
PUT /orders/{id}/cancel/
Authorization: Bearer {token}
```

## 🗄️ Database Schema

### Users
- id, email (unique), password (hashed), name, phone, address
- created_at, updated_at

### Categories
- id, name (unique), description
- created_at, updated_at

### Products
- id, name, description, price, stock, image_url, category_id (FK)
- created_at, updated_at

### Cart
- id, user_id (FK), product_id (FK), quantity
- Unique constraint: (user_id, product_id)
- created_at, updated_at

### Orders
- id, user_id (FK), total_amount, status, shipping_address
- created_at, updated_at

### OrderItems
- id, order_id (FK), product_id (FK), quantity, price (snapshot)
- created_at, updated_at

## 🔒 Security

- Passwords hashed with Django's default PBKDF2 algorithm
- JWT tokens for authentication (24-hour expiration)
- CSRF protection enabled
- Input validation with DRF serializers
- SQL injection prevention via ORM

## 🧪 Testing

```bash
# Run all tests
uv run python manage.py test

# Run specific app tests
uv run python manage.py test users
uv run python manage.py test products
uv run python manage.py test cart
uv run python manage.py test orders
```

## 📊 Admin Interface

Access the Django admin at `http://localhost:8000/admin/`

Create a superuser:
```bash
uv run python manage.py createsuperuser
```

## 🔄 Business Logic

### Stock Management
- Stock is decremented when order is created
- Stock is restored when order is cancelled
- Cannot cancel orders with status `shipped` or `delivered`
- Transactions ensure atomic operations

### Price Snapshots
- Order items store the price at the time of order creation
- Future price changes don't affect existing orders

### Order Status Flow
```
pending → paid → shipped → delivered
   ↓        ↓
cancelled  cancelled
```

## 🌱 Environment Variables

Create a `.env` file (optional):

```env
DEBUG=True
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///db.sqlite3
```

## 📝 API Response Format

### Success Response
```json
{
  "id": 1,
  "name": "Product Name",
  "price": 1000
}
```

### Error Response
```json
{
  "message": "Error message here"
}
```

## 🚧 Development

```bash
# Make migrations after model changes
uv run python manage.py makemigrations

# Apply migrations
uv run python manage.py migrate

# Create superuser
uv run python manage.py createsuperuser

# Run development server
uv run python manage.py runserver

# Run on specific port
uv run python manage.py runserver 8080
```

## 📦 Project Structure

```
shopping-mall-django/
├── config/              # Project settings
│   ├── settings.py      # Django settings
│   ├── urls.py          # Main URL configuration
│   └── wsgi.py
├── users/               # User & Auth app
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
├── categories/          # Category app
├── products/            # Product app
├── cart/                # Shopping cart app
├── orders/              # Order management app
├── manage.py
├── pyproject.toml
└── README.md
```

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📄 License

MIT License

## 👨‍💻 Author

Built with Django REST Framework following E-Commerce API specification