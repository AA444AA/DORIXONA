from django.contrib import admin

from .models import Physician, Review, Visit


@admin.register(Physician)
class PhysicianAdmin(admin.ModelAdmin):
    list_display = ['last_name', 'first_name', 'speciality', 'category', 'room', 'is_working']
    list_filter = ['speciality', 'category', 'is_working']
    search_fields = ['last_name', 'speciality']


class ReviewInline(admin.StackedInline):
    model = Review
    extra = 0


@admin.register(Visit)
class VisitAdmin(admin.ModelAdmin):
    list_display = ['day', 'hour', 'patient', 'physician']
    list_filter = ['physician', 'day']
    search_fields = ['patient__last_name', 'physician__last_name', 'complaint']
    inlines = [ReviewInline]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['visit', 'score', 'created_at']
    list_filter = ['score']
