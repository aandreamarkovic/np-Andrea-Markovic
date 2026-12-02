"""Korak 2 – poređenje spore i brze verzije.

Za više veličina skupa mjeri vrijeme obje verzije, provjerava da je rezultat isti
i upisuje tabelu (rezultati/ubrzanje.csv) i grafik (rezultati/ubrzanje.png).

Pokretanje:  python mjerenje.py
"""

import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from obracun import (
    obracun_brzo,
    obracun_sporo,
    ukupno_po_tarifi_brzo,
    ukupno_po_tarifi_sporo,
)
from podaci import napravi_nizove, nizovi_u_listu

VELICINE = [10_000, 100_000, 1_000_000]
PONAVLJANJA = 3


def izmjeri(funkcija, *args) -> float:
    """Najbolje od PONAVLJANJA mjerenja, u sekundama."""
    najbolje = float("inf")
    for _ in range(PONAVLJANJA):
        t0 = time.perf_counter()
        funkcija(*args)
        najbolje = min(najbolje, time.perf_counter() - t0)
    return najbolje


def main() -> None:
    plt.switch_backend("Agg")
    redovi = []
    for n in VELICINE:
        nizovi = napravi_nizove(n)
        lista = nizovi_u_listu(nizovi)

        t_sporo = izmjeri(ukupno_po_tarifi_sporo, lista)
        t_brzo = izmjeri(
            lambda nz=nizovi: ukupno_po_tarifi_brzo(
                obracun_brzo(
                    nz["noci"], nz["cijena_noci"], nz["popust"], nz["tarifa_id"]
                ),
                nz["tarifa_id"],
            )
        )

    
        iznosi_sporo = np.array(obracun_sporo(lista))
        iznosi_brzo = obracun_brzo(
            nizovi["noci"], nizovi["cijena_noci"], nizovi["popust"], nizovi["tarifa_id"]
        )
        assert np.allclose(iznosi_sporo, iznosi_brzo, rtol=1e-9), (
            "Rezultati se razlikuju!"
        )
        po_tarifi_sporo = ukupno_po_tarifi_sporo(lista)
        po_tarifi_brzo = ukupno_po_tarifi_brzo(iznosi_brzo, nizovi["tarifa_id"])
        for k in po_tarifi_sporo:
            assert abs(po_tarifi_sporo[k] - po_tarifi_brzo[k]) < 0.01, k

        redovi.append(
            {
                "redova": n,
                "sporo_s": round(t_sporo, 4),
                "numpy_s": round(t_brzo, 4),
                "ubrzanje": round(t_sporo / t_brzo, 1),
            }
        )
        print(
            f"{n:>9,} redova: sporo {t_sporo:.4f} s, NumPy {t_brzo:.4f} s, ubrzanje {t_sporo / t_brzo:.1f}x"
        )

    Path("rezultati").mkdir(exist_ok=True)
    tabela = pd.DataFrame(redovi)
    tabela.to_csv("rezultati/ubrzanje.csv", index=False)

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(tabela["redova"], tabela["sporo_s"], "o-", label="Python petlja")
    ax.plot(tabela["redova"], tabela["numpy_s"], "s-", label="NumPy")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("broj rezervacija")
    ax.set_ylabel("vrijeme (s)")
    ax.set_title("Obračun iznosa: petlja vs NumPy")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig("rezultati/ubrzanje.png", dpi=120)
    print("Sačuvano: rezultati/ubrzanje.csv i rezultati/ubrzanje.png")


if __name__ == "__main__":
    main()
