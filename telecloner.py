import asyncio, json, os, sys
from telethon import TelegramClient, events
from telethon.tl.functions.channels import CreateChannelRequest

HIJAU, KUNING, MERAH, BIRU, PUTIH, RESET = '\033[92m', '\033[93m', '\033[91m', '\033[96m', '\033[97m', '\033[0m'
CONFIG_FILE = 'config.json'

def bersihkan_layar():
    os.system('cls' if os.name == 'nt' else 'clear')

def tampilkan_banner():
    bersihkan_layar()
    print(f"""{BIRU}
  _____ ___ _    ___  ___ _    ___  _  _ ___ ___ 

 |_   _| __| |  | __|/ __| |  / _ \| \| | __| _ \\
   | | | _|| |__| _|| (__| |_| (_) | .` | _||   /
   |_| |___|____|___|\___|____\___/|_|\_|___|_|_\\
    {PUTIH}>> Auto Channel & Group Cloner Tool v2.0 <<
    {KUNING}>> Created by: KINGSMAN (Pro Edition)  {KUNING}").strip() == '2')
        tujuan, nama_tujuan = await pilih_tujuan(client, is_grup)
        mode_filter = input(f"{PUTIH}Filter:{RESET} [1] Semua [2] Teks/Foto [3] Video/File > {KUNING}").strip()
        if mode_filter not in ['1', '2', '3']:
            mode_filter = '1'
        daftar_ganti = input_aturan_replacer()

        print(f"\n{HIJAU}[★] LIVE MIRRORING AKTIF! ({nama_tujuan}){RESET}")
        print(f"{KUNING}[*] Menunggu postingan baru... (Ctrl+C untuk berhenti){RESET}\n")

        @client.on(events.NewMessage(chats=entitas_sumber))
        async def pantau(event):
            try:
                if await kirim_satu_pesan(client, event.message, tujuan, daftar_ganti, mode_filter):
                    print(f"{HIJAU}[LIVE +] Pesan baru (ID: {event.message.id}) diteruskan!{RESET}")
            except Exception as e:
                print(f"{MERAH}[LIVE -] Gagal ID {event.message.id}: {e}{RESET}")
        await client.run_until_disconnected()
    except Exception as e:
        print(f"\n{MERAH}[!] Error: {e}{RESET}")
        input(f"\n{PUTIH}Tekan Enter untuk kembali...{RESET}")

async def main():
    config = muat_konfigurasi() or simpan_konfigurasi()
    client = TelegramClient('sesi_user', config['api_id'], config['api_hash'])
    await client.start()
    while True:
        tampilkan_banner()
        print(f"{HIJAU}[✓] Status: Terhubung (KINGSMAN v2.0){RESET}\n")
        print(f"  {BIRU}[1]{PUTIH} Salin Riwayat ke Channel (Baru / Lanjut ID)")
        print(f"  {BIRU}[2]{PUTIH} Salin Riwayat ke Grup (Baru / Lanjut ID)")
        print(f"  {BIRU}[3]{PUTIH} Mode Live Mirroring (Auto-Copy Real-Time)")
        print(f"  {BIRU}[4]{PUTIH} Ganti API ID & API Hash")
        print(f"  {MERAH}[0]{PUTIH} Keluar\n")
        pilihan = input(f"{KUNING}Pilih nomor menu > {RESET}").strip()
        if pilihan == '1':
            await mode_salin_riwayat(client, False)
        elif pilihan == '2':
            await mode_salin_riwayat(client, True)
        elif pilihan == '3':
            await mode_live_mirroring(client)
        elif pilihan == '4':
            simpan_konfigurasi()
            print(f"{KUNING}[!] Jalankan ulang tools untuk memakai API baru.{RESET}")
            break
        elif pilihan == '0':
            break

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(0)
