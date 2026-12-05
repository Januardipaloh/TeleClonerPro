import asyncio
import json
import os
import sys
from telethon import TelegramClient, events
from telethon.tl.functions.channels import CreateChannelRequest

# Kode Warna Terminal
HIJAU = '\033[92m'
KUNING = '\033[93m'
MERAH = '\033[91m'
BIRU = '\033[96m'
PUTIH = '\033[97m'
RESET = '\033[0m'

CONFIG_FILE = 'config.json'

def bersihkan_layar():
    os.system('cls' if os.name == 'nt' else 'clear')

def tampilkan_banner():
    bersihkan_layar()
    banner = f"""{BIRU}
  _____ ___ _    ___  ___ _    ___  _  _ ___ ___ 

 |_   _| __| |  | __|/ __| |  / _ \| \| | __| _ \\
   | | | _|| |__| _|| (__| |_| (_) | .` | _||   /
   |_| |___|____|___|\___|____\___/|_|\_|___|_|_\\
    {PUTIH}>> Auto Channel & Group Cloner Tool v2.0 <<
    {KUNING}>> Created by: KINGSMAN (Pro Edition) <<{RESET}
    """
    print(banner)

def muat_konfigurasi():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    return None

def simpan_konfigurasi():
    tampilkan_banner()
    print(f"{KUNING}[!] Pengaturan API Telegram (Isi sekali saja):{RESET}\n")
    api_id = input(f"{PUTIH}[?] Masukkan API ID   : {HIJAU}").strip()
    api_hash = input(f"{PUTIH}[?] Masukkan API HASH : {HIJAU}").strip()
    print(RESET, end="")

    data = {
        "api_id": int(api_id),
        "api_hash": api_hash
    }
    with open(CONFIG_FILE, 'w') as f:
        json.dump(data, f, indent=4)
    print(f"\n{HIJAU}[✓] Konfigurasi tersimpan ke {CONFIG_FILE}!{RESET}")
    input("Tekan Enter untuk lanjut...")
    return data

def terapkan_replacer(teks, daftar_ganti):
    if not teks or not daftar_ganti:
        return teks
    hasil = teks
    for lama, baru in daftar_ganti.items():
        hasil = hasil.replace(lama, baru)
    return hasil

def cek_filter_konten(pesan, mode_filter):
    # mode_filter: '1' = Semua, '2' = Teks & Foto, '3' = Video & Dokumen
    if mode_filter == '1':
        return True

    ada_foto = pesan.photo is not None
    ada_dokumen = pesan.document is not None  # Termasuk video, audio, zip, apk, pdf

    if mode_filter == '2':
        # Hanya Teks murni (termasuk pratinjau link web) atau Foto
        return not ada_dokumen
    elif mode_filter == '3':
        # Hanya Video / Dokumen
        return ada_dokumen
    return True

async def kirim_satu_pesan(client, pesan, tujuan, daftar_ganti, mode_filter):
    if pesan.action is not None:
        return False

    if not cek_filter_konten(pesan, mode_filter):
        return False

    teks_final = terapkan_replacer(pesan.text or "", daftar_ganti)

    if pesan.media:
        # Coba unduh media (jika hanya pratinjau link web, download_media() akan bernilai None)
        file_path = await pesan.download_media()
        if file_path:
            await client.send_file(tujuan, file_path, caption=teks_final)
            if os.path.exists(file_path):
                os.remove(file_path)
            return True
        elif teks_final:
            # Bug Fix: Jika media adalah WebPage Preview, kirim sebagai pesan teks dengan preview aktif
            await client.send_message(tujuan, teks_final, link_preview=True)
            return True
    elif teks_final:
        await client.send_message(tujuan, teks_final)
        return True

    return False

def input_aturan_replacer():
    daftar_ganti = {}
    tanya = input(f"{PUTIH}[?] Aktifkan Pembersih/Ganti Kata & Link? (y/n) [n]: {HIJAU}").strip().lower()
    if tanya == 'y':
        print(f"{KUNING}    Ketik kata/link yang ingin diganti. Kosongkan & Enter jika selesai.{RESET}")
        while True:
            kata_lama = input(f"{PUTIH}    - Kata/Link lama (Enter untuk selesai) : {HIJAU}")
            if not kata_lama:
                break
            kata_baru = input(f"{PUTIH}    - Ganti dengan (Kosongkan = Hapus)    : {HIJAU}")
            daftar_ganti[kata_lama] = kata_baru
    print(RESET, end="")
    return daftar_ganti

async def pilih_tujuan(client, is_grup):
    jenis = "Grup" if is_grup else "Channel"
    print(f"\n{PUTIH}Pilih Tujuan {jenis}:{RESET}")
    print(f"  {BIRU}[1]{PUTIH} Buat {jenis} Baru Otomatis")
    print(f"  {BIRU}[2]{PUTIH} Gunakan {jenis} yang Sudah Ada (Lanjut Salin)")
    opsi = input(f"{KUNING}Pilih [1/2]: {RESET}").strip()

    if opsi == '2':
        target_input = input(f"{PUTIH}[?] Username / Link / ID {jenis} Tujuan : {HIJAU}").strip()
        print(RESET, end="")
        # Jika user memasukkan ID angka (misal -100123456), ubah ke integer
        if target_input.lstrip('-').isdigit():
            target_input = int(target_input)
        tujuan = await client.get_entity(target_input)
        nama_tampil = getattr(tujuan, 'title', str(target_input))
        return tujuan, nama_tampil
    else:
        nama_baru = input(f"{PUTIH}[?] Nama {jenis} Baru : {HIJAU}").strip()
        print(RESET, end="")
        hasil = await client(CreateChannelRequest(
            title=nama_baru,
            about=f"Generated by TeleClonerPro v2.0 - KINGSMAN",
            megagroup=is_grup
        ))
        return hasil.chats[0], nama_baru

async def mode_salin_riwayat(client, is_grup):
    jenis = "Grup" if is_grup else "Channel"
    print(f"\n{BIRU}=== MODE SALIN RIWAYAT KE {jenis.upper()} ==={RESET}")
    sumber = input(f"{PUTIH}[?] Username / Link Sumber : {HIJAU}").strip()
    print(RESET, end="")

    try:
        tujuan, nama_tujuan = await pilih_tujuan(client, is_grup)

        # Input ID Mulai (Resume)
        mulai_id_str = input(f"{PUTIH}[?] Mulai dari ID Pesan ke-berapa? (0 = dari awal): {HIJAU}").strip()
        min_id = int(mulai_id_str) if mulai_id_str.isdigit() else 0

        # Filter Konten
        print(f"\n{PUTIH}Filter Jenis Konten:{RESET}")
        print(f"  {BIRU}[1]{PUTIH} Semua Konten (Teks, Foto, Video, File)")
        print(f"  {BIRU}[2]{PUTIH} Hanya Teks & Foto (Hemat Kuota)")
        print(f"  {BIRU}[3]{PUTIH} Hanya Video & Dokumen")
        mode_filter = input(f"{KUNING}Pilih filter [1/2/3]: {RESET}").strip()
        if mode_filter not in ['1', '2', '3']:
            mode_filter = '1'

        # Jeda Waktu
        jeda_str = input(f"{PUTIH}[?] Jeda waktu antar pesan dalam detik: {HIJAU}").strip()
        jeda = float(jeda_str) if jeda_str.replace('.', '', 1).isdigit() else 4.0

        # Text Replacer
        daftar_ganti = input_aturan_replacer()

        print(f"\n{HIJAU}[✓] Target Siap: '{nama_tujuan}' (ID: {tujuan.id}){RESET}")
        print(f"{KUNING}[*] Memulai penyalinan dari '{sumber}' (Mulai setelah ID {min_id})...{RESET}\n")

        jumlah = 0
        async for pesan in client.iter_messages(sumber, reverse=True, min_id=min_id):
            try:
                berhasil = await kirim_satu_pesan(client, pesan, tujuan, daftar_ganti, mode_filter)
                if berhasil:
                    jumlah += 1
                    print(f"{HIJAU}[+] Tersalin: {jumlah} pesan (ID Asli: {pesan.id}){RESET}")
                    await asyncio.sleep(jeda)
            except Exception as e:
                print(f"{MERAH}[-] Gagal pada ID {pesan.id}: {e}{RESET}")
                await asyncio.sleep(5)

        print(f"\n{HIJAU}[★] SELESAI! Total {jumlah} postingan berhasil disalin ke '{nama_tujuan}'.{RESET}")

    except Exception as e:
        print(f"\n{MERAH}[!] Terjadi kesalahan: {e}{RESET}")

    input(f"\n{PUTIH}Tekan Enter untuk kembali ke menu utama...{RESET}")

async def mode_live_mirroring(client):
    print(f"\n{BIRU}=== MODE LIVE MIRRORING (AUTO-COPY 24 JAM) ==={RESET}")
    sumber = input(f"{PUTIH}[?] Username / Link Sumber yang Dipantau : {HIJAU}").strip()
    print(RESET, end="")

    try:
        entitas_sumber = await client.get_entity(sumber)
        print(f"{PUTIH}Jenis Tujuan:{RESET} {BIRU}[1]{PUTIH} Channel  {BIRU}[2]{PUTIH} Grup")
        jenis_pilihan = input(f"{KUNING}Pilih [1/2]: {RESET}").strip()
        is_grup = (jenis_pilihan == '2')

        tujuan, nama_tujuan = await pilih_tujuan(client, is_grup)

        print(f"\n{PUTIH}Filter Konten Live:{RESET} [1] Semua  [2] Teks & Foto  [3] Video & Dokumen")
        mode_filter = input(f"{KUNING}Pilih [1/2/3]: {RESET}").strip()
        if mode_filter not in ['1', '2', '3']:
            mode_filter = '1'

        daftar_ganti = input_aturan_replacer()

        print(f"\n{HIJAU}[★] LIVE MIRRORING AKTIF!{RESET}")
        print(f"{PUTIH}    Sumber : {getattr(entitas_sumber, 'title', sumber)}")
        print(f"    Tujuan : {nama_tujuan}")
        print(f"{KUNING}[*] Menunggu postingan baru masuk... (Tekan Ctrl+C untuk berhenti){RESET}\n")

        @client.on(events.NewMessage(chats=entitas_sumber))
        async def pantau_pesan_baru(event):
            try:
                berhasil = await kirim_satu_pesan(client, event.message, tujuan, daftar_ganti, mode_filter)
                if berhasil:
                    print(f"{HIJAU}[LIVE +] Postingan baru (ID: {event.message.id}) berhasil diteruskan!{RESET}")
            except Exception as e:
                print(f"{MERAH}[LIVE -] Gagal meneruskan ID {event.message.id}: {e}{RESET}")

        await client.run_until_disconnected()

    except Exception as e:
        print(f"\n{MERAH}[!] Gagal menjalankan Live Mirroring: {e}{RESET}")
        input(f"\n{PUTIH}Tekan Enter untuk kembali...{RESET}")

async def main():
    config = muat_konfigurasi()
    if not config:
        config = simpan_konfigurasi()

    client = TelegramClient('sesi_user', config['api_id'], config['api_hash'])
    await client.start()

    while True:
        tampilkan_banner()
        print(f"{HIJAU}[✓] Status Akun: Terhubung (KINGSMAN v2.0){RESET}\n")
        print(f"{PUTIH}Pilih Menu Tools:{RESET}")
        print(f"  {BIRU}[1]{PUTIH} Salin Riwayat ke Channel (Baru / Lanjut ID)")
        print(f"  {BIRU}[2]{PUTIH} Salin Riwayat ke Grup (Baru / Lanjut ID)")
        print(f"  {BIRU}[3]{PUTIH} Mode Live Mirroring (Auto-Copy Real-Time)")
        print(f"  {BIRU}[4]{PUTIH} Ganti API ID & API Hash")
        print(f"  {MERAH}[0]{PUTIH} Keluar\n")
        print(f"  {BIRU}[1]{PUTIH} Salin Riwayat ke Channel (Baru / Lanjut ID)")
        print(f"  {BIRU}[2]{PUTIH} Salin Riwayat ke Grup (Baru / Lanjut ID)")
        print(f"  {BIRU}[3]{PUTIH} Mode Live Mirroring (Auto-Copy Real-Time)")
        print(f"  {BIRU}[4]{PUTIH} Ganti API ID & API Hash")
        print(f"  {MERAH}[0]{PUTIH} Keluar\n")
        
pilihan = input(f"{KUNING}Pilih nomor menu > {RESET}").strip()

        if pilihan == '1':
            await mode_salin_riwayat(client, is_grup=False)
        elif pilihan == '2':
            await mode_salin_riwayat(client, is_grup=True)
        elif pilihan == '3':
            await mode_live_mirroring(client)
        elif pilihan == '4':
            config = simpan_konfigurasi()
            print(f"{KUNING}[!] Silakan jalankan ulang tools untuk memakai API baru.{RESET}")
            break
        elif pilihan == '0':
            print(f"{HIJAU}Terima kasih telah menggunakan TeleClonerPro!{RESET}")
            break
        else:
            print(f"{MERAH}[!] Pilihan tidak valid.{RESET}")
            await asyncio.sleep(1)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(f"\n{MERAH}[!] Program dihentikan oleh pengguna.{RESET}")
        sys.exit(0)
