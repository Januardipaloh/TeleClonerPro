import asyncio
import json
import os
import sys
from telethon import TelegramClient, events
from telethon.errors import FloodWaitError
from telethon.tl.functions.channels import CreateChannelRequest
from telethon.tl.types import MessageMediaWebPage, MessageMediaPhoto, MessageMediaDocument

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
    {KUNING}>> Created by: KINGSMAN <<{RESET}
    """
    print(banner)

def muat_konfigurasi():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    return None

def simpan_konfigurasi():
    tampilkan_banner()
    print(f"{KUNING}[!] Pengaturan API belum ditemukan. Silakan isi sekali saja:{RESET}\n")
    api_id = input(f"{PUTIH}[?] Masukkan API ID   : {HIJAU}").strip()
    api_hash = input(f"{PUTIH}[?] Masukkan API HASH : {HIJAU}").strip()
    print(RESET, end="")

    data = {
        "api_id": int(api_id),
        "api_hash": api_hash
    }
    with open(CONFIG_FILE, 'w') as f:
        json.dump(data, f, indent=4)
    print(f"\n{HIJAU}[✓] Konfigurasi berhasil disimpan ke {CONFIG_FILE}!{RESET}")
    input("Tekan Enter untuk lanjut ke menu utama...")
    return data

# --- FITUR BARU: PENGATURAN FILTER & PEMBERSIH TEKS ---
def atur_opsi_kloning(butuh_start_id=True):
    start_id = 0
    if butuh_start_id:
        id_input = input(f"{PUTIH}[?] Mulai dari ID Pesan ke-berapa? (Ketik 0 jika dari awal) : {HIJAU}").strip()
        start_id = int(id_input) if id_input.isdigit() else 0

    print(f"\n{PUTIH}[?] Pilih Filter Jenis Konten:{RESET}")
    print(f"  {BIRU}[1]{PUTIH} Semua Konten (Teks, Foto, Video, Dokumen)")
    print(f"  {BIRU}[2]{PUTIH} Hanya Teks & Foto (Hemat Kuota)")
    print(f"  {BIRU}[3]{PUTIH} Hanya Video & Dokumen")
    filter_konten = input(f"{KUNING}Pilih filter (1/2/3) [Default 1] > {HIJAU}").strip()
    if filter_konten not in ['1', '2', '3']:
        filter_konten = '1'

    replacer = {}
    pakai_replacer = input(f"\n{PUTIH}[?] Aktifkan Pembersih Teks & Ganti Link Otomatis? (y/n) : {HIJAU}").strip().lower()
    if pakai_replacer == 'y':
        print(f"{KUNING}[i] Masukkan kata/link lama lalu kata penggantinya.")
        print(f"{KUNING}[i] Kosongkan kata pengganti (langsung Enter) jika ingin MENGHAPUS kata tersebut.")
        print(f"{KUNING}[i] Ketik 'selesai' pada kata lama jika sudah cukup.\n{RESET}")
        while True:
            lama = input(f"{PUTIH}  - Kata/Link lama (atau 'selesai') : {HIJAU}").strip()
            if lama.lower() == 'selesai' or lama == '':
                break
            baru = input(f"{PUTIH}  - Ganti menjadi (Enter=hapus)    : {HIJAU}").strip()
            replacer[lama] = baru
            print(f"{HIJAU}    [+] Aturan disimpan: '{lama}' -> '{baru}'{RESET}")

    print(RESET, end="")
    return start_id, filter_konten, replacer

def proses_teks(teks, replacer):
    if not teks:
        return ""
    for lama, baru in replacer.items():
        teks = teks.replace(lama, baru)
    return teks.strip()

# --- FUNGSI INTI PENGIRIMAN PESAN (MENGATASI BUG LINK PREVIEW & FILTER) ---
async def kirim_satu_pesan(client, tujuan, pesan, filter_konten, replacer):
    if pesan.action is not None:
        return False

    teks = proses_teks(pesan.text or "", replacer)
    media = pesan.media

    # 1. Perbaikan Bug Link Pratinjau (WebPage dianggap media oleh Telethon)
    is_webpage = isinstance(media, MessageMediaWebPage)
    is_foto = isinstance(media, MessageMediaPhoto)
    is_dokumen = isinstance(media, MessageMediaDocument) # Termasuk video, audio, file

    # 2. Terapkan Filter Jenis Konten
    if filter_konten == '2': # Hanya Teks & Foto
        if is_dokumen:
            return False
    elif filter_konten == '3': # Hanya Video & Dokumen
        if not is_dokumen:
            return False

    # 3. Eksekusi Pengiriman
    if media and not is_webpage:
        file_path = await pesan.download_media()
        if file_path:
            await client.send_file(tujuan, file_path, caption=teks)
            if os.path.exists(file_path):
                os.remove(file_path)
            return True
    elif teks:
        # link_preview=True memastikan pratinjau tautan tetap muncul
        await client.send_message(tujuan, teks, link_preview=True)
        return True

    return False

# --- MODE 1 & 2: SALIN RIWAYAT PESAN ---
async def proses_salin(client, is_grup):
    jenis = "Grup" if is_grup else "Channel"
    print(f"\n{BIRU}--- MODE SALIN KE {jenis.upper()} BARU ---{RESET}")
    sumber = input(f"{PUTIH}[?] Username / Link Sumber : {HIJAU}").strip()
    nama_baru = input(f"{PUTIH}[?] Nama {jenis} Baru       : {HIJAU}").strip()
    print(RESET, end="")

    start_id, filter_konten, replacer = atur_opsi_kloning(butuh_start_id=True)

    try:
        print(f"\n{KUNING}[*] Membuat {jenis} baru '{nama_baru}'...{RESET}")
        hasil = await client(CreateChannelRequest(
            title=nama_baru,
            about="Generated by TeleCloner Tool v2.0",
            megagroup=is_grup
        ))
        tujuan = hasil.chats[0]
        print(f"{HIJAU}[✓] {jenis} berhasil dibuat! Mulai menyalin pesan...{RESET}\n")

        jumlah = 0
        # min_id melewati pesan di bawah angka start_id (jika start_id > 0)
        offset_min = start_id - 1 if start_id > 0 else 0

        async for pesan in client.iter_messages(sumber, reverse=True, min_id=offset_min):
            try:
                berhasil = await kirim_satu_pesan(client, tujuan, pesan, filter_konten, replacer)
                if berhasil:
                    jumlah += 1
                    print(f"{HIJAU}[+] Tersalin: {jumlah} postingan (ID Pesan: {pesan.id}){RESET}")
                    await asyncio.sleep(3.5)

            except FloodWaitError as e:
                print(f"{KUNING}[!] Terkena limit Telegram (FloodWait). Menunggu {e.seconds} detik...{RESET}")
                await asyncio.sleep(e.seconds + 2)
            except Exception as e:
                print(f"{MERAH}[-] Gagal pada ID {pesan.id}: {e}{RESET}")
                await asyncio.sleep(4)

        print(f"\n{HIJAU}[★] SELESAI! Total {jumlah} postingan masuk ke '{nama_baru}'.{RESET}")

    except Exception as e:
        print(f"\n{MERAH}[!] Terjadi kesalahan: {e}{RESET}")

    input(f"\n{PUTIH}Tekan Enter untuk kembali ke menu...{RESET}")

# --- MODE 4: PEMANTAUAN REAL-TIME 24 JAM (AUTO-MIRRORING) ---
async def mode_realtime(client):
    print(f"\n{BIRU}--- MODE AUTO-MIRRORING REAL-TIME (24 JAM) ---{RESET}")
    sumber = input(f"{PUTIH}[?] Username / Link Channel Sumber : {HIJAU}").strip()
    tujuan = input(f"{PUTIH}[?] Username / Link Channel Tujuan : {HIJAU}").strip()
    print(RESET, end="")

    _, filter_konten, replacer = atur_opsi_kloning(butuh_start_id=False)

    try:
        entitas_sumber = await client.get_entity(sumber)
        entitas_tujuan = await client.get_entity(tujuan)

        print(f"\n{HIJAU}[✓] Terhubung! Memantau '{entitas_sumber.title}' -> '{entitas_tujuan.title}'{RESET}")
        print(f"{KUNING}[i] Biarkan CMD tetap terbuka. Tekan Ctrl+C untuk berhenti.{RESET}\n")

        @client.on(events.NewMessage(chats=entitas_sumber))
        async def handler_pesan_baru(event):
            pesan = event.message
            try:
                berhasil = await kirim_satu_pesan(client, entitas_tujuan, pesan, filter_konten, replacer)
                if berhasil:
                    print(f"{HIJAU}[⚡ REAL-TIME] Pesan baru (ID: {pesan.id}) berhasil diteruskan!{RESET}")
            except FloodWaitError as e:
                print(f"{KUNING}[!] FloodWait {e.seconds} detik...{RESET}")
                await asyncio.sleep(e.seconds + 2)
            except Exception as e:
                print(f"{MERAH}[-] Gagal meneruskan pesan ID {pesan.id}: {e}{RESET}")

        await client.run_until_disconnected()

    except Exception as e:
        print(f"\n{MERAH}[!] Gagal memulai pemantauan: {e}{RESET}")
        input(f"\n{PUTIH}Tekan Enter untuk kembali ke menu...{RESET}")

async def main():
    config = muat_konfigurasi()
    if not config:
        config = simpan_konfigurasi()

    client = TelegramClient('sesi_user', config['api_id'], config['api_hash'])
    await client.start()

    while True:
        tampilkan_banner()
        print(f"{HIJAU}[✓] Status Akun: Terhubung{RESET}\n")
        print(f"{PUTIH}Pilih Menu Tools:{RESET}")
        print(f"  {BIRU}[1]{PUTIH} Salin Konten ke Channel Baru")
        print(f"  {BIRU}[2]{PUTIH} Salin Konten ke Grup Baru")
        print(f"  {BIRU}[3]{PUTIH} Mode Auto-Mirroring Real-Time (24 Jam)")
        print(f"  {BIRU}[4]{PUTIH} Ganti API ID & API Hash")
        print(f"  {MERAH}[0]{PUTIH} Keluar\n")

        pilihan = input(f"{KUNING}Pilih nomor menu > {RESET}").strip()

        if pilihan == '1':
            await proses_salin(client, is_grup=False)
        elif pilihan == '2':
            await proses_salin(client, is_grup=True)
        elif pilihan == '3':
            await mode_realtime(client)
        elif pilihan == '4':
            config = simpan_konfigurasi()
            print(f"{KUNING}[!] Silakan jalankan ulang tools untuk memakai API baru.{RESET}")
            break
        elif pilihan == '0':
            print(f"{HIJAU}Terima kasih telah menggunakan TeleCloner!{RESET}")
            break
        else:
            print(f"{MERAH}[!] Pilihan tidak valid.{RESET}")
            await asyncio.sleep(1)

if __name__ == '__main__':
    try:
        asyncio.run(main())
        if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(f"\n{MERAH}[!] Program dihentikan oleh pengguna.{RESET}")
        sys.exit(0)

