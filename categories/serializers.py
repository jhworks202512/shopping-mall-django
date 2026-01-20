from rest_framework import serializers
from .models import Category


class CategorySerializer(serializers.ModelSerializer):
    """Serializer for Category with product count"""
    products_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'products_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_products_count(self, obj):
        return obj.products.count()


class CategoryDetailSerializer(serializers.ModelSerializer):
    """Serializer for Category detail with products"""
    from products.serializers import ProductListSerializer
    
    products = ProductListSerializer(many=True, read_only=True)
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'products', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class CreateCategorySerializer(serializers.ModelSerializer):
    """Serializer for creating a category"""
    
    class Meta:
        model = Category
        fields = ['name', 'description']
        extra_kwargs = {
            'name': {'required': True},
            'description': {'required': False},
        }


class UpdateCategorySerializer(serializers.ModelSerializer):
    """Serializer for updating a category"""
    
    class Meta:
        model = Category
        fields = ['name', 'description']
        extra_kwargs = {
            'name': {'required': False},
            'description': {'required': False},
        }