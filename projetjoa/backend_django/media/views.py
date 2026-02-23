from rest_framework import viewsets
from .models import MediaItem
from .serializers import MediaItemSerializer


class MediaItemViewSet(viewsets.ModelViewSet):
    """API CRUD pour MediaItem (équivalent du MediaItemsController .NET)."""
    queryset = MediaItem.objects.all()
    serializer_class = MediaItemSerializer
