from django.db.models import Avg
from django.utils import timezone
from rest_framework import serializers

from .models import Physician, Review, Visit


class PhysicianSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='get_category_display', read_only=True)
    average_score = serializers.SerializerMethodField()

    class Meta:
        model = Physician
        fields = ['id', 'last_name', 'first_name', 'speciality', 'category', 'category_name',
                  'room', 'about', 'photo', 'is_working', 'average_score']

    def get_average_score(self, obj):
        value = Review.objects.filter(visit__physician=obj).aggregate(avg=Avg('score'))['avg']
        return round(value, 1) if value else None


class ReviewSerializer(serializers.ModelSerializer):
    patient = serializers.CharField(source='visit.patient.get_full_name', read_only=True)
    physician = serializers.CharField(source='visit.physician.last_name', read_only=True)
    day = serializers.DateField(source='visit.day', read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'score', 'text', 'patient', 'physician', 'day', 'created_at']


class VisitSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.get_full_name', read_only=True)
    physician_name = serializers.StringRelatedField(source='physician', read_only=True)
    review = ReviewSerializer(read_only=True)
    is_finished = serializers.SerializerMethodField()

    class Meta:
        model = Visit
        fields = ['id', 'patient', 'patient_name', 'physician', 'physician_name', 'day', 'hour',
                  'complaint', 'review', 'is_finished', 'created_at']
        read_only_fields = ['patient']
        validators = []

    def get_is_finished(self, obj):
        now = timezone.localtime()
        return (obj.day, obj.hour) < (now.date(), now.strftime('%H:%M'))

    def validate(self, data):
        physician = data.get('physician', getattr(self.instance, 'physician', None))
        day = data.get('day', getattr(self.instance, 'day', None))
        hour = data.get('hour', getattr(self.instance, 'hour', None))
        now = timezone.localtime()

        if not physician.is_working:
            raise serializers.ValidationError({'physician': 'Этот врач сейчас не принимает.'})
        if day < now.date() or (day == now.date() and hour <= now.strftime('%H:%M')):
            raise serializers.ValidationError({'day': 'Нельзя записаться на прошедшее время.'})
        if day.weekday() >= 5:
            raise serializers.ValidationError({'day': 'По выходным приёма нет.'})

        busy = Visit.objects.filter(physician=physician, day=day, hour=hour)
        if self.instance:
            busy = busy.exclude(pk=self.instance.pk)
        if busy.exists():
            raise serializers.ValidationError({'hour': 'На это время врач уже занят.'})
        return data
