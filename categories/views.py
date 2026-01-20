from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from .models import Category
from .serializers import (
    CategorySerializer,
    CategoryDetailSerializer,
    CreateCategorySerializer,
    UpdateCategorySerializer
)


class CategoryViewSet(viewsets.ModelViewSet):
    """ViewSet for Category CRUD operations"""
    queryset = Category.objects.all()
    permission_classes = [AllowAny]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return CreateCategorySerializer
        elif self.action in ['update', 'partial_update']:
            return UpdateCategorySerializer
        elif self.action == 'retrieve':
            return CategoryDetailSerializer
        return CategorySerializer
    
    def create(self, request, *args, **kwargs):
        """Create a new category"""
        serializer = self.get_serializer(data=request.data)
        
        if serializer.is_valid():
            # Check if category name already exists
            if Category.objects.filter(name=serializer.validated_data['name']).exists():
                return Response(
                    {'message': 'Category with this name already exists'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            category = serializer.save()
            return Response(
                CategorySerializer(category).data,
                status=status.HTTP_201_CREATED
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def update(self, request, *args, **kwargs):
        """Update a category"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        
        if serializer.is_valid():
            # Check if new name already exists (excluding current instance)
            name = serializer.validated_data.get('name')
            if name and Category.objects.filter(name=name).exclude(id=instance.id).exists():
                return Response(
                    {'message': 'Category with this name already exists'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            category = serializer.save()
            return Response(CategorySerializer(category).data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def destroy(self, request, *args, **kwargs):
        """Delete a category"""
        instance = self.get_object()
        instance.delete()
        return Response(
            {'message': 'Category deleted successfully'},
            status=status.HTTP_200_OK
        )