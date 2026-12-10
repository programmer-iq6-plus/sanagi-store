# =====================================================================
# sanagi_kripto.py — Tanda tangan Ed25519 untuk sanagi-store
# =====================================================================
# Dipakai alat/tandatangani.py dan alat/bangun_katalog.py untuk menandatangani
# katalog dan daftar cabut, serta untuk memeriksanya.
#
# Analogi: kunci RAHASIA = stempel (hanya pemilik toko yang punya, TIDAK
# PERNAH masuk ke repo). Kunci UMUM = contoh cap (boleh dilihat siapa saja,
# nanti ditanam di SanagiOS). Dengan kunci umum orang bisa MEMERIKSA cap,
# tapi tidak bisa MEMBUAT cap. Jadi keamanan ada pada kunci rahasia, bukan
# pada kode ini — kode ini boleh publik.
#
# Isi:
#   1. Ed25519 (RFC 8032, Python murni — sama persis dengan yang dipakai
#      SanagiOS, supaya tanda tangan yang dibuat di sini bisa diperiksa di
#      sana kelak)
#   2. Kunci: baca_kunci, buat_kunci, kunci_umum_dari
#   3. Tanda tangan berkas dengan "ranah" (pemisah supaya tanda tangan
#      katalog tidak bisa dipakai ulang sebagai tanda tangan cabut, dll.)
# =====================================================================
import hashlib
import os
import secrets
import sys

# ------------------------------------------------------------------
# 1. Ed25519 (RFC 8032 bagian 6, rujukan). Titik kurva dalam koordinat
#    "extended" (X, Y, Z, T) supaya penjumlahan tanpa pembagian.
# ------------------------------------------------------------------
P = 2 ** 255 - 19                                       # bilangan prima kurva
Q = 2 ** 252 + 27742317777372353535851937790883648493   # jumlah titik grup
D = -121665 * pow(121666, P - 2, P) % P


def _sha512_int(b):
    return int.from_bytes(hashlib.sha512(b).digest(), "little")


def _tambah(a, b):
    """Jumlahkan dua titik kurva."""
    A = (a[1] - a[0]) * (b[1] - b[0]) % P
    B = (a[1] + a[0]) * (b[1] + b[0]) % P
    C = 2 * a[3] * b[3] * D % P
    Dd = 2 * a[2] * b[2] % P
    E, F, G, H = B - A, Dd - C, Dd + C, B + A
    return (E * F % P, G * H % P, F * G % P, E * H % P)


def _kali(s, t):
    """s x titik t (dobel-dan-tambah)."""
    hasil = (0, 1, 1, 0)                                # titik nol
    while s > 0:
        if s & 1:
            hasil = _tambah(hasil, t)
        t = _tambah(t, t)
        s >>= 1
    return hasil


def _sama(a, b):
    return (a[0] * b[2] - b[0] * a[2]) % P == 0 and (a[1] * b[2] - b[1] * a[2]) % P == 0


_AKAR_MIN1 = pow(2, (P - 1) // 4, P)


def _cari_x(y, tanda):
    if y >= P:
        return None
    x2 = (y * y - 1) * pow(D * y * y + 1, P - 2, P) % P
    if x2 == 0:
        return None if tanda else 0
    x = pow(x2, (P + 3) // 8, P)
    if (x * x - x2) % P != 0:
        x = x * _AKAR_MIN1 % P
    if (x * x - x2) % P != 0:
        return None
    if (x & 1) != tanda:
        x = P - x
    return x


_GY = 4 * pow(5, P - 2, P) % P
_GX = _cari_x(_GY, 0)
TITIK_G = (_GX, _GY, 1, _GX * _GY % P)                  # titik dasar


def _padat(t):
    zi = pow(t[2], P - 2, P)
    x, y = t[0] * zi % P, t[1] * zi % P
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


def _urai(b):
    if len(b) != 32:
        return None
    y = int.from_bytes(b, "little")
    tanda = y >> 255
    y &= (1 << 255) - 1
    x = _cari_x(y, tanda)
    if x is None:
        return None
    return (x, y, 1, x * y % P)


def _rahasia_lebar(benih):
    h = hashlib.sha512(benih).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return a, h[32:]


def kunci_umum_dari(benih):
    """Kunci umum (32 byte) dari benih rahasia (32 byte)."""
    a, _ = _rahasia_lebar(benih)
    return _padat(_kali(a, TITIK_G))


def tanda_tangan(benih, pesan):
    """Tanda tangan Ed25519 (64 byte)."""
    a, awalan = _rahasia_lebar(benih)
    A = _padat(_kali(a, TITIK_G))
    r = _sha512_int(awalan + pesan) % Q
    R = _padat(_kali(r, TITIK_G))
    h = _sha512_int(R + A + pesan) % Q
    s = (r + h * a) % Q
    return R + s.to_bytes(32, "little")


def cek_tanda(umum, pesan, tanda):
    """True jika `tanda` sah untuk `pesan` dari pemilik kunci `umum`."""
    if len(umum) != 32 or len(tanda) != 64:
        return False
    A = _urai(umum)
    R = _urai(tanda[:32])
    if A is None or R is None:
        return False
    s = int.from_bytes(tanda[32:], "little")
    if s >= Q:
        return False
    h = _sha512_int(tanda[:32] + umum + pesan) % Q
    return _sama(_kali(s, TITIK_G), _tambah(R, _kali(h, A)))


def uji_rfc():
    """Vektor uji 2 RFC 8032 (pesan 1 byte 0x72): tanda sah diterima,
    tanda yang diubah 1 bit ditolak. Dipanggil alat sebelum menandatangani."""
    benih = bytes.fromhex("4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb")
    umum = bytes.fromhex("3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c")
    pesan = bytes([0x72])
    tanda = tanda_tangan(benih, pesan)
    return tanda.hex() == (
        "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da"
        "085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00"
    ) and cek_tanda(umum, pesan, tanda) and not cek_tanda(umum, pesan, tanda[:10] + bytes([tanda[10] ^ 1]) + tanda[11:])


# ------------------------------------------------------------------
# 2. Kunci rahasia = teks 2 baris (sama format dengan SanagiOS):
#      sanagi-kunci-rahasia 1
#      <benih 32 byte, 64 huruf heksa>
# ------------------------------------------------------------------
def baca_kunci(path):
    """Benih rahasia (32 byte) dari file kunci."""
    try:
        with open(path, encoding="ascii") as f:
            baris = f.read().split()
    except OSError:
        sys.exit(f"Berhenti: kunci rahasia tidak ditemukan di {path}\n"
                 "(buat dulu: alat/tandatangani.py buat-kunci --kunci <file>)")
    if len(baris) != 3 or baris[0] != "sanagi-kunci-rahasia" or baris[1] != "1" or len(baris[2]) != 64:
        sys.exit(f"Berhenti: {path} bukan file kunci SanagiOS")
    return bytes.fromhex(baris[2])


def buat_kunci(path):
    if os.path.exists(path):
        sys.exit(f"Berhenti: {path} sudah ada. Kunci lama TIDAK ditimpa.")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    benih = secrets.token_bytes(32)                     # acak dari sistem operasi
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="ascii", newline="\n") as f:
        f.write("sanagi-kunci-rahasia 1\n" + benih.hex() + "\n")
    return kunci_umum_dari(benih)


# ------------------------------------------------------------------
# 3. Tanda tangan berkas dengan RANAH (pemisah ranah / domain separator).
#    Pesan yang ditandatangani = ranah.encode() + b"\n" + isi berkas.
#    File tanda tangan `<berkas>.segel` (teks 4 baris):
#      sanagi-tanda 1
#      ranah <ranah>
#      kunci <kunci umum 64 heksa>
#      tanda <tanda tangan 128 heksa>
# ------------------------------------------------------------------
def _pesan(ranah, isi):
    return ranah.encode("ascii") + b"\n" + isi


def tandatangani_berkas(path, benih, ranah):
    """Buat `<path>.segel` untuk isi `path`. Kembali kunci umum (hex)."""
    with open(path, "rb") as f:
        isi = f.read()
    umum = kunci_umum_dari(benih)
    tanda = tanda_tangan(benih, _pesan(ranah, isi))
    teks = (f"sanagi-tanda 1\nranah {ranah}\n"
            f"kunci {umum.hex()}\ntanda {tanda.hex()}\n")
    with open(path + ".segel", "w", encoding="ascii", newline="\n") as f:
        f.write(teks)
    return umum.hex()


def periksa_berkas(path, ranah, umum_tepercaya=None):
    """Periksa `<path>.segel`. Kembali (ok, kunci_hex, alasan)."""
    try:
        with open(path, "rb") as f:
            isi = f.read()
        with open(path + ".segel", encoding="ascii") as f:
            baris = f.read().split()
    except OSError as e:
        return False, "", f"tidak bisa membaca: {e}"
    if len(baris) != 8 or baris[0] != "sanagi-tanda" or baris[1] != "1" \
       or baris[2] != "ranah" or baris[4] != "kunci" or baris[6] != "tanda":
        return False, "", "format segel salah"
    if baris[3] != ranah:
        return False, "", f"ranah salah (file {baris[3]}, diminta {ranah})"
    kunci, tanda = baris[5], baris[7]
    if umum_tepercaya is not None and kunci not in umum_tepercaya:
        return False, kunci, "kunci tidak tepercaya"
    try:
        ok = cek_tanda(bytes.fromhex(kunci), _pesan(ranah, isi), bytes.fromhex(tanda))
    except ValueError:
        return False, kunci, "format heksa salah"
    return (ok, kunci, "" if ok else "tanda tangan tidak cocok (isi diubah / tanda palsu)")
