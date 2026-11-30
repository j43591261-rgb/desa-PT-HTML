from django import forms
from .models import Pegawai


class AbsensiForm(forms.Form):
    id_pegawai = forms.CharField(
        label="ID Pegawai",
        max_length=20,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Contoh: PG001",
        }),
    )

    pin = forms.CharField(
        label="PIN",
        min_length=6,
        max_length=12,
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Masukkan PIN",
        }),
    )

    jenis = forms.ChoiceField(
        label="Jenis Absensi",
        choices=[
            ("masuk", "Absen Masuk"),
            ("pulang", "Absen Pulang"),
        ],
        widget=forms.Select(attrs={
            "class": "form-select",
        }),
    )


class PegawaiForm(forms.ModelForm):
    pin = forms.CharField(
        label="PIN pegawai",
        min_length=6,
        max_length=12,
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
        }),
    )

    class Meta:
        model = Pegawai
        fields = ["id_pegawai", "nama", "aktif"]
        widgets = {
            "id_pegawai": forms.TextInput(attrs={
                "class": "form-control",
            }),
            "nama": forms.TextInput(attrs={
                "class": "form-control",
            }),
        }

    def save(self, commit=True):
        pegawai = super().save(commit=False)
        pegawai.set_pin(self.cleaned_data["pin"])
        if commit:
            pegawai.save()
        return pegawai