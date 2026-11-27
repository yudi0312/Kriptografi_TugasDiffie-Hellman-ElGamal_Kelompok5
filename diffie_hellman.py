"""Demonstrasi pertukaran kunci Diffie-Hellman dari slide 10-11."""

import argparse
from secrets import randbelow

from aritmetika_modular import akar_primitif, bilangan_prima, pangkat_modular


def baca_bilangan(nama: str, keterangan: str = "", *, kosong_acak: bool = False) -> int | None:
    """Baca bilangan bulat dari terminal dan sebut nama input jika formatnya salah.

    Jika kolom nilai privat sengaja dikosongkan, kembalikan None agar
    pilih_privat mengambil nilai acak.
    """
    nilai = input(f"{nama}{keterangan} = ").strip()
    if not nilai and kosong_acak:
        return None
    try:
        return int(nilai)
    except ValueError:
        raise ValueError(f"{nama} harus berupa bilangan bulat.") from None


def parameter_publik(n: int, g: int) -> None:
    """Tahap [1]. Pastikan n adalah bilangan prima minimal 3 dan g adalah akar primitifnya.

    Alice dan Bob memakai n dan g yang sama untuk semua perpangkatan modular.
    """
    if n < 3 or not bilangan_prima(n):
        raise ValueError("n harus berupa bilangan prima >= 3.")
    if not akar_primitif(g, n):
        raise ValueError(f"g harus merupakan akar primitif modulo n = {n}.")
    print(f"[1] Parameter publik: n = {n} (prima), g = {g} (akar primitif modulo {n}).")


def pilih_privat(nama: str, nilai: int | None, n: int) -> int:
    """Tahap [2]. Ambil nilai privat x milik Alice atau y milik Bob.

    Pakai nilai masukan atau pilih secara acak dari 1 sampai n - 2. Nilai
    privat muncul di terminal untuk menjelaskan simulasi.
    """
    if nilai is None:
        nilai = 1 + randbelow(n - 2)
    if not 1 <= nilai <= n - 2:
        raise ValueError(f"{nama} harus berada pada rentang 1 sampai {n - 2}.")
    print(f"    {nama} = {nilai}")
    return nilai


def tukar_nilai_publik(g: int, x: int, y: int, n: int) -> tuple[int, int]:
    """Tahap [3]. Hitung X = g^x mod n untuk Alice dan Y = g^y mod n untuk Bob.

    Panah di terminal menyimulasikan Alice mengirim X dan Bob mengirim Y.
    """
    publik_alice = pangkat_modular(g, x, n)
    publik_bob = pangkat_modular(g, y, n)
    print("[3] Hitung dan tukarkan nilai publik")
    print(f"    Alice -> Bob: X = g^x mod n = {g}^{x} mod {n} = {publik_alice}")
    print(f"    Bob -> Alice: Y = g^y mod n = {g}^{y} mod {n} = {publik_bob}")
    return publik_alice, publik_bob


def hitung_kunci_bersama(publik_alice: int, publik_bob: int, x: int, y: int, n: int) -> None:
    """Tahap [4]. Alice menghitung Y^x mod n dan Bob menghitung X^y mod n.

    Keduanya setara dengan g^(x*y) mod n karena x*y = y*x. Pada contoh PPT,
    dua perhitungan terpisah ini sama-sama menghasilkan 79.
    """
    kunci_alice = pangkat_modular(publik_bob, x, n)
    kunci_bob = pangkat_modular(publik_alice, y, n)
    print("[4] Hitung kunci bersama pada kedua sisi")
    print(f"    Alice: K  = Y^x mod n = {publik_bob}^{x} mod {n} = {kunci_alice}")
    print(f"    Bob:   K' = X^y mod n = {publik_alice}^{y} mod {n} = {kunci_bob}")
    if kunci_alice == kunci_bob:
        print(f"    Verifikasi: K = K' = {kunci_alice}")
    else:
        print("    Verifikasi gagal: kunci Alice dan Bob berbeda.")


def jalankan(interaktif: bool) -> None:
    """Jalankan tahap [1] sampai [4] sesuai urutan keluaran di terminal.

    Ambil parameter dari contoh PPT atau dari terminal jika mode interaktif aktif.
    """
    print("Diffie-Hellman | " + ("Input sendiri" if interaktif else "Contoh PPT slide 11"))
    if interaktif:
        n = baca_bilangan("n", " (bilangan prima)")
        g = baca_bilangan("g", " (akar primitif)")
    else:
        n, g = 251, 6
    parameter_publik(n, g)

    print("[2] Pilih nilai privat untuk Alice dan Bob")
    if interaktif:
        petunjuk = f" (1..{n - 2}, kosong untuk acak)"
        x = baca_bilangan("x", petunjuk, kosong_acak=True)
        y = baca_bilangan("y", petunjuk, kosong_acak=True)
    else:
        x, y = 124, 158
    x = pilih_privat("x", x, n)
    y = pilih_privat("y", y, n)

    publik_alice, publik_bob = tukar_nilai_publik(g, x, y, n)
    hitung_kunci_bersama(publik_alice, publik_bob, x, y, n)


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
