from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from decimal import Decimal
from .models import Order, OrderItem
from cart.models import Cart
from products.models import Product
from .serializers import (
    OrderSerializer,
    OrderListSerializer,
    CreateOrderFromCartSerializer,
    CreateOrderSerializer,
    UpdateOrderStatusSerializer
)


class OrderViewSet(viewsets.ModelViewSet):
    """ViewSet for Order operations"""
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get orders for current user"""
        return Order.objects.filter(user=self.request.user).prefetch_related('items', 'items__product')
    
    def get_serializer_class(self):
        if self.action == 'list':
            return OrderListSerializer
        return OrderSerializer
    
    def list(self, request, *args, **kwargs):
        """Get all orders"""
        queryset = Order.objects.all().select_related('user').prefetch_related('items')
        serializer = OrderListSerializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_orders(self, request):
        """Get current user's orders"""
        queryset = self.get_queryset()
        serializer = OrderListSerializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def from_cart(self, request):
        """Create order from cart items"""
        serializer = CreateOrderFromCartSerializer(data=request.data)
        
        if serializer.is_valid():
            shipping_address = serializer.validated_data['shipping_address']
            
            # Get cart items
            cart_items = Cart.objects.filter(user=request.user).select_related('product')
            
            if not cart_items.exists():
                return Response(
                    {'message': 'Cart is empty'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Check stock for all items
            for cart_item in cart_items:
                if cart_item.quantity > cart_item.product.stock:
                    return Response(
                        {'message': f'Not enough stock for product: {cart_item.product.name}'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
            
            # Create order with transaction
            try:
                with transaction.atomic():
                    # Calculate total amount
                    total_amount = Decimal('0.00')
                    for cart_item in cart_items:
                        total_amount += cart_item.product.price * cart_item.quantity
                    
                    # Create order
                    order = Order.objects.create(
                        user=request.user,
                        total_amount=total_amount,
                        status='pending',
                        shipping_address=shipping_address
                    )
                    
                    # Create order items and update stock
                    for cart_item in cart_items:
                        OrderItem.objects.create(
                            order=order,
                            product=cart_item.product,
                            quantity=cart_item.quantity,
                            price=cart_item.product.price  # Price snapshot
                        )
                        
                        # Decrease stock
                        product = cart_item.product
                        product.stock -= cart_item.quantity
                        product.save()
                    
                    # Clear cart
                    cart_items.delete()
                    
                    # Return order with items
                    order.refresh_from_db()
                    return Response(
                        OrderSerializer(order).data,
                        status=status.HTTP_201_CREATED
                    )
            
            except Exception as e:
                return Response(
                    {'message': f'Failed to create order: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def create(self, request, *args, **kwargs):
        """Create order directly (not from cart)"""
        serializer = CreateOrderSerializer(data=request.data)
        
        if serializer.is_valid():
            shipping_address = serializer.validated_data['shipping_address']
            items_data = serializer.validated_data['items']
            
            # Validate all products exist and have enough stock
            for item_data in items_data:
                try:
                    product = Product.objects.get(id=item_data['product_id'])
                    if item_data['quantity'] > product.stock:
                        return Response(
                            {'message': f'Not enough stock for product: {product.name}'},
                            status=status.HTTP_400_BAD_REQUEST
                        )
                except Product.DoesNotExist:
                    return Response(
                        {'message': f'Product with ID {item_data["product_id"]} not found'},
                        status=status.HTTP_404_NOT_FOUND
                    )
            
            # Create order with transaction
            try:
                with transaction.atomic():
                    # Calculate total amount
                    total_amount = Decimal('0.00')
                    for item_data in items_data:
                        total_amount += Decimal(str(item_data['price'])) * item_data['quantity']
                    
                    # Create order
                    order = Order.objects.create(
                        user=request.user,
                        total_amount=total_amount,
                        status='pending',
                        shipping_address=shipping_address
                    )
                    
                    # Create order items and update stock
                    for item_data in items_data:
                        product = Product.objects.get(id=item_data['product_id'])
                        
                        OrderItem.objects.create(
                            order=order,
                            product=product,
                            quantity=item_data['quantity'],
                            price=item_data['price']  # Price snapshot
                        )
                        
                        # Decrease stock
                        product.stock -= item_data['quantity']
                        product.save()
                    
                    # Return order with items
                    order.refresh_from_db()
                    return Response(
                        OrderSerializer(order).data,
                        status=status.HTTP_201_CREATED
                    )
            
            except Exception as e:
                return Response(
                    {'message': f'Failed to create order: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['put'], permission_classes=[IsAuthenticated])
    def update_status(self, request, pk=None):
        """Update order status"""
        order = self.get_object()
        serializer = UpdateOrderStatusSerializer(data=request.data)
        
        if serializer.is_valid():
            new_status = serializer.validated_data['status']
            order.status = new_status
            order.save()
            
            return Response(OrderSerializer(order).data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['put'], permission_classes=[IsAuthenticated])
    def cancel(self, request, pk=None):
        """Cancel an order and restore stock"""
        order = self.get_object()
        
        # Check if user owns this order
        if order.user != request.user:
            return Response(
                {'message': 'You can only cancel your own orders'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if order can be cancelled
        if order.status in ['shipped', 'delivered']:
            return Response(
                {'message': 'Cannot cancel shipped or delivered orders'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if order.status == 'cancelled':
            return Response(
                {'message': 'Order is already cancelled'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Cancel order and restore stock
        try:
            with transaction.atomic():
                # Restore stock for all items
                order_items = OrderItem.objects.filter(order=order).select_related('product')
                
                for order_item in order_items:
                    product = order_item.product
                    product.stock += order_item.quantity
                    product.save()
                
                # Update order status
                order.status = 'cancelled'
                order.save()
                
                return Response(OrderSerializer(order).data)
        
        except Exception as e:
            return Response(
                {'message': f'Failed to cancel order: {str(e)}'},
                status=status.HTTP_400_BAD_REQUEST
            )