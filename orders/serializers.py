from rest_framework import serializers
from .models import Order, OrderItem
from products.serializers import ProductListSerializer
from users.serializers import UserSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    """Serializer for OrderItem with product details"""
    product = ProductListSerializer(read_only=True)
    
    class Meta:
        model = OrderItem
        fields = ['id', 'order', 'product', 'quantity', 'price', 'created_at', 'updated_at']
        read_only_fields = ['id', 'order', 'created_at', 'updated_at']


class OrderSerializer(serializers.ModelSerializer):
    """Serializer for Order with items"""
    items = OrderItemSerializer(many=True, read_only=True)
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id', 'user', 'total_amount', 'status', 
            'shipping_address', 'items', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'total_amount', 'created_at', 'updated_at']


class OrderListSerializer(serializers.ModelSerializer):
    """Serializer for Order list view - minimal fields"""
    items_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Order
        fields = [
            'id', 'user', 'total_amount', 'status', 
            'shipping_address', 'items_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'total_amount', 'created_at', 'updated_at']
    
    def get_items_count(self, obj):
        return obj.items.count()


class CreateOrderFromCartSerializer(serializers.Serializer):
    """Serializer for creating order from cart"""
    shipping_address = serializers.CharField(required=True)


class CreateOrderItemSerializer(serializers.Serializer):
    """Serializer for order item creation"""
    product_id = serializers.IntegerField(required=True)
    quantity = serializers.IntegerField(required=True, min_value=1)
    price = serializers.DecimalField(max_digits=10, decimal_places=2, required=True, min_value=0)
    
    def validate_product_id(self, value):
        from products.models import Product
        if not Product.objects.filter(id=value).exists():
            raise serializers.ValidationError("Product with this ID does not exist")
        return value


class CreateOrderSerializer(serializers.Serializer):
    """Serializer for creating order directly"""
    shipping_address = serializers.CharField(required=True)
    items = CreateOrderItemSerializer(many=True, required=True)
    
    def validate_items(self, value):
        if not value or len(value) == 0:
            raise serializers.ValidationError("Order must have at least one item")
        return value


class UpdateOrderStatusSerializer(serializers.Serializer):
    """Serializer for updating order status"""
    status = serializers.ChoiceField(
        choices=['pending', 'paid', 'shipped', 'delivered', 'cancelled'],
        required=True
    )