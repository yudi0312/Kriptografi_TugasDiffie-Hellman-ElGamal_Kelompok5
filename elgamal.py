"""Demonstrasi enkripsi dan dekripsi ElGamal dari slide 13-20."""

import argparse
from secrets import randbelow

from aritmetika_modular import akar_primitif, bilangan_prima, pangkat_modular


def baca_bilangan(nama: str, keterangan: str = "", *, kosong_acak: bool = False) -> int | None:
    """Baca bilangan bulat dari terminal dan sebut nama input jika formatnya salah.

    Kolom x dan k dapat dikosongkan untuk mengembalikan None, yang menandai
    bahwa eksponen harus dipilih secara acak.
    """
    nilai = input(f"{nama}{keterangan} = ").strip()
    if not nilai and kosong_acak:
        return None
    try:
        return int(nilai)
    except ValueError:
        raise ValueError(f"{nama} harus berupa bilangan bulat.") from None


def parameter_publik(p: int, g: int) -> None:
    """Tahap [1]. Pastikan p adalah bilangan prima minimal 5 dan g adalah akar primitifnya.

    Batas p memastikan rentang eksponen 2 sampai p - 2 memiliki pilihan.
    """
    if p < 5 or not bilangan_prima(p):
        raise ValueError("p harus berupa bilangan prima >= 5 agar tersedia nilai x dan k.")
    if not akar_primitif(g, p):
        raise ValueError(f"g harus merupakan akar primitif modulo p = {p}.")
    print(f"[1] Parameter publik: p = {p} (prima), g = {g} (akar primitif modulo {p}).")


def pilih_eksponen(nama: str, nilai: int | None, p: int) -> int:
    """Ambil eksponen dari masukan atau pilih secara acak pada rentang 2 sampai p - 2.

    Fungsi ini dipakai untuk x, kunci privat Alice, dan k, eksponen sementara
    yang Bob gunakan untuk mengenkripsi satu blok.
    """
    if nilai is None:
        nilai = 2 + randbelow(p - 3)
    if not 1 < nilai < p - 1:
        raise ValueError(f"{nama} harus berada pada rentang 2 sampai {p - 2}.")
    return nilai


def bangkitkan_kunci(g: int, x: int | None, p: int) -> tuple[int, int]:
    """Tahap [2]. Pilih x dan hitung komponen publik y = g^x mod p.

    Bob memakai kunci publik (y, g, p) untuk enkripsi. Alice memakai x
    sebagai kunci privat saat dekripsi.
    """
    x = pilih_eksponen("x", x, p)
    y = pangkat_modular(g, x, p)
    print(f"    Kunci privat Alice: x = {x}")
    print(f"    Komponen publik: y = g^x mod p = {g}^{x} mod {p} = {y}")
    print(f"    Kunci publik Alice (y, g, p) = ({y}, {g}, {p})")
    return x, y


def kodekan_teks(teks: str) -> list[str]:
    """Tahap [3]. Ubah huruf kapital A-Z menjadi kode dua digit dari 00 sampai 25.

    Kelompokkan dua huruf per blok, sehingga HALO menjadi 0700 dan 1114.
    Blok disimpan sebagai teks agar nol di depan tetap terbaca.
    """
    kode = "".join(f"{ord(huruf) - ord('A'):02d}" for huruf in teks)
    return [kode[i:i + 4] for i in range(0, len(kode), 4)]


def pulihkan_teks(blok: list[str]) -> str:
    """Gabungkan blok hasil dekripsi, lalu ubah setiap dua digit menjadi huruf.

    Blok 0700 memberi 07 dan 00 untuk H dan A, sedangkan 1114 memberi L dan O.
    """
    kode = "".join(blok)
    return "".join(chr(ord("A") + int(kode[i:i + 2])) for i in range(0, len(kode), 2))


def enkripsi_blok(m: int, g: int, y: int, k: int | None, p: int) -> tuple[int, int]:
    """Tahap [4]. Bob memeriksa bahwa angka pesan m berada dalam rentang 0 sampai p - 1.

    Dengan eksponen sementara k, Bob menghitung a = g^k mod p dan
    b = (y^k * m) mod p. Pasangan (a, b) adalah cipherteks untuk satu blok.
    """
    if not 0 <= m < p:
        raise ValueError(f"m harus berada pada rentang 0 sampai {p - 1}.")
    k = pilih_eksponen("k", k, p)
    a = pangkat_modular(g, k, p)
    faktor = pangkat_modular(y, k, p)
    b = (faktor * m) % p
    print(f"    Eksponen sementara Bob: k = {k}")
    print(f"    a = g^k mod p = {g}^{k} mod {p} = {a}")
    print(f"    y^k mod p = {y}^{k} mod {p} = {faktor}")
    print(f"    b = (y^k * m) mod p = ({faktor} * {m}) mod {p} = {b}")
    print(f"    Cipherteks yang dikirim Bob: (a, b) = ({a}, {b})")
    return a, b


def dekripsi_blok(a: int, b: int, x: int, p: int) -> int:
    """Tahap [5]. Alice memakai x karena a^x mod p sama dengan faktor y^k mod p.

    Teorema Kecil Fermat memberi invers faktor itu lewat a^(p - 1 - x) mod p.
    Kalikan b dengan invers tersebut dan ambil sisa modulo p untuk memulihkan m.
    """
    eksponen = p - 1 - x
    invers = pangkat_modular(a, eksponen, p)
    m = (b * invers) % p
    print(f"    (a^x)^-1 mod p = a^(p-1-x) mod p = {a}^{eksponen} mod {p} = {invers}")
    print(f"    m = (b * invers) mod p = ({b} * {invers}) mod {p} = {m}")
    return m


def jalankan(interaktif: bool) -> None:
    """Urutkan tahap [1] sampai [5] untuk contoh HALO atau satu blok numerik.

    Setelah dekripsi, zfill mengisi nol di depan sampai lebar blok semula,
    sehingga nilai 700 kembali ditampilkan sebagai 0700 pada contoh PPT.
    """
    print("ElGamal | " + ("Input sendiri" if interaktif else "Contoh PPT slide 15-20"))
    if interaktif:
        p = baca_bilangan("p", " (bilangan prima)")
        g = baca_bilangan("g", " (akar primitif)")
    else:
        p, g = 2273, 3
    parameter_publik(p, g)

    print("[2] Bangkitkan kunci Alice")
    petunjuk = f" (2..{p - 2}, kosong untuk acak)"
    pilihan_x = baca_bilangan("x", petunjuk, kosong_acak=True) if interaktif else 243
    x, y = bangkitkan_kunci(g, pilihan_x, p)

    print("[3] Siapkan plainteks")
    if interaktif:
        m = baca_bilangan("m", f" (0..{p - 1})")
        blok = [str(m)]
        pilihan_k = [baca_bilangan("k", petunjuk, kosong_acak=True)]
    else:
        teks = "HALO"
        blok = kodekan_teks(teks)
        pilihan_k = [1463, 2001]
        print(f"    {teks} -> {''.join(blok)} (A=00, B=01, ..., Z=25)")
        print(f"    Blok: {', '.join(blok)}")

    print("[4] Enkripsi setiap blok dan kirim cipherteks ke Alice")
    cipherteks = []
    for i, (isi, k) in enumerate(zip(blok, pilihan_k), start=1):
        print(f"  Blok {i}: m = {isi}")
        cipherteks.append(enkripsi_blok(int(isi), g, y, k, p))

    print("[5] Dekripsi setiap blok dengan kunci privat Alice")
    hasil = []
    for i, ((a, b), isi) in enumerate(zip(cipherteks, blok), start=1):
        print(f"  Blok {i}: (a, b) = ({a}, {b})")
        m_pulih = dekripsi_blok(a, b, x, p)
        hasil.append(str(m_pulih).zfill(len(isi)))
        print(f"    Blok pulih: {hasil[-1]}")

    if not interaktif:
        print(f"    Rekonstruksi teks: {''.join(hasil)} -> {pulihkan_teks(hasil)}")
    cocok = "cocok" if hasil == blok else "berbeda"
    print(f"    Verifikasi: hasil dekripsi {cocok} dengan plainteks awal.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interactive", action="store_true", help="Masukkan parameter sendiri.")
    args = parser.parse_args()
    try:
        jalankan(args.interactive)
    except ValueError as galat:
        parser.exit(2, f"Input tidak valid: {galat}\n")
    except EOFError:
        parser.exit(2, "Input berakhir sebelum semua nilai terisi.\n")
