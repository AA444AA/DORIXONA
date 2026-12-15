from django.contrib import admin

from .models import GalleryPhoto, Notice


@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ['title', 'type', 'starts', 'ends', 'published']
    list_filter = ['type', 'published']
    list_editable = ['published']
    search_fields = ['title', 'body']


@admin.register(GalleryPhoto)
class GalleryPhotoAdmin(admin.ModelAdmin):
    list_display = ['caption', 'position']
    list_editable = ['position']
