from rest_framework import serializers
from .models import Cart
from products.serializers import ProductSerializer


class CartSerializer(serializers.ModelSerializer):
    """Serializer for Cart with product details"""
    product = ProductSerializer(read_only=True)
    
    class Meta:
        model = Cart
        fields = ['id', 'user', 'product', 'quantity', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class AddToCartSerializer(serializers.Serializer):
    """Serializer for adding items to cart"""
    product_id = serializers.IntegerField(required=True)
    quantity = serializers.IntegerField(required=True, min_value=1)
    
    def validate_product_id(self, value):
        from products.models import Product
        if not Product.objects.filter(id=value).exists():
            raise serializers.ValidationError("Product with this ID does not exist")
        return value
    
    def validate(self, data):
        from products.models import Product
        product = Product.objects.get(id=data['product_id'])
        
        if data['quantity'] > product.stock:
            raise serializers.ValidationError({
                'quantity': 'Not enough stock available'
            })
        
        return data


class UpdateCartSerializer(serializers.Serializer):
    """Serializer for updating cart item quantity"""
    quantity = serializers.IntegerField(required=True, min_value=1)
    
    def validate(self, data):
        cart_item = self.instance
        if cart_item and data['quantity'] > cart_item.product.stock:
            raise serializers.ValidationError({
                'quantity': 'Not enough stock available'
            })
        
        return data