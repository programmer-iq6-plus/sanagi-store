# sanagi-store — Toko game SanagiOS

Repo ini adalah **"toko"** resmi tempat game pembelajaran untuk SanagiOS
(laptop belajar anak 3–15 tahun) dikumpulkan, diperiksa, dan diterbitkan.
SanagiOS kelak mengunduh **katalog** dari sini untuk menampilkan daftar game
di Game Store-nya.

> **Status: beta tertutup.** Untuk sekarang hanya kreator di daftar
> [`kreator.json`](kreator.json) yang boleh mengirim game. Ingin ikut?
> Hubungi pemilik proyek SanagiOS.

## Cara kerjanya (gambaran besar)

Analogi: bayangkan toko buku sekolah. Penulis mengirim naskah (kiriman game),
petugas memeriksanya, buku yang lolos diberi **cap toko** dan dimasukkan ke
**daftar menu** (katalog) yang juga diberi cap supaya tidak bisa dipalsukan.
Kalau ada buku yang ternyata bermasalah, namanya dimasukkan ke **daftar tarik**
(cabut) sehingga tidak dijual lagi.

1. **Kreator mengirim game** lewat Pull Request: menaruh folder gamenya di
   `kiriman/<nama_game>/` (berisi `main.lua`, `info.lua`, dan aset).
2. **CI memeriksa dasar** (lihat [`.github/workflows/periksa.yml`](.github/workflows/periksa.yml)):
   nama folder, ada `main.lua`/`info.lua`, versi API, ukuran, jenis file.
3. **Pengurus toko memeriksa penuh** dengan menjalankan game di simulator kit
   SanagiOS (`sanagi jalan <folder>`) + pemeriksa (`sanagi cek <folder>`),
   lalu meninjau isinya.
4. **Jika lolos**, pengurus toko: membungkus game jadi paket `.sanagi`,
   **menyegelnya** dengan kunci penerbit, menaruhnya di `paket/`, lalu
   **membangun ulang katalog dan menandatanganinya**.
5. **SanagiOS mengunduh** `catalog/katalog.lua` (+ tanda tangannya),
   memeriksa tanda tangan katalog **dan** segel tiap paket, lalu menampilkan
   game yang sah di Game Store. Game di [`catalog/cabut.lua`](catalog/cabut.lua)
   diabaikan/ditolak.

## Dua tanda tangan (dua "cap")

Keamanannya bertingkat — semua memakai **Ed25519** (sama dengan SanagiOS):

| Cap | Siapa yang pegang kuncinya | Melindungi apa |
| --- | --- | --- |
| **Segel paket** (`paket.segel` di dalam `.sanagi`) | penerbit SanagiOS (kunci utama/cadangan) | isi game tidak diubah & berasal dari penerbit tepercaya |
| **Tanda tangan katalog** (`catalog/katalog.lua.segel`) | kunci TOKO (repo ini) | daftar game tidak dipalsukan |
| **Tanda tangan daftar cabut** (`catalog/cabut.lua.segel`) | kunci TOKO | daftar tarik tidak dipalsukan |

**Kunci rahasia TIDAK PERNAH ada di repo ini.** Hanya kunci **umum** yang
boleh dilihat/ditanam di SanagiOS. Kunci umum toko saat ini tercatat di
[`docs/KUNCI.md`](docs/KUNCI.md).

## Isi repo

```
kiriman/        folder game kiriman kreator (sumber, sebelum dibungkus)
paket/          paket .sanagi yang sudah disetujui + disegel (+ <id>.json kreator)
catalog/
  katalog.lua        daftar game (dibangun otomatis) + .segel
  cabut.lua          daftar game yang dicabut + .segel
kreator.json    daftar kreator beta tertutup (login GitHub yang boleh kirim)
alat/
  bungkus.py          bungkus folder game -> paket .sanagi
  bangun_katalog.py   bangun (dan tandatangani) katalog dari paket/
  tandatangani.py     tandatangani / periksa berkas (katalog, cabut)
  periksa_kiriman.py  pemeriksa dasar kiriman (dipakai CI)
  sanagi_kripto.py    inti Ed25519 (Python murni, tanpa pustaka luar)
docs/KUNCI.md   kunci umum toko + penjelasan ranah tanda tangan
```

## Untuk pengurus toko (maintainer)

Butuh hanya Python 3. Kunci rahasia toko disimpan di
`~/.sanagi/sanagi_store.rahasia` (di luar repo; di Windows:
`C:\Users\<nama>\.sanagi\...`), atau tunjuk dengan `--kunci <file>`.

```
# memeriksa satu kiriman
python3 alat/periksa_kiriman.py kiriman/nama_game

# membungkus paket
python3 alat/bungkus.py kiriman/nama_game paket/nama_game.sanagi
# menyegel paket memakai kunci PENERBIT (bukan kunci toko) dengan alat
# penyegel SanagiOS di repo sanagi_os: segel_paket.py segel <paket>
# (segel paket memakai format "sanagi-segel" yang diperiksa SanagiOS saat memasang)

# membangun ulang + menandatangani katalog
python3 alat/bangun_katalog.py --tanda

# mencabut sebuah game: tambahkan entri ke catalog/cabut.lua lalu
python3 alat/tandatangani.py tanda catalog/cabut.lua --ranah sanagi-cabut-1
```

## Lisensi

Alat (`alat/`) boleh dipakai untuk membuat dan menerbitkan game SanagiOS.
Game yang dikirim tetap milik kreatornya. Lihat [`LICENSE.md`](LICENSE.md).
