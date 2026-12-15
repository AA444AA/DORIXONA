from datetime import date

from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import (DjangoModelPermissionsOrAnonReadOnly, IsAdminUser,
                                        IsAuthenticated)
from rest_framework.response import Response

from .models import VISIT_TIMES, Physician, Review, Visit
from .permissions import IsVisitOwnerOrStaff
from .serializers import PhysicianSerializer, ReviewSerializer, VisitSerializer


class PhysicianViewSet(viewsets.ModelViewSet):
    serializer_class = PhysicianSerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]
    pagination_class = None

    def get_queryset(self):
        queryset = Physician.objects.all()
        if not self.request.user.is_staff:
            queryset = queryset.filter(is_working=True)
        speciality = self.request.query_params.get('speciality')
        if speciality:
            queryset = queryset.filter(speciality=speciality)
        return queryset

    def free_hours(self, request, pk=None):
        physician = self.get_object()
        try:
            day = date.fromisoformat(request.query_params.get('day', ''))
        except ValueError:
            raise ValidationError({'day': 'Укажите дату в формате ГГГГ-ММ-ДД.'})
        if day.weekday() >= 5:
            return Response([])
        busy = set(physician.visits.filter(day=day).values_list('hour', flat=True))
        now = timezone.localtime()
        hours = [h for h, _ in VISIT_TIMES
                 if h not in busy and (day > now.date() or (day == now.date() and h > now.strftime('%H:%M')))]
        return Response(hours)

    def visits(self, request, pk=None):
        if not request.user.is_staff:
            return Response({'detail': 'Только для администрации.'}, status=status.HTTP_403_FORBIDDEN)
        physician = self.get_object()
        visits = physician.visits.select_related('patient', 'physician', 'review')
        return Response(VisitSerializer(visits, many=True).data)


class VisitViewSet(viewsets.ModelViewSet):
    serializer_class = VisitSerializer
    permission_classes = [IsAuthenticated, IsVisitOwnerOrStaff]

    def get_queryset(self):
        user = self.request.user
        queryset = Visit.objects.select_related('patient', 'physician', 'review')
        if not user.is_staff:
            queryset = queryset.filter(patient=user)
        today = timezone.localdate()
        when = self.request.query_params.get('when')
        if when == 'future':
            queryset = queryset.filter(day__gte=today).order_by('day', 'hour')
        elif when == 'past':
            queryset = queryset.filter(day__lt=today)
        return queryset

    def perform_create(self, serializer):
        serializer.save(patient=self.request.user)

    def perform_destroy(self, instance):
        if instance.patient == self.request.user and instance.day < timezone.localdate():
            raise ValidationError({'detail': 'Прошедший приём отменить нельзя.'})
        instance.delete()

    def leave_review(self, request, pk=None):
        visit = self.get_object()
        if visit.patient != request.user:
            return Response({'detail': 'Оценить можно только свой приём.'}, status=status.HTTP_403_FORBIDDEN)
        if visit.day > timezone.localdate():
            raise ValidationError({'detail': 'Приём ещё не состоялся.'})
        if hasattr(visit, 'review'):
            raise ValidationError({'detail': 'Вы уже оценили этот приём.'})
        serializer = ReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(visit=visit)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ReviewViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ReviewSerializer
    permission_classes = [IsAdminUser]
    queryset = Review.objects.select_related('visit__patient', 'visit__physician')
