from django.urls import path
from . import views

urlpatterns = [
    path('', views.halaman_utama, name='halaman_utama'),
    path('beranda/', views.halaman_utama,name='beranda'),
    path('upvote/<int:pk>/', views.upvote_laporan, name='upvote_laporan'),
    path('kelola-pengaduan/', views.panel_admin_pengaduan, name='panel_admin_pengaduan'),
    path('kelola-pengaduan/ekspor-csv/', views.ekspor_csv, name='ekspor_csv'),
]