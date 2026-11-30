from django.contrib import admin
from .models import LaporanPengaduan

@admin.register(LaporanPengaduan)
class LaporanPengaduanAdmin(admin.ModelAdmin):
    list_display = ('kode_tiket', 'nama_pelapor', 'dusun', 'kategori', 'status', 'tanggal_lapor')
    list_filter = ('status', 'dusun', 'kategori')
    search_fields = ('kode_tiket', 'nama_pelapor', 'judul')