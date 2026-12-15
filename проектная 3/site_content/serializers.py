from rest_framework import serializers

from .models import GalleryPhoto, Notice


class NoticeSerializer(serializers.ModelSerializer):
    type_name = serializers.CharField(source='get_type_display', read_only=True)

    class Meta:
        model = Notice
        fields = ['id', 'type', 'type_name', 'title', 'body', 'starts', 'ends', 'picture',
                  'published', 'created_at']

    def validate(self, data):
        starts = data.get('starts')
        ends = data.get('ends')
        if starts and ends and ends < starts:
            raise serializers.ValidationError({'ends': 'Дата окончания раньше даты начала.'})
        return data


class GalleryPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = GalleryPhoto
        fields = ['id', 'caption', 'file', 'position']
