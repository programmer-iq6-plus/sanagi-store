#!/usr/bin/env python3
# =====================================================================
# tandatangani.py — Alat tanda tangan untuk pengurus toko (maintainer)
# =====================================================================
# Hanya butuh Python 3 (tanpa memasang apa pun). Kunci rahasia TIDAK PERNAH
# masuk ke repo — disimpan di ~/.sanagi/sanagi_store.rahasia (atau --kunci).
#
# Cara pakai:
#   python3 alat/tandatangani.py buat-kunci                 # sekali saja
#   python3 alat/tandatangani.py kunci-umum                 # tampilkan kunci umum
#   python3 alat/tandatangani.py tanda catalog/cabut.json --ranah sanagi-cabut-1
#   python3 alat/tandatangani.py periksa catalog/cabut.json --ranah sanagi-cabut-1
#
# Lokasi kunci rahasia: --kunci <file>, env SANAGI_STORE_KUNCI, atau
# ~/.sanagi/sanagi_store.rahasia.
# =====================================================================
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sanagi_kripto as sk                              # noqa: E402


def lokasi_kunci(argv):
    if "--kunci" in argv:
        i = argv.index("--kunci")
        if i + 1 >= len(argv):
            sys.exit("Berhenti: --kunci butuh nama file")
        return argv[i + 1]
    if os.environ.get("SANAGI_STORE_KUNCI"):
        return os.environ["SANAGI_STORE_KUNCI"]
    return os.path.join(os.path.expanduser("~"), ".sanagi", "sanagi_store.rahasia")


def ambil_ranah(argv):
    if "--ranah" not in argv:
        sys.exit("Berhenti: perintah ini butuh --ranah <nama> (mis. sanagi-katalog-1)")
    i = argv.index("--ranah")
    if i + 1 >= len(argv):
        sys.exit("Berhenti: --ranah butuh nilai")
    return argv[i + 1]


def main():
    argv = sys.argv[1:]
    if not argv:
        sys.exit("pakai: tandatangani.py buat-kunci | kunci-umum | "
                 "tanda <berkas> --ranah <r> | periksa <berkas> --ranah <r> [--kunci file]")
    if not sk.uji_rfc():
        sys.exit("Berhenti: uji mandiri Ed25519 GAGAL (jangan dipakai)")

    perintah = argv[0]
    if perintah == "buat-kunci":
        umum = sk.buat_kunci(lokasi_kunci(argv))
        print(f"Kunci rahasia dibuat: {lokasi_kunci(argv)}")
        print("SIMPAN CADANGANNYA offline (flashdisk terkunci). Hilang = tidak bisa\n"
              "menandatangani katalog; bocor = orang lain bisa memalsukan katalog toko.")
        print(f"Kunci umum (tanam di SanagiOS src/segel.c kelak): {umum.hex()}")
    elif perintah == "kunci-umum":
        benih = sk.baca_kunci(lokasi_kunci(argv))
        print(sk.kunci_umum_dari(benih).hex())
    elif perintah == "tanda" and len(argv) >= 2 and not argv[1].startswith("--"):
        ranah = ambil_ranah(argv)
        benih = sk.baca_kunci(lokasi_kunci(argv))
        umum = sk.tandatangani_berkas(argv[1], benih, ranah)
        print(f"Ditandatangani: {argv[1]}.segel (ranah {ranah}, kunci {umum[:16]}...)")
    elif perintah == "periksa" and len(argv) >= 2 and not argv[1].startswith("--"):
        ranah = ambil_ranah(argv)
        ok, kunci, alasan = sk.periksa_berkas(argv[1], ranah)
        if ok:
            print(f"{argv[1]}: TANDA SAH (ranah {ranah}, kunci {kunci})")
        else:
            sys.exit(f"{argv[1]}: TIDAK SAH — {alasan}")
    else:
        sys.exit("Perintah tidak dikenal. Jalankan tanpa argumen untuk bantuan.")


if __name__ == "__main__":
    main()
