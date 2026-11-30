from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import Pegawai, Absensi, SesiAbsensi, QRAbsensi
from .forms import AbsensiForm, PegawaiForm
from uuid import UUID


def halaman_absensi(request):
    pesan = None
    sukses = False
    sesi = SesiAbsensi.objects.filter(pk=1).first()

    if request.method == "POST":
        form = AbsensiForm(request.POST)

        if not sesi or not sesi.aktif:
            pesan = "Sesi absensi belum dibuka operator."

        elif form.is_valid():
            id_pegawai = form.cleaned_data["id_pegawai"].strip()
            pin = form.cleaned_data["pin"]
            jenis = form.cleaned_data["jenis"]

            pegawai = Pegawai.objects.filter(
                id_pegawai=id_pegawai,
                aktif=True,
            ).first()

            if not pegawai or not pegawai.cek_pin(pin):
                pesan = "ID pegawai atau PIN salah."
            else:
                sekarang = timezone.localtime()
                tanggal = timezone.localdate()

                with transaction.atomic():
                    catatan, dibuat = Absensi.objects.get_or_create(
                        pegawai=pegawai,
                        tanggal=tanggal,
                    )

                    if jenis == "masuk":
                        if catatan.jam_masuk:
                            pesan = "Absen masuk sudah tercatat."
                        else:
                            catatan.jam_masuk = sekarang
                            catatan.save(update_fields=["jam_masuk"])
                            pesan = "Absen masuk berhasil!"
                            sukses = True

                    elif jenis == "pulang":
                        if not catatan.jam_masuk:
                            pesan = "Silakan absen masuk terlebih dahulu."
                        elif catatan.jam_pulang:
                            pesan = "Absen pulang sudah tercatat."
                        else:
                            catatan.jam_pulang = sekarang
                            catatan.save(update_fields=["jam_pulang"])
                            pesan = "Absen pulang berhasil!"
                            sukses = True
    else:
        form = AbsensiForm()

    return render(request, "absensi/halaman_absensi.html", {
        "form": form,
        "pesan": pesan,
        "sukses": sukses,
        "sesi_aktif": bool(sesi and sesi.aktif),
    })


def operator_required(view):
    return login_required(
        user_passes_test(
            lambda user: user.is_staff,
            login_url="/operator/login/",
        )(view)
    )


@operator_required
def dashboard(request):
    hari_ini = timezone.localdate()
    catatan = Absensi.objects.filter(
        tanggal=hari_ini
    ).select_related("pegawai")

    sesi, _ = SesiAbsensi.objects.get_or_create(pk=1)

    return render(request, "absensi/dashboard.html", {
        "catatan": catatan,
        "jumlah_pegawai": Pegawai.objects.filter(aktif=True).count(),
        "jumlah_hadir": catatan.filter(
            jam_masuk__isnull=False
        ).count(),
        "sesi": sesi,
    })


@operator_required
@require_POST
def ubah_sesi(request):
    sesi, _ = SesiAbsensi.objects.get_or_create(pk=1)
    sesi.aktif = not sesi.aktif
    sesi.save()

    messages.success(
        request,
        "Sesi absensi " + ("dibuka." if sesi.aktif else "ditutup."),
    )
    return redirect("dashboard")


@operator_required
def tambah_pegawai(request):
    if request.method == "POST":
        form = PegawaiForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Pegawai berhasil ditambahkan.")
            return redirect("dashboard")
    else:
        form = PegawaiForm()

    return render(request, "absensi/tambah_pegawai.html", {
        "form": form,
    })


@operator_required
def rekap_bulanan(request):
    import calendar

    hari_ini = timezone.localdate()

    try:
        bulan = int(request.GET.get("bulan", hari_ini.month))
        tahun = int(request.GET.get("tahun", hari_ini.year))

        if not 1 <= bulan <= 12 or not 2000 <= tahun <= 2100:
            raise ValueError
    except (ValueError, TypeError):
        bulan = hari_ini.month
        tahun = hari_ini.year

    # Menghitung jumlah hari dalam bulan
    jumlah_hari = calendar.monthrange(tahun, bulan)[1]

    # Mengambil seluruh catatan absensi bulan terpilih
    catatan = Absensi.objects.filter(
        tanggal__year=tahun,
        tanggal__month=bulan,
    ).select_related("pegawai").order_by(
        "tanggal", "pegawai__nama"
    )

    # Mengambil seluruh pegawai
    daftar_pegawai = Pegawai.objects.all().order_by("nama")

    # Membuat pemetaan data absensi berdasarkan pegawai dan tanggal
    data_absensi = {
        (item.pegawai_id, item.tanggal.day): item
        for item in catatan
    }

    # Menyiapkan data setiap pegawai untuk tabel cetak
    baris_pegawai = []

    for pegawai in daftar_pegawai:
        data_tanggal = []

        for tanggal in range(1, jumlah_hari + 1):
            item = data_absensi.get((pegawai.id, tanggal))

            data_tanggal.append({
                "jam_masuk": item.jam_masuk if item else None,
                "jam_pulang": item.jam_pulang if item else None,
            })

        baris_pegawai.append({
            "pegawai": pegawai,
            "data_tanggal": data_tanggal,
        })

    # Nama bulan dalam bahasa Indonesia
    daftar_bulan = [
        (1, "Januari"), (2, "Februari"),
        (3, "Maret"), (4, "April"),
        (5, "Mei"), (6, "Juni"),
        (7, "Juli"), (8, "Agustus"),
        (9, "September"), (10, "Oktober"),
        (11, "November"), (12, "Desember"),
    ]

    nama_bulan = dict(daftar_bulan)[bulan]

    return render(request, "absensi/rekap_bulanan.html", {
        "catatan": catatan,
        "bulan": bulan,
        "tahun": tahun,
        "nama_bulan": nama_bulan,
        "daftar_bulan": daftar_bulan,
        "total_catatan": catatan.count(),
        "jumlah_hadir": catatan.filter(
            jam_masuk__isnull=False
        ).count(),
        
        "tanggal_cetak": timezone.localdate(),

        # Data tambahan untuk tabel daftar hadir
        "baris_pegawai": baris_pegawai,
        "tanggal_list": range(1, jumlah_hari + 1),
        "jumlah_hari": jumlah_hari,
    })


def login_pegawai(request):
    pesan = None

    if request.method == "POST":
        id_pegawai = request.POST.get("id_pegawai", "").strip()
        pin = request.POST.get("pin", "")

        pegawai = Pegawai.objects.filter(
            id_pegawai=id_pegawai,
            aktif=True,
        ).first()

        if pegawai and pegawai.cek_pin(pin):
            request.session["pegawai_id"] = pegawai.id
            return redirect("dashboard_pegawai")

        pesan = "ID pegawai atau PIN salah."

    return render(request, "absensi/login_pegawai.html", {
        "pesan": pesan,
    })



def dashboard_pegawai(request):
    id_pegawai = request.session.get("pegawai_id")

    if not id_pegawai:
        return redirect("login_pegawai")

    pegawai = Pegawai.objects.filter(
        id=id_pegawai,
        aktif=True,
    ).first()

    if not pegawai:
        request.session.pop("pegawai_id", None)
        return redirect("login_pegawai")

    hari_ini = timezone.localdate()

    catatan = Absensi.objects.filter(
        pegawai=pegawai,
    ).order_by("-tanggal")

    absensi_hari_ini = Absensi.objects.filter(
        pegawai=pegawai,
        tanggal=hari_ini,
    ).first()

    sesi = SesiAbsensi.objects.filter(pk=1).first()

    return render(request, "absensi/dashboard_pegawai.html", {
        "pegawai": pegawai,
        "catatan": catatan,
        "absensi_hari_ini": absensi_hari_ini,
        "sesi_aktif": bool(sesi and sesi.aktif),
    })



def logout_pegawai(request):
    request.session.pop("pegawai_id", None)
    return redirect("login_pegawai")


@require_POST
def absensi_manual(request):
    # Pastikan pegawai sudah login
    id_pegawai = request.session.get("pegawai_id")

    if not id_pegawai:
        return redirect("login_pegawai")

    pegawai = Pegawai.objects.filter(
        id=id_pegawai,
        aktif=True
    ).first()

    if not pegawai:
        request.session.pop("pegawai_id", None)
        return redirect("login_pegawai")

    # Pastikan operator sudah membuka sesi absensi
    sesi = SesiAbsensi.objects.filter(pk=1).first()
    if not sesi or not sesi.aktif:
        messages.error(
            request,
            "Sesi absensi sedang ditutup oleh operator."
        )
        return redirect("dashboard_pegawai")

    # Tanggal dan waktu menggunakan waktu lokal Django
    sekarang = timezone.localtime()
    tanggal_hari_ini = timezone.localdate()

    jenis = request.POST.get("jenis")

    # Cari atau buat catatan absensi hari ini
    catatan, dibuat = Absensi.objects.get_or_create(
        pegawai=pegawai,
        tanggal=tanggal_hari_ini
    )

    if jenis == "masuk":
        if catatan.jam_masuk is not None:
            messages.error(
                request,
                "Absensi masuk hari ini sudah tercatat."
            )
        else:
            catatan.jam_masuk = sekarang
            catatan.save(update_fields=["jam_masuk"])
            messages.success(
                request,
                "Absensi masuk berhasil dicatat."
            )

    elif jenis == "pulang":
        if catatan.jam_masuk is None:
            messages.error(
                request,
                "Kamu harus melakukan absensi masuk terlebih dahulu."
            )
        elif catatan.jam_pulang is not None:
            messages.error(
                request,
                "Absensi pulang hari ini sudah tercatat."
            )
        else:
            catatan.jam_pulang = sekarang
            catatan.save(update_fields=["jam_pulang"])
            messages.success(
                request,
                "Absensi pulang berhasil dicatat."
            )

    else:
        messages.error(request, "Jenis absensi tidak valid.")

    return redirect("dashboard_pegawai")

@operator_required
def halaman_qr(request):
    qr, _ = QRAbsensi.objects.get_or_create(pk=1)

    return render(request, "absensi/qr_operator.html", {
        "qr": qr,
    })

@require_POST
def absensi_qr(request):
    # Memastikan pegawai sudah login
    id_pegawai = request.session.get("pegawai_id")

    if not id_pegawai:
        messages.error(request, "Silakan login terlebih dahulu.")
        return redirect("login_pegawai")

    pegawai = Pegawai.objects.filter(
        id=id_pegawai,
        aktif=True
    ).first()

    if not pegawai:
        request.session.pop("pegawai_id", None)
        return redirect("login_pegawai")

    # Memeriksa token QR
    token = request.POST.get("token", "").strip()

    try:
        token = UUID(token)
    except (ValueError, TypeError, AttributeError):
        messages.error(request, "Format QR Code tidak valid.")
        return redirect("dashboard_pegawai")

    qr = QRAbsensi.objects.filter(token=token).first()

    if not qr:
        messages.error(request, "QR Code tidak terdaftar.")
        return redirect("dashboard_pegawai")

    # Memeriksa sesi absensi
    sesi = SesiAbsensi.objects.filter(pk=1).first()

    if not sesi or not sesi.aktif:
        messages.error(request, "Sesi absensi sedang ditutup.")
        return redirect("dashboard_pegawai")

    sekarang = timezone.localtime()
    tanggal = timezone.localdate()

    with transaction.atomic():
        catatan, dibuat = Absensi.objects.get_or_create(
            pegawai=pegawai,
            tanggal=tanggal,
        )

        if not catatan.jam_masuk:
            catatan.jam_masuk = sekarang
            catatan.save(update_fields=["jam_masuk"])

            messages.success(
                request,
                "Absensi masuk melalui QR berhasil!"
            )

        elif not catatan.jam_pulang:
            catatan.jam_pulang = sekarang
            catatan.save(update_fields=["jam_pulang"])

            messages.success(
                request,
                "Absensi pulang melalui QR berhasil!"
            )

        else:
            messages.error(
                request,
                "Absensi masuk dan pulang hari ini sudah lengkap."
            )

    return redirect("dashboard_pegawai")