"""Operasi aritmetika untuk demonstrasi Diffie-Hellman dan ElGamal."""


def pangkat_modular(basis: int, eksponen: int, modulus: int) -> int:
    """Hitung basis^eksponen mod modulus dengan square-and-multiply.

    Baca bit eksponen dari kanan melalui sisa bagi 2 dan kalikan hasil dengan
    basis saat bitnya 1. Kuadratkan basis untuk bit berikutnya dan gunakan
    operator % setelah setiap perkalian agar nilainya tetap kecil.
    """
    if eksponen < 0 or modulus < 2:
        raise ValueError("Pangkat modular memerlukan eksponen >= 0 dan modulus >= 2.")

    hasil = 1
    basis %= modulus
    while eksponen > 0:
        if eksponen % 2 == 1:
            hasil = (hasil * basis) % modulus
        basis = (basis * basis) % modulus
        eksponen //= 2
    return hasil


def bilangan_prima(angka: int) -> bool:
    """Periksa apakah angka merupakan bilangan prima.

    Tangani angka di bawah 2 dan bilangan genap lebih dulu, lalu uji pembagi
    ganjil hingga akar kuadrat angka. Jika angka komposit, setidaknya satu
    dari dua faktor nontrivialnya berada pada batas itu atau di bawahnya.
    """
    if angka < 2:
        return False
    if angka % 2 == 0:
        return angka == 2

    pembagi = 3
    while pembagi * pembagi <= angka:
        if angka % pembagi == 0:
            return False
        pembagi += 2
    return True


def faktor_prima(angka: int) -> list[int]:
    """Ambil faktor-faktor prima unik dari sebuah bilangan bulat positif.

    Catat setiap faktor sekali, lalu bagi angka berulang kali dengan faktor itu
    selama pembagiannya habis.
    Dalam uji akar primitif, fungsi ini dipakai untuk memfaktorkan prima - 1.
    """
    faktor = []
    pembagi = 2
    while pembagi * pembagi <= angka:
        if angka % pembagi == 0:
            faktor.append(pembagi)
            while angka % pembagi == 0:
                angka //= pembagi
        pembagi += 1
    if angka > 1:
        faktor.append(angka)
    return faktor


def akar_primitif(g: int, prima: int) -> bool:
    """Uji apakah g menghasilkan semua residu bukan nol modulo prima.

    Untuk setiap faktor prima q dari prima - 1, cek g^((prima - 1)/q).
    Jika salah satunya bernilai 1 modulo prima, siklus g terlalu pendek.
    """
    if not 1 <= g < prima:
        return False

    orde = prima - 1
    for q in faktor_prima(orde):
        if pangkat_modular(g, orde // q, prima) == 1:
            return False
    return True
