# Cara mengirim game ke sanagi-store

> **Beta tertutup:** untuk sekarang hanya kreator di [`kreator.json`](kreator.json)
> yang kirimannya akan diproses. Ingin bergabung? Hubungi pemilik proyek SanagiOS.

Terima kasih sudah membuat game untuk anak-anak! Ikuti langkah ini.

## 1. Buat game dengan Kit Pengembang SanagiOS

Unduh **Kit Pengembang (SDK)** SanagiOS, lalu buat gamemu dengan simulator di
dalamnya. Panduan lengkap ada di kit (`PANDUAN_KREATOR.md`). Pastikan gamemu:

- Punya `main.lua` dan `info.lua` (isi `info.lua`: `nama`, `deskripsi`,
  `jenjang`, `topik`, `versi`, `api`, dll.).
- Memakai `api = 7` atau lebih (Edisi Stabil).
- Lolos pemeriksa kit: `sanagi-simulator --periksa folder_gamemu` =
  **0 masalah, 0 peringatan**.
- Layak untuk anak 3–15 tahun (lihat `EULA.txt` di kit).

## 2. Kirim lewat Pull Request

1. *Fork* repo ini, lalu salin folder gamemu ke `kiriman/<nama_game>/`.
   `<nama_game>` harus huruf kecil, angka, atau `_` (maks 48 huruf) — contoh
   `kebun_huruf`.
2. **Jangan** memasukkan paket `.sanagi`, file ZIP, atau file hasil build —
   cukup sumber gamenya (skrip Lua + aset).
3. Buka Pull Request. CI akan menjalankan pemeriksaan dasar otomatis.

## 3. Proses peninjauan

- CI memeriksa hal-hal dasar (struktur, ukuran, versi API, jenis file).
- Pengurus toko menjalankan simulator untuk pemeriksaan penuh dan meninjau
  isi gamemu (aman & cocok untuk anak).
- Jika lolos, pengurus toko membungkus, menyegel, dan memasukkan gamemu ke
  katalog. Gamemu akan muncul di Game Store SanagiOS.

## Yang membuat PR ditolak

- Nama folder tidak sah, tidak ada `main.lua`/`info.lua`, atau `api` di bawah 7.
- Ada file berjenis aneh (program/kode biner) — game hanya boleh skrip Lua + aset.
- Isi tidak layak untuk anak, mengumpulkan data pribadi, atau menipu.

Pertanyaan? Buka Issue atau hubungi pemilik proyek.
