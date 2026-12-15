from django.urls import path

from .views import PhysicianViewSet, ReviewViewSet, VisitViewSet

physician_list = PhysicianViewSet.as_view({'get': 'list', 'post': 'create'})
physician_detail = PhysicianViewSet.as_view({
    'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy',
})
visit_list = VisitViewSet.as_view({'get': 'list', 'post': 'create'})
visit_detail = VisitViewSet.as_view({
    'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy',
})

urlpatterns = [
    path('physicians/', physician_list),
    path('physicians/<int:pk>/', physician_detail),
    path('physicians/<int:pk>/free-hours/', PhysicianViewSet.as_view({'get': 'free_hours'})),
    path('physicians/<int:pk>/visits/', PhysicianViewSet.as_view({'get': 'visits'})),
    path('visits/', visit_list),
    path('visits/<int:pk>/', visit_detail),
    path('visits/<int:pk>/review/', VisitViewSet.as_view({'post': 'leave_review'})),
    path('reviews/', ReviewViewSet.as_view({'get': 'list'})),
]
