#!/usr/bin/env python
"""
E2E Test Script for Shopping Mall API
Tests the complete flow from registration to order cancellation
"""

import requests
import json
from decimal import Decimal

BASE_URL = "http://127.0.0.1:8000"

# Test data storage
test_data = {
    'token': None,
    'user_id': None,
    'category_id': None,
    'product_id': None,
    'cart_item_id': None,
    'order_id': None,
}

def print_section(title):
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def print_result(test_name, success, response=None):
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status} - {test_name}")
    if response and not success:
        print(f"   Response: {response.text[:200]}")

def test_register():
    print_section("Test 1: User Registration")
    
    url = f"{BASE_URL}/auth/register/"
    payload = {
        "email": "test@example.com",
        "password": "test123456",
        "name": "Test User",
        "phone": "010-1234-5678",
        "address": "Seoul, Korea"
    }
    
    response = requests.post(url, json=payload)
    success = response.status_code == 201
    
    if success:
        data = response.json()
        test_data['token'] = data.get('access_token')
        test_data['user_id'] = data.get('user', {}).get('id')
        print(f"   Token: {test_data['token'][:50]}...")
        print(f"   User ID: {test_data['user_id']}")
    
    print_result("Register new user", success, response)
    return success

def test_login():
    print_section("Test 2: User Login")
    
    url = f"{BASE_URL}/auth/login/"
    payload = {
        "email": "test@example.com",
        "password": "test123456"
    }
    
    response = requests.post(url, json=payload)
    success = response.status_code == 200
    
    if success:
        data = response.json()
        print(f"   Login successful")
    
    print_result("Login with credentials", success, response)
    return success

def test_get_profile():
    print_section("Test 3: Get User Profile")
    
    url = f"{BASE_URL}/users/me/"
    headers = {"Authorization": f"Bearer {test_data['token']}"}
    
    response = requests.get(url, headers=headers)
    success = response.status_code == 200
    
    if success:
        data = response.json()
        print(f"   Email: {data.get('email')}")
        print(f"   Name: {data.get('name')}")
    
    print_result("Get user profile", success, response)
    return success

def test_create_category():
    print_section("Test 4: Create Category")
    
    url = f"{BASE_URL}/categories/"
    payload = {
        "name": "Electronics",
        "description": "Electronic devices and accessories"
    }
    
    response = requests.post(url, json=payload)
    success = response.status_code == 201
    
    if success:
        data = response.json()
        test_data['category_id'] = data.get('id')
        print(f"   Category ID: {test_data['category_id']}")
        print(f"   Name: {data.get('name')}")
    
    print_result("Create category", success, response)
    return success

def test_get_categories():
    print_section("Test 5: Get All Categories")
    
    url = f"{BASE_URL}/categories/"
    response = requests.get(url)
    success = response.status_code == 200
    
    if success:
        data = response.json()
        print(f"   Total categories: {len(data)}")
    
    print_result("Get all categories", success, response)
    return success

def test_create_product():
    print_section("Test 6: Create Product")
    
    url = f"{BASE_URL}/products/"
    payload = {
        "name": "iPhone 15 Pro",
        "description": "Latest iPhone model",
        "price": "1500000.00",
        "stock": 50,
        "category_id": test_data['category_id'],
        "image_url": "https://example.com/iphone.jpg"
    }
    
    response = requests.post(url, json=payload)
    success = response.status_code == 201
    
    if success:
        data = response.json()
        test_data['product_id'] = data.get('id')
        print(f"   Product ID: {test_data['product_id']}")
        print(f"   Name: {data.get('name')}")
        print(f"   Price: {data.get('price')}")
        print(f"   Stock: {data.get('stock')}")
    
    print_result("Create product", success, response)
    return success

def test_get_products():
    print_section("Test 7: Get All Products")
    
    url = f"{BASE_URL}/products/"
    response = requests.get(url)
    success = response.status_code == 200
    
    if success:
        data = response.json()
        print(f"   Total products: {len(data)}")
    
    print_result("Get all products", success, response)
    return success

def test_add_to_cart():
    print_section("Test 8: Add Product to Cart")
    
    url = f"{BASE_URL}/cart/"
    headers = {"Authorization": f"Bearer {test_data['token']}"}
    payload = {
        "product_id": test_data['product_id'],
        "quantity": 2
    }
    
    response = requests.post(url, json=payload, headers=headers)
    success = response.status_code == 201
    
    if success:
        data = response.json()
        test_data['cart_item_id'] = data.get('id')
        print(f"   Cart Item ID: {test_data['cart_item_id']}")
        print(f"   Quantity: {data.get('quantity')}")
    
    print_result("Add to cart", success, response)
    return success

def test_get_cart():
    print_section("Test 9: Get Cart Items")
    
    url = f"{BASE_URL}/cart/"
    headers = {"Authorization": f"Bearer {test_data['token']}"}
    
    response = requests.get(url, headers=headers)
    success = response.status_code == 200
    
    if success:
        data = response.json()
        print(f"   Cart items: {len(data)}")
        if data:
            print(f"   First item quantity: {data[0].get('quantity')}")
    
    print_result("Get cart items", success, response)
    return success

def test_update_cart():
    print_section("Test 10: Update Cart Item Quantity")
    
    url = f"{BASE_URL}/cart/{test_data['cart_item_id']}/"
    headers = {"Authorization": f"Bearer {test_data['token']}"}
    payload = {
        "quantity": 3
    }
    
    response = requests.put(url, json=payload, headers=headers)
    success = response.status_code == 200
    
    if success:
        data = response.json()
        print(f"   Updated quantity: {data.get('quantity')}")
    
    print_result("Update cart quantity", success, response)
    return success

def test_create_order_from_cart():
    print_section("Test 11: Create Order from Cart")
    
    url = f"{BASE_URL}/orders/from_cart/"
    headers = {"Authorization": f"Bearer {test_data['token']}"}
    payload = {
        "shipping_address": "Seoul, Gangnam-gu, Teheran-ro 123"
    }
    
    response = requests.post(url, json=payload, headers=headers)
    success = response.status_code == 201
    
    if success:
        data = response.json()
        test_data['order_id'] = data.get('id')
        print(f"   Order ID: {test_data['order_id']}")
        print(f"   Total Amount: {data.get('total_amount')}")
        print(f"   Status: {data.get('status')}")
        print(f"   Items: {len(data.get('items', []))}")
    
    print_result("Create order from cart", success, response)
    return success

def test_get_cart_after_order():
    print_section("Test 12: Verify Cart is Empty After Order")
    
    url = f"{BASE_URL}/cart/"
    headers = {"Authorization": f"Bearer {test_data['token']}"}
    
    response = requests.get(url, headers=headers)
    success = response.status_code == 200 and len(response.json()) == 0
    
    if response.status_code == 200:
        data = response.json()
        print(f"   Cart items: {len(data)} (should be 0)")
    
    print_result("Cart cleared after order", success, response)
    return success

def test_get_my_orders():
    print_section("Test 13: Get My Orders")
    
    url = f"{BASE_URL}/orders/my_orders/"
    headers = {"Authorization": f"Bearer {test_data['token']}"}
    
    response = requests.get(url, headers=headers)
    success = response.status_code == 200
    
    if success:
        data = response.json()
        print(f"   Total orders: {len(data)}")
        if data:
            print(f"   First order status: {data[0].get('status')}")
    
    print_result("Get my orders", success, response)
    return success

def test_get_order_detail():
    print_section("Test 14: Get Order Detail")
    
    url = f"{BASE_URL}/orders/{test_data['order_id']}/"
    headers = {"Authorization": f"Bearer {test_data['token']}"}
    
    response = requests.get(url, headers=headers)
    success = response.status_code == 200
    
    if success:
        data = response.json()
        print(f"   Order ID: {data.get('id')}")
        print(f"   Status: {data.get('status')}")
        print(f"   Total: {data.get('total_amount')}")
        print(f"   Items: {len(data.get('items', []))}")
    
    print_result("Get order detail", success, response)
    return success

def test_check_stock_decreased():
    print_section("Test 15: Verify Stock Decreased")
    
    url = f"{BASE_URL}/products/{test_data['product_id']}/"
    response = requests.get(url)
    success = response.status_code == 200
    
    if success:
        data = response.json()
        expected_stock = 50 - 3  # 50 initial - 3 ordered
        actual_stock = data.get('stock')
        print(f"   Expected stock: {expected_stock}")
        print(f"   Actual stock: {actual_stock}")
        success = actual_stock == expected_stock
    
    print_result("Stock decreased correctly", success, response)
    return success

def test_cancel_order():
    print_section("Test 16: Cancel Order")
    
    url = f"{BASE_URL}/orders/{test_data['order_id']}/cancel/"
    headers = {"Authorization": f"Bearer {test_data['token']}"}
    
    response = requests.put(url, headers=headers)
    success = response.status_code == 200
    
    if success:
        data = response.json()
        print(f"   Order status: {data.get('status')}")
        success = data.get('status') == 'cancelled'
    
    print_result("Cancel order", success, response)
    return success

def test_check_stock_restored():
    print_section("Test 17: Verify Stock Restored After Cancellation")
    
    url = f"{BASE_URL}/products/{test_data['product_id']}/"
    response = requests.get(url)
    success = response.status_code == 200
    
    if success:
        data = response.json()
        expected_stock = 50  # Back to original
        actual_stock = data.get('stock')
        print(f"   Expected stock: {expected_stock}")
        print(f"   Actual stock: {actual_stock}")
        success = actual_stock == expected_stock
    
    print_result("Stock restored after cancellation", success, response)
    return success

def test_stock_validation():
    print_section("Test 18: Stock Validation (Should Fail)")
    
    url = f"{BASE_URL}/cart/"
    headers = {"Authorization": f"Bearer {test_data['token']}"}
    payload = {
        "product_id": test_data['product_id'],
        "quantity": 100  # More than stock (50)
    }
    
    response = requests.post(url, json=payload, headers=headers)
    success = response.status_code == 400
    
    if success:
        print(f"   Correctly rejected: stock insufficient")
    
    print_result("Stock validation works", success, response)
    return success

def main():
    print("\n" + "="*60)
    print("  SHOPPING MALL API E2E TEST SUITE")
    print("  Testing Django REST Framework Implementation")
    print("="*60)
    print(f"\nBase URL: {BASE_URL}")
    print("Make sure the server is running: uv run python manage.py runserver\n")
    
    tests = [
        test_register,
        test_login,
        test_get_profile,
        test_create_category,
        test_get_categories,
        test_create_product,
        test_get_products,
        test_add_to_cart,
        test_get_cart,
        test_update_cart,
        test_create_order_from_cart,
        test_get_cart_after_order,
        test_get_my_orders,
        test_get_order_detail,
        test_check_stock_decreased,
        test_cancel_order,
        test_check_stock_restored,
        test_stock_validation,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ FAIL - {test.__name__}: {str(e)}")
            failed += 1
    
    print_section("TEST SUMMARY")
    print(f"Total Tests: {len(tests)}")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    print(f"Success Rate: {(passed/len(tests)*100):.1f}%")
    print("="*60)
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED! 🎉\n")
        return 0
    else:
        print(f"\n⚠️  {failed} TEST(S) FAILED\n")
        return 1

if __name__ == "__main__":
    exit(main())