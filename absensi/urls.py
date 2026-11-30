from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path(
        "operator/login/",
        auth_views.LoginView.as_view(
            template_name="absensi/login.html"
        ),
        name="login",
    ),
    path(
        "operator/logout/",
        auth_views.LogoutView.as_view(),
        name="logout",
    ),
    path("operator/", views.dashboard, name="dashboard"),
    path(
        "operator/sesi/",
        views.ubah_sesi,
        name="ubah_sesi",
    ),
    path(
        "operator/pegawai/tambah/",
        views.tambah_pegawai,
        name="tambah_pegawai",
    ),
    path(
        "operator/rekap/",
        views.rekap_bulanan,
        name="rekap_bulanan",
    ),
    path("pegawai/login/", views.login_pegawai, name="login_pegawai"),
    path("pegawai/dashboard/", views.dashboard_pegawai, name="dashboard_pegawai"),
    path("pegawai/logout/", views.logout_pegawai, name="logout_pegawai"),
    path(
        "pegawai/absensi/manual/",
        views.absensi_manual,
        name="absensi_manual",
    ),
    path(
        "operator/qr/",
        views.halaman_qr,
        name="halaman_qr",
    ),
    path(
        "pegawai/absensi/qr/",
        views.absensi_qr,
        name="absensi_qr",
    ),
]