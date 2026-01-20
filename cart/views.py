from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from .models import Cart
from products.models import Product
from .serializers import (
    CartSerializer,
    AddToCartSerializer,
    UpdateCartSerializer
)


class CartViewSet(viewsets.ModelViewSet):
    """ViewSet for Cart operations"""
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get cart items for current user"""
        return Cart.objects.filter(user=self.request.user).select_related('product', 'product__category')
    
    def list(self, request, *args, **kwargs):
        """Get all cart items for current user"""
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    def create(self, request, *args, **kwargs):
        """Add item to cart"""
        serializer = AddToCartSerializer(data=request.data)
        
        if serializer.is_valid():
            product_id = serializer.validated_data['product_id']
            quantity = serializer.validated_data['quantity']
            
            try:
                product = Product.objects.get(id=product_id)
            except Product.DoesNotExist:
                return Response(
                    {'message': f'Product with ID {product_id} not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Check if item already exists in cart
            cart_item, created = Cart.objects.get_or_create(
                user=request.user,
                product=product,
                defaults={'quantity': quantity}
            )
            
            if not created:
                # Update quantity if item already exists
                cart_item.quantity += quantity
                
                # Check stock
                if cart_item.quantity > product.stock:
                    return Response(
                        {'message': 'Not enough stock available'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                cart_item.save()
            
            return Response(
                CartSerializer(cart_item).data,
                status=status.HTTP_201_CREATED
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def update(self, request, *args, **kwargs):
        """Update cart item quantity"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = UpdateCartSerializer(instance, data=request.data, partial=partial)
        
        if serializer.is_valid():
            quantity = serializer.validated_data['quantity']
            
            # Check stock
            if quantity > instance.product.stock:
                return Response(
                    {'message': 'Not enough stock available'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            instance.quantity = quantity
            instance.save()
            
            return Response(CartSerializer(instance).data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def destroy(self, request, *args, **kwargs):
        """Remove item from cart"""
        instance = self.get_object()
        instance.delete()
        return Response(
            {'message': 'Cart item removed successfully'},
            status=status.HTTP_200_OK
        )
    
    @action(detail=False, methods=['delete'], permission_classes=[IsAuthenticated])
    def clear(self, request):
        """Clear all items from cart"""
        Cart.objects.filter(user=request.user).delete()
        return Response(
            {'message': 'Cart cleared successfully'},
            status=status.HTTP_200_OK
        )