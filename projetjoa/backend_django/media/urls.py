from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MediaItemViewSet

router = DefaultRouter()
router.register(r"MediaItems", MediaItemViewSet, basename="mediaitem")

urlpatterns = [
    path("", include(router.urls)),
]
