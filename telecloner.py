import asyncio
import json
import os
import random
import sys
from telethon import TelegramClient, events
from telethon.errors import (
    FloodWaitError,
    PeerFloodError,
    UserPrivacyRestrictedError,
    UserNotMutualContactError,
    UserChannelsTooMuchError,
    ChatWriteForbiddenError
)
from telethon.tl.functions.channels import CreateChannelRequest, InviteToChannelRequest
from telethon.tl.types import MessageMediaWebPage, MessageMediaDocument

HIJAU = '\033[92m'
KUNING = '\033[93m'
MERAH = '\033[91m'
BIRU = '\033[96m'
UNGU = '\033[95m'
PUTIH = '\033[97m'
RESET = '\033[0m'

CONFIG_FILE = 'config.json'


def bersihkan_layar():
    os.system('cls' if os.name == 'nt' else 'clear')


def tampilkan_banner():
    bersihkan_layar()
    banner = rf"""{BIRU}
  _____ ___ _    ___  ___ _    ___  _  _ ___ ___ 

 |_   _| __| |  | __|/ __| |  / _ \| \| | __| _ \
   | | | _|| |__| _|| (__| |_| (_) | .` | _||   /
   |_| |___|____|___|\___|____\___/|_|\_|___|_|_\
    {PUTIH}>> Telegram Automation & Cloner Suite v3.0 <<
    {KUNING}>> Created by: KINGSMAN <<{RESET}
    """
    print(banner)


def muat_konfigurasi():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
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
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)
    print(f"\n{HIJAU}[✓] Konfigurasi berhasil disimpan ke {CONFIG_FILE}!{RESET}")
    input("Tekan Enter untuk lanjut ke menu utama...")
    return data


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
        print(f"{KUNING}[i] Kosongkan kata pengganti (langsung Enter) untuk MENGHAPUS.")
        print(f"{KUNING}[i] Ketik 'selesai' jika sudah cukup.\n{RESET}")
        while True:
            lama = input(f"{PUTIH}  - Kata/Link lama (atau 'selesai') : {HIJAU}").strip()
            if lama.lower() == 'selesai' or lama == '':
                break
            baru = input(f"{PUTIH}  - Ganti menjadi (Enter=hapus)    : {HIJAU}").strip()
            replacer[lama] = baru
            print(f"{HIJAU}    [+] Aturan disimpan: '{lama}' -> '{baru}'{RESET}")

    footer = ""
    pakai_footer = input(f"\n{PUTIH}[?] Tambahkan Watermark / Auto-Footer di bawah postingan? (y/n) : {HIJAU}").strip().lower()
    if pakai_footer == 'y':
        print(f"{KUNING}[i] Gunakan '\\n' untuk baris baru. Contoh: \\n\\n👉 Join: @ChannelSaya{RESET}")
        footer_raw = input(f"{PUTIH}  - Masukkan teks Auto-Footer : {HIJAU}").strip()
        footer = footer_raw.replace("\\n", "\n")

    print(RESET, end="")
    return start_id, filter_konten, replacer, footer


def proses_teks(teks, replacer, footer=""):
    hasil = teks or ""
    for lama, baru in replacer.items():
        hasil = hasil.replace(lama, baru)
    hasil = hasil.strip()
    if footer:
        hasil = f"{hasil}\n{footer}".strip() if hasil else footer.strip()
    return hasil


async def kirim_satu_pesan(client, tujuan, pesan, filter_konten, replacer, footer=""):
    if pesan.action is not None:
        return False

    teks = proses_teks(pesan.text or "", replacer, footer)
    media = pesan.media

    is_webpage = isinstance(media, MessageMediaWebPage)
    is_dokumen = isinstance(media, MessageMediaDocument)

    if filter_konten == '2' and is_dokumen:
        return False
    elif filter_konten == '3' and not is_dokumen:
        return False

    if media and not is_webpage:
        file_path = await pesan.download_media()
        if file_path:
            await client.send_file(tujuan, file_path, caption=teks)
            if os.path.exists(file_path):
                os.remove(file_path)
            return True
    elif teks:
        await client.send_message(tujuan, teks, link_preview=True)
        return True

    return False


async def menu_salin_riwayat(client):
    print(f"\n{BIRU}--- MENU 1: SALIN RIWAYAT KONTEN ---{RESET}")
    sumber = input(f"{PUTIH}[?] Username / Link Sumber : {HIJAU}").strip()

    print(f"\n{PUTIH}[?] Pilih Tujuan Pengiriman:{RESET}")
    print(f"  {BIRU}[1]{PUTIH} Buat Channel Baru Otomatis")
    print(f"  {BIRU}[2]{PUTIH} Buat Grup Baru Otomatis")
    print(f"  {BIRU}[3]{PUTIH} Gunakan Channel / Grup yang Sudah Ada (Existing Target)")
    mode_tujuan = input(f"{KUNING}Pilih tujuan (1/2/3) > {HIJAU}").strip()

    tujuan = None
    nama_tujuan = ""

    try:
        if mode_tujuan in ['1', '2']:
            is_grup = (mode_tujuan == '2')
            jenis = "Grup" if is_grup else "Channel"
            nama_tujuan = input(f"{PUTIH}[?] Nama {jenis} Baru : {HIJAU}").strip()
            print(f"{KUNING}[*] Membuat {jenis} baru '{nama_tujuan}'...{RESET}")
            hasil = await client(CreateChannelRequest(
                title=nama_tujuan,
                about="Generated by TeleClonerPro v3.0",
                megagroup=is_grup
            ))
            tujuan = hasil.chats[0]
        elif mode_tujuan == '3':
            link_tujuan = input(f"{PUTIH}[?] Username / Link Channel/Grup Tujuan Anda : {HIJAU}").strip()
            tujuan = await client.get_entity(link_tujuan)
            nama_tujuan = getattr(tujuan, 'title', link_tujuan)
        else:
            print(f"{MERAH}[!] Pilihan tidak valid.{RESET}")
            return

        print(RESET, end="")
        start_id, filter_konten, replacer, footer = atur_opsi_kloning(butuh_start_id=True)
        print(f"\n{HIJAU}[✓] Target siap: '{nama_tujuan}'. Mulai menyalin pesan...{RESET}\n")

        jumlah = 0
        offset_min = start_id - 1 if start_id > 0 else 0

        async for pesan in client.iter_messages(sumber, reverse=True, min_id=offset_min):
            try:
                berhasil = await kirim_satu_pesan(client, tujuan, pesan, filter_konten, replacer, footer)
                if berhasil:
                    jumlah += 1
                    print(f"{HIJAU}[+] Tersalin: {jumlah} postingan (ID Pesan: {pesan.id}){RESET}")
                    await asyncio.sleep(random.uniform(3.0, 5.5))

            except FloodWaitError as e:
                print(f"{KUNING}[!] Limit Telegram (FloodWait). Menunggu {e.seconds} detik...{RESET}")
                await asyncio.sleep(e.seconds + 2)
            except Exception as e:
                print(f"{MERAH}[-] Gagal pada ID {pesan.id}: {e}{RESET}")
                await asyncio.sleep(4)

        print(f"\n{HIJAU}[★] SELESAI! Total {jumlah} postingan masuk ke '{nama_tujuan}'.{RESET}")

    except Exception as e:
        print(f"\n{MERAH}[!] Terjadi kesalahan: {e}{RESET}")

    input(f"\n{PUTIH}Tekan Enter untuk kembali ke menu...{RESET}")


async def menu_realtime(client):
    print(f"\n{BIRU}--- MENU 2: AUTO-MIRRORING REAL-TIME (24 JAM) ---{RESET}")
    sumber = input(f"{PUTIH}[?] Username / Link Channel Sumber : {HIJAU}").strip()
    tujuan = input(f"{PUTIH}[?] Username / Link Channel Tujuan : {HIJAU}").strip()
    print(RESET, end="")

    _, filter_konten, replacer, footer = atur_opsi_kloning(butuh_start_id=False)

    try:
        entitas_sumber = await client.get_entity(sumber)
        entitas_tujuan = await client.get_entity(tujuan)

        print(f"\n{HIJAU}[✓] Memantau '{entitas_sumber.title}' -> '{entitas_tujuan.title}'{RESET}")
        print(f"{KUNING}[i] Biarkan layar tetap terbuka. Tekan Ctrl+C untuk berhenti.{RESET}\n")

        @client.on(events.NewMessage(chats=entitas_sumber))
        async def handler_mirror(event):
            pesan = event.message
            try:
                berhasil = await kirim_satu_pesan(client, entitas_tujuan, pesan, filter_konten, replacer, footer)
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


async def menu_keyword_hunter(client):
    print(f"\n{BIRU}--- MENU 3: SMART KEYWORD HUNTER (24 JAM) ---{RESET}")
    print(f"{KUNING}[i] Memantau seluruh grup yang Anda ikuti secara otomatis.")
    print(f"{KUNING}[i] Notifikasi & link chat langsung dikirim ke 'Saved Messages' Anda.\n{RESET}")

    kw_input = input(f"{PUTIH}[?] Masukkan kata kunci (pisahkan koma, cth: cari jasa, wtb, butuh editor) :\n    > {HIJAU}").strip()
    keywords = [k.strip().lower() for k in kw_input.split(",") if k.strip()]

    if not keywords:
        print(f"{MERAH}[!] Kata kunci tidak boleh kosong.{RESET}")
        await asyncio.sleep(1.5)
        return

    print(f"\n{HIJAU}[✓] Hunter Aktif! Memburu kata kunci: {keywords}{RESET}")
    print(f"{KUNING}[i] Tekan Ctrl+C untuk berhenti.{RESET}\n")

    @client.on(events.NewMessage(incoming=True))
    async def handler_hunter(event):
        if not event.is_group:
            return
        teks = (event.raw_text or "").lower()
        for kw in keywords:
            if kw in teks:
                chat = await event.get_chat()
                sender = await event.get_sender()
                nama_grup = getattr(chat, 'title', 'Grup Privat')
                username_grup = getattr(chat, 'username', None)
                nama_pengirim = getattr(sender, 'first_name', 'Pengguna')
                username_pengirim = getattr(sender, 'username', 'Tidak ada')

                link_pesan = f"https://t.me/{username_grup}/{event.id}" if username_grup else "Grup Privat (Cek langsung di aplikasi)"

                laporan = (
                    f"🎯 **KEYWORD HUNTER MATCH!**\n"
                    f"🔑 **Kata Kunci:** `{kw}`\n"
                    f"📌 **Grup:** {nama_grup}\n"
                    f"👤 **Pengirim:** {nama_pengirim} (@{username_pengirim})\n"
                    f"🔗 **Link Pesan:** {link_pesan}\n\n"
                    f"💬 **Isi Pesan:**\n{event.raw_text}"
                )
                print(f"{HIJAU}[🎯 MATCH '{kw}'] di {nama_grup} oleh {nama_pengirim}!{RESET}")
                await client.send_message('me', laporan)
                break

    await client.run_until_disconnected()


async def menu_auto_comment(client):
    print(f"\n{BIRU}--- MENU 4: SMART AUTO-COMMENT FIRST ---{RESET}")
    print(f"{KUNING}[i] Otomatis menjadi komentator pertama setiap kali channel target memposting.{RESET}\n")

    target_input = input(f"{PUTIH}[?] Username/Link Channel Target (pisahkan koma jika lebih dari 1) :\n    > {HIJAU}").strip()
    targets = [t.strip() for t in target_input.split(",") if t.strip()]
    komentar = input(f"{PUTIH}[?] Teks Komentar Otomatis Anda : {HIJAU}").strip()
    delay = input(f"{PUTIH}[?] Jeda sebelum komentar (detik, disarankan 2-5) [Default 2] : {HIJAU}").strip()
    jeda_detik = int(delay) if delay.isdigit() else 2

    try:
        entitas_list = []
        for t in targets:
            ent = await client.get_entity(t)
            entitas_list.append(ent)
            print(f"{HIJAU}[✓] Terhubung ke target: {ent.title}{RESET}")

        print(f"\n{KUNING}[i] Auto-Comment siap beraksi! Tekan Ctrl+C untuk berhenti.\n{RESET}")

        @client.on(events.NewMessage(chats=entitas_list))
        async def handler_comment(event):
            if event.grouped_id:
                await asyncio.sleep(1.5)
            try:
                await asyncio.sleep(jeda_detik)
                await client.send_message(event.chat_id, komentar, comment_to=event.id)
                chat = await event.get_chat()
                print(f"{HIJAU}[💬 PERTAMAX] Berhasil komentar di '{chat.title}' (Post ID: {event.id})!{RESET}")
            except ChatWriteForbiddenError:
                print(f"{MERAH}[-] Channel target tidak mengaktifkan kolom komentar / Anda dibatasi.{RESET}")
            except FloodWaitError as e:
                print(f"{KUNING}[!] FloodWait {e.seconds} detik...{RESET}")
                await asyncio.sleep(e.seconds + 2)
            except Exception as e:
                print(f"{MERAH}[-] Gagal komentar: {e}{RESET}")

        await client.run_until_disconnected()

    except Exception as e:
        print(f"\n{MERAH}[!] Terjadi kesalahan: {e}{RESET}")
        input(f"\n{PUTIH}Tekan Enter untuk kembali ke menu...{RESET}")


async def menu_member_adder(client):
    print(f"\n{BIRU}--- MENU 5: AUTO-SCRAPER & MEMBER ADDER ---{RESET}")
    print(f"{MERAH}[!] PERINGATAN KEAMANAN AKUN:{RESET}")
    print(f"{KUNING}    Gunakan jeda minimal 60-90 detik & maksimal 25-30 orang/hari agar akun aman dari limit!{RESET}\n")

    grup_sumber = input(f"{PUTIH}[?] Username / Link Grup Sumber (Target Scrape) : {HIJAU}").strip()
    grup_tujuan = input(f"{PUTIH}[?] Username / Link Grup Tujuan Anda           : {HIJAU}").strip()
    maks_input = input(f"{PUTIH}[?] Maksimal jumlah member yang ingin diundang [Default 20] : {HIJAU}").strip()
    jeda_input = input(f"{PUTIH}[?] Jeda antar undangan dalam detik [Default 60]            : {HIJAU}").strip()

    maks_undang = int(maks_input) if maks_input.isdigit() else 20
    jeda_undang = int(jeda_input) if jeda_input.isdigit() else 60

    try:
        ent_sumber = await client.get_entity(grup_sumber)
        ent_tujuan = await client.get_entity(grup_tujuan)

        print(f"\n{KUNING}[*] Mengambil daftar anggota dari '{ent_sumber.title}'...{RESET}")
        anggota = await client.get_participants(ent_sumber, limit=500)
        print(f"{HIJAU}[✓] Ditemukan {len(anggota)} anggota. Memulai proses undang ke '{ent_tujuan.title}'...{RESET}\n")

        berhasil = 0
        for user in anggota:
            if berhasil >= maks_undang:
                print(f"\n{HIJAU}[★] Target harian ({maks_undang} anggota) tercapai! Berhenti demi keamanan akun.{RESET}")
                break

            if user.bot or user.deleted:
                continue

            nama = user.first_name or str(user.id)
            try:
                await client(InviteToChannelRequest(channel=ent_tujuan, users=[user]))
                berhasil += 1
                print(f"{HIJAU}[+] ({berhasil}/{maks_undang}) Berhasil menambahkan: {nama} (ID: {user.id}){RESET}")
                await asyncio.sleep(random.uniform(jeda_undang, jeda_undang + 15))

            except PeerFloodError:
                print(f"\n{MERAH}[!] TERDETEKSI PEER FLOOD! Telegram membatasi akun Anda sementara. Proses dihentikan otomatis.{RESET}")
                break
            except FloodWaitError as e:
                print(f"{KUNING}[!] FloodWait {e.seconds} detik. Menunggu...{RESET}")
                await asyncio.sleep(e.seconds + 5)
            except (UserPrivacyRestrictedError, UserNotMutualContactError, UserChannelsTooMuchError):
                print(f"{KUNING}[-] Dilewati (Privasi dikunci / grup penuh): {nama}{RESET}")
                await asyncio.sleep(3)
            except Exception as e:
                print(f"{MERAH}[-] Gagal menambahkan {nama}: {e}{RESET}")
                await asyncio.sleep(5)

    except Exception as e:
        print(f"\n{MERAH}[!] Terjadi kesalahan: {e}{RESET}")

    input(f"\n{PUTIH}Tekan Enter untuk kembali ke menu...{RESET}")


async def main():
    config = muat_konfigurasi()
    if not config:
        config = simpan_konfigurasi()

    client = TelegramClient('sesi_user', config['api_id'], config['api_hash'])
    await client.start()

    while True:
        tampilkan_banner()
        print(f"{HIJAU}[✓] Status Akun: Terhubung (v3.0 Commercial Suite){RESET}\n")
        print(f"{PUTIH}Pilih Menu Tools:{RESET}")
        print(f"  {BIRU}[1]{PUTIH} Salin Riwayat Konten (Channel/Grup Baru & Existing Target)")
        print(f"  {BIRU}[2]{PUTIH} Auto-Mirroring Real-Time (24 Jam + Auto-Footer)")
        print(f"  {UNGU}[3]{PUTIH} Smart Keyword Hunter (Pemburu Peluang Real-Time)")
        print(f"  {UNGU}[4]{PUTIH} Smart Auto-Comment First (Pertamax di Channel Besar)")
        print(f"  {UNGU}[5]{PUTIH} Auto-Scraper & Member Adder (Tambah Anggota Grup)")
        print(f"  {KUNING}[6]{PUTIH} Ganti API ID & API Hash")
        print(f"  {MERAH}[0]{PUTIH} Keluar\n")

        pilihan = input(f"{KUNING}Pilih nomor menu > {RESET}").strip()

        if pilihan == '1':
            await menu_salin_riwayat(client)
        elif pilihan == '2':
            await menu_realtime(client)
        elif pilihan == '3':
            await menu_keyword_hunter(client)
        elif pilihan == '4':
            await menu_auto_comment(client)
        elif pilihan == '5':
            await menu_member_adder(client)
        elif pilihan == '6':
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
