from django.urls import path

from .views import GalleryViewSet, NoticeViewSet

crud = {'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}

urlpatterns = [
    path('notices/', NoticeViewSet.as_view({'get': 'list', 'post': 'create'})),
    path('notices/<int:pk>/', NoticeViewSet.as_view(crud)),
    path('gallery/', GalleryViewSet.as_view({'get': 'list', 'post': 'create'})),
    path('gallery/<int:pk>/', GalleryViewSet.as_view(crud)),
]
