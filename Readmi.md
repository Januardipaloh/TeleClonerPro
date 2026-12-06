TeleClonerPro v2.0

**Auto Channel & Group Cloner + Real-Time Mirroring Tool untuk Telegram** berbasis Python dan Telethon.

---

## Fitur Utama (v2.0)

* **Auto Create & Clone:** Otomatis membuat Channel atau Grup baru lalu menyalin seluruh isi postingan dari sumber.
* **Mode Auto-Mirroring Real-Time (24 Jam):** Memantau channel/grup sumber secara langsung dan meneruskan setiap postingan baru detik itu juga.
* **Mulai dari ID Pesan Tertentu (`Start ID`):** Lanjutkan proses kloning dari titik terakhir tanpa harus mengulang dari awal.
* **Pembersih Teks & Text Replacer Otomatis:** Ubah username/link sumber ke link Anda sendiri atau hapus kalimat promosi tertentu secara massal.
* **Filter Jenis Konten:** Pilih untuk menyalin **Semua Konten**, **Hanya Teks & Foto (Hemat Kuota)**, atau **Hanya Video & Dokumen**.
* **Link Preview Fix:** Pratinjau tautan (*WebPage Preview*) tetap muncul utuh dan tidak rusak saat pesan diteruskan.
* **Anti-Limit (`FloodWait` Handler):** Otomatis menyesuaikan jeda waktu jika terkena batasan pengiriman dari server Telegram.

---

## 🛠️ Persyaratan Sistem

* **Python 3.8+**
* **Git**
* **API ID & API Hash Telegram** (Dapatkan secara gratis di [my.telegram.org](https://telegram.org))

* Cara Instalasi Pertama Kali (Windows CMD / Termux)
1.	Siapkan API ID dan API Hash yang didapat dari situs resmi my.telegram.org
2.	Masukkan nomor telepon akun Telegram Anda (gunakan kode negara, contoh: +628123456789) beserta kode OTP yang dikirim ke aplikasi Telegram.


Pastikan Python dan Git sudah terinstal di perangkat Anda, lalu jalankan perintah berikut secara berurutan:
1.	cmd
2.	git clone https://github.com/Januardipaloh/TeleClonerPro 
3.	cd TeleClonerPro
4.	pip install -r Requirements.txt
5.	python telecloner.py 

