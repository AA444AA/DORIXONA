from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
import os
from dotenv import load_dotenv
load_dotenv()

admin.site.site_header = 'Поликлиника «Саломатӣ»'
admin.site.index_title = 'Панель управления'

urlpatterns = [
    path(f"{os.getenv("ADMIN")}/", admin.site.urls),
    path('api/', include('patients.urls')),
    path('api/', include('medical.urls')),
    path('api/', include('site_content.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
