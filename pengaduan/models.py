from django.db import models
import random

class LaporanPengaduan(models.Model):
    PILIHAN_DUSUN = [
        ('Dusun Kebon Repok', 'Dusun Kebon Repok'),
        ('Dusun Elong Elong', 'Dusun Elong Elong'),
        ('Dusun Orong Bintang', 'Dusun Orong Bintang'),
        ('Dusun Mujahidin', 'Dusun Mujahidin'),
        ('Dusun Tibu Sala', 'Dusun Tibu Sala'),
        ('Dusun Timuk Belimbing', 'Dusun Timuk Belimbing'),
    ]

    PILIHAN_KATEGORI = [
        ('Infrastruktur', 'Infrastruktur & Jalan'),
        ('Kebersihan', 'Kebersihan & Sampah'),
        ('Pelayanan', 'Pelayanan Administrasi'),
        ('Keamanan', 'Keamanan & Ketertiban'),
        ('Bantuan Sosial', 'Bansos & Ekonomi'),
        ('Lainnya', 'Lainnya'),
    ]

    PILIHAN_STATUS = [
        ('Menunggu', 'Menunggu'),
        ('Diproses', 'Diproses'),
        ('Selesai', 'Selesai'),
        ('Ditolak', 'Ditolak'),
    ]

    kode_tiket = models.CharField(max_length=20, unique=True, editable=False)
    nama_pelapor = models.CharField(max_length=100)
    nik = models.CharField(max_length=16, blank=True, null=True)
    dusun = models.CharField(max_length=50, choices=PILIHAN_DUSUN)
    rtrw = models.CharField(max_length=30)
    kategori = models.CharField(max_length=50, choices=PILIHAN_KATEGORI)
    judul = models.CharField(max_length=200)
    deskripsi = models.TextField()
    foto = models.ImageField(upload_to='bukti_pengaduan/', blank=True, null=True)
    anonim = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=PILIHAN_STATUS, default='Menunggu')
    tanggapan = models.TextField(blank=True, null=True)
    upvotes = models.PositiveIntegerField(default=0)
    tanggal_lapor = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.kode_tiket:
            angka_acak = random.randint(1000, 9999)
            self.kode_tiket = f"LPR-2026-{angka_acak}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.kode_tiket} - {self.judul}"
# Create your models here.
