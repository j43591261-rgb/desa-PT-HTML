from django.db import models
from django.contrib.auth.hashers import make_password, check_password
import uuid


class Pegawai(models.Model):
    id_pegawai = models.CharField(max_length=20, unique=True)
    nama = models.CharField(max_length=100)
    pin_hash = models.CharField(max_length=128)
    aktif = models.BooleanField(default=True)

    def set_pin(self, pin):
        self.pin_hash = make_password(pin)

    def cek_pin(self, pin):
        return check_password(pin, self.pin_hash)
    def __str__(self):
        return f"{self.id_pegawai} - {self.nama}"


class Absensi(models.Model):
    pegawai = models.ForeignKey(
        Pegawai,
        on_delete=models.PROTECT
    )
    tanggal = models.DateField()
    jam_masuk = models.DateTimeField(null=True, blank=True)
    jam_pulang = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["pegawai", "tanggal"],
                name="unik_absensi_pegawai_per_hari"
            )
        ]

    
    def __str__(self):
        return f"{self.pegawai} - {self.tanggal}"



class SesiAbsensi(models.Model):
    aktif = models.BooleanField(default=False)
    diperbarui = models.DateTimeField(auto_now=True)

    def __str__(self):
        return "Sesi Absensi Kantor Desa"


class QRAbsensi(models.Model):
    token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    dibuat = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return "QR Absensi Kantor Desa"
