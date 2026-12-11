# Kunci umum toko (sanagi-store)

Kunci **umum** (public) boleh dilihat siapa saja — dengannya orang bisa
**memeriksa** tanda tangan, tapi **tidak** bisa membuat tanda tangan palsu.
Kunci **rahasia** TIDAK PERNAH ada di repo ini; disimpan offline oleh pengurus
toko.

> ## ⚠️ CATATAN: tanda tangan masih MANUAL/OFFLINE
>
> Keputusan pemilik proyek **2026-12-11**: untuk sekarang penandatanganan katalog
> & daftar cabut dilakukan **manual di komputer pemilik proyek** (kunci rahasia
> tetap offline, tidak di cloud). Jadi **setiap kali katalog/daftar cabut berubah,
> jalankan `alat/bangun_katalog.py` / `alat/tandatangani.py` sendiri lalu commit
> berkas `.segel`-nya** — CI **belum** menandatangani otomatis.
>
> **Rencana ke depan (belum dikerjakan):** CI menandatangani & menerbitkan katalog
> **otomatis** saat Pull Request di-merge, memakai kunci khusus-CI yang disimpan di
> **GitHub Secret** (terpisah dari kunci utama). Lihat ide no. 30 di repo utama
> (portal & distribusi otomatis). Jangan lupa: selama catatan ini ada, prosesnya
> masih manual.

## Kunci yang dipakai

| Keperluan | Ranah tanda tangan | Kunci umum (Ed25519, 64 heksa) |
| --- | --- | --- |
| Tanda tangan **katalog** (`catalog/katalog.lua`) | `sanagi-katalog-1` | `65d6f92f44ad44ac4c9db24eb632d7de22fcbd32b8352228b1ccc01896ac9564` |
| Tanda tangan **daftar cabut** (`catalog/cabut.lua`) | `sanagi-cabut-1` | `65d6f92f44ad44ac4c9db24eb632d7de22fcbd32b8352228b1ccc01896ac9564` |

> Keduanya memakai **satu kunci toko** yang sama untuk saat ini (`65d6f92f…`),
> dibedakan oleh *ranah* supaya tanda tangan katalog tidak bisa dipakai ulang
> sebagai tanda tangan cabut.

## Dipakai di mana

- **Di sini (sanagi-store):** alat `tandatangani.py`/`bangun_katalog.py`
  membuat tanda tangan dengan kunci rahasia toko.
- **Di SanagiOS (nanti):** saat SanagiOS belajar mengunduh katalog online,
  kunci umum toko di atas ditanam di `src/segel.c` sebagai kunci tepercaya
  untuk memeriksa tanda tangan katalog & daftar cabut. (Segel tiap paket
  `.sanagi` tetap diperiksa dengan kunci **penerbit** seperti sekarang.)

## Pesan yang ditandatangani

Tanda tangan dibuat di atas: `<ranah>` + `"\n"` + isi berkas (byte apa adanya).
File tanda tangan `<berkas>.segel` berisi 4 baris teks:

```
sanagi-tanda 1
ranah <ranah>
kunci <kunci umum 64 heksa>
tanda <tanda tangan 128 heksa>
```
