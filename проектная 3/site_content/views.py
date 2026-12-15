from rest_framework import viewsets
from rest_framework.permissions import DjangoModelPermissionsOrAnonReadOnly

from .models import GalleryPhoto, Notice
from .serializers import GalleryPhotoSerializer, NoticeSerializer


class NoticeViewSet(viewsets.ModelViewSet):
    serializer_class = NoticeSerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]

    def get_queryset(self):
        queryset = Notice.objects.all()
        if not self.request.user.is_staff:
            queryset = queryset.filter(published=True)
        notice_type = self.request.query_params.get('type')
        if notice_type:
            queryset = queryset.filter(type=notice_type)
        return queryset


class GalleryViewSet(viewsets.ModelViewSet):
    serializer_class = GalleryPhotoSerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]
    queryset = GalleryPhoto.objects.all()
