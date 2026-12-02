"""Korak 1 – mjerenje i profilisanje spore verzije.

Pokretanje:  python profilisanje.py
Ispis ide i na ekran i u rezultati/profil.txt
"""

import cProfile
import pstats
import timeit
from pathlib import Path

from obracun import ukupno_po_tarifi_sporo
from podaci import napravi_nizove, nizovi_u_listu

N = 1_000_000


def main() -> None:
    rezervacije = nizovi_u_listu(napravi_nizove(N))
    linije = []

    # 1) koliko traje
    t = timeit.timeit(lambda: ukupno_po_tarifi_sporo(rezervacije), number=3) / 3
    linije.append(f"ukupno_po_tarifi_sporo za {N:,} rezervacija: {t:.3f} s po pozivu")

    # 2) gdje se troši vrijeme
    with cProfile.Profile() as pr:
        ukupno_po_tarifi_sporo(rezervacije)
    stats = pstats.Stats(pr).sort_stats("cumulative")

    Path("rezultati").mkdir(exist_ok=True)
    with open("rezultati/profil.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(linije) + "\n\n")
        stats.stream = f
        stats.print_stats(10)

    print("\n".join(linije))
    stats.stream = None
    stats.print_stats(10)
    print("Sačuvano u rezultati/profil.txt")


if __name__ == "__main__":
    main()
