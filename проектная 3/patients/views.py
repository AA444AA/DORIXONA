from django.contrib.auth.models import User
from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from medical.models import Visit
from medical.serializers import VisitSerializer

from .serializers import SignUpSerializer, UserSerializer


class SignUpViewSet(viewsets.GenericViewSet):
    serializer_class = SignUpSerializer
    permission_classes = [AllowAny]

    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class MeViewSet(viewsets.GenericViewSet):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request):
        return Response(self.get_serializer(request.user).data)

    def partial_update(self, request):
        serializer = self.get_serializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class PatientViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = User.objects.filter(is_staff=False).select_related('profile').order_by('last_name')
        search = self.request.query_params.get('q')
        if search:
            queryset = queryset.filter(last_name__icontains=search) | queryset.filter(
                first_name__icontains=search)
        return queryset

    def visits(self, request, pk=None):
        patient = self.get_object()
        queryset = Visit.objects.filter(patient=patient).select_related('physician')
        page = self.paginate_queryset(queryset)
        return self.get_paginated_response(VisitSerializer(page, many=True).data)
