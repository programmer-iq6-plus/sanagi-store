# Kunci umum toko (sanagi-store)

Kunci **umum** (public) boleh dilihat siapa saja — dengannya orang bisa
**memeriksa** tanda tangan, tapi **tidak** bisa membuat tanda tangan palsu.
Kunci **rahasia** TIDAK PERNAH ada di repo ini; disimpan offline oleh pengurus
toko.

## Kunci yang dipakai

| Keperluan | Ranah tanda tangan | Kunci umum (Ed25519, 64 heksa) |
| --- | --- | --- |
| Tanda tangan **katalog** (`catalog/katalog.json`) | `sanagi-katalog-1` | `65d6f92f44ad44ac4c9db24eb632d7de22fcbd32b8352228b1ccc01896ac9564` |
| Tanda tangan **daftar cabut** (`catalog/cabut.json`) | `sanagi-cabut-1` | `65d6f92f44ad44ac4c9db24eb632d7de22fcbd32b8352228b1ccc01896ac9564` |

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
