from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import MeViewSet, PatientViewSet, SignUpViewSet

urlpatterns = [
    path('auth/signup/', SignUpViewSet.as_view({'post': 'create'})),
    path('auth/login/', TokenObtainPairView.as_view()),
    path('auth/refresh/', TokenRefreshView.as_view()),
    path('me/', MeViewSet.as_view({'get': 'retrieve', 'patch': 'partial_update'})),
    path('patients/', PatientViewSet.as_view({'get': 'list'})),
    path('patients/<int:pk>/', PatientViewSet.as_view({'get': 'retrieve'})),
    path('patients/<int:pk>/visits/', PatientViewSet.as_view({'get': 'visits'})),
]
