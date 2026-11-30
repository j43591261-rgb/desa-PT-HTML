from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('pengaduan.urls')),   # Wajib di atas agar beranda (/) membuka Portal Pengaduan
    path('', include('absensi.urls')),     # Tetap melayani /pegawai/login/, /operator/, dll.
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)