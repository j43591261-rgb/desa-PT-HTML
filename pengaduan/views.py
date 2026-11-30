import csv
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from .models import LaporanPengaduan

ADMIN_USER = "admin"
ADMIN_PASS = "admin123"


def halaman_utama(request):
    if request.method == 'POST':
        laporan = LaporanPengaduan.objects.create(
            nama_pelapor=request.POST.get('nama'),
            nik=request.POST.get('nik', ''),
            dusun=request.POST.get('dusun'),
            rtrw=request.POST.get('rtrw'),
            kategori=request.POST.get('kategori'),
            judul=request.POST.get('judul'),
            deskripsi=request.POST.get('deskripsi'),
            foto=request.FILES.get('foto'),
            anonim=request.POST.get('anonim') == 'on',
        )
        return redirect(f"/?tiket_baru={laporan.kode_tiket}")

    tiket_baru = request.GET.get('tiket_baru')
    laporan_baru = None
    if tiket_baru:
        laporan_baru = LaporanPengaduan.objects.filter(kode_tiket=tiket_baru).first()

    cek_tiket = request.GET.get('cek_tiket', '').strip().upper()
    hasil_tiket = None
    tiket_tidak_ditemukan = False
    if cek_tiket:
        hasil_tiket = LaporanPengaduan.objects.filter(kode_tiket=cek_tiket).first()
        if not hasil_tiket:
            tiket_tidak_ditemukan = True

    tab_aktif = request.GET.get('tab', 'lapor')
    if cek_tiket:
        tab_aktif = 'cek'

    daftar_laporan = LaporanPengaduan.objects.all().order_by('-tanggal_lapor')
    context = {
        'daftar_laporan': daftar_laporan,
        'laporan_baru': laporan_baru,
        'cek_tiket': cek_tiket,
        'hasil_tiket': hasil_tiket,
        'tiket_tidak_ditemukan': tiket_tidak_ditemukan,
        'tab_aktif': tab_aktif,
    }
    return render(request, 'pengaduan/index.html', context)


def upvote_laporan(request, pk):
    if request.method == 'POST':
        laporan = get_object_or_404(LaporanPengaduan, pk=pk)
        laporan.upvotes += 1
        laporan.save()
    return redirect('/?tab=daftar')


def panel_admin_pengaduan(request):
    if request.GET.get('logout') == '1':
        request.session.pop('admin_pengaduan_login', None)
        return redirect('panel_admin_pengaduan')

    error_login = False
    if request.method == 'POST' and request.POST.get('action') == 'login':
        username = request.POST.get('username')
        password = request.POST.get('password')
        if username == ADMIN_USER and password == ADMIN_PASS:
            request.session['admin_pengaduan_login'] = True
            return redirect('panel_admin_pengaduan')
        else:
            error_login = True

    sudah_login = request.session.get('admin_pengaduan_login', False)

    if sudah_login and request.method == 'POST':
        action = request.POST.get('action')
        laporan_id = request.POST.get('laporan_id')
        laporan = get_object_or_404(LaporanPengaduan, pk=laporan_id)

        if action == 'update':
            laporan.status = request.POST.get('status')
            laporan.tanggapan = request.POST.get('tanggapan', '')
            laporan.save()
        elif action == 'delete':
            laporan.delete()

        return redirect('panel_admin_pengaduan')

    daftar_laporan = LaporanPengaduan.objects.all().order_by('-tanggal_lapor')
    context = {
        'sudah_login': sudah_login,
        'error_login': error_login,
        'daftar_laporan': daftar_laporan,
        'total': daftar_laporan.count(),
        'menunggu': daftar_laporan.filter(status='Menunggu').count(),
        'diproses': daftar_laporan.filter(status='Diproses').count(),
        'selesai': daftar_laporan.filter(status='Selesai').count(),
    }
    return render(request, 'pengaduan/admin_pengaduan.html', context)


def ekspor_csv(request):
    if not request.session.get('admin_pengaduan_login', False):
        return redirect('panel_admin_pengaduan')

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="Rekap_Pengaduan_Desa.csv"'

    writer = csv.writer(response)
    writer.writerow(['Kode Tiket', 'Tanggal', 'Pelapor', 'Dusun', 'RT/RW', 'Kategori', 'Judul', 'Status', 'Tanggapan'])

    for r in LaporanPengaduan.objects.all().order_by('-tanggal_lapor'):
        pelapor = 'Anonim' if r.anonim else r.nama_pelapor
        writer.writerow([
            r.kode_tiket,
            r.tanggal_lapor.strftime('%Y-%m-%d %H:%M'),
            pelapor,
            r.dusun,
            r.rtrw,
            r.kategori,
            r.judul,
            r.status,
            r.tanggapan or ''
        ])
    return response