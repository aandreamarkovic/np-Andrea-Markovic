"""Pravljenje probnih rezervacija.

- napravi_nizove: nasumične rezervacije kao NumPy nizovi (ulaz za brzu verziju)
- nizovi_u_listu: isti podaci kao lista dict-ova (ulaz za sporu verziju)
- napravi_parquet: više Parquet fajlova sa istim kolonama (ulaz za Dask dio)
"""

from pathlib import Path

import numpy as np
import pandas as pd

from obracun import NAZIVI_TARIFA

SEED = 42


def napravi_nizove(n: int, seed: int = SEED) -> dict[str, np.ndarray]:
    """Nasumične rezervacije kao NumPy nizovi, uvijek iste zbog seed-a."""
    rng = np.random.default_rng(seed)
    return {
        "noci": rng.integers(1, 31, size=n),
        "cijena_noci": np.round(rng.uniform(20.0, 300.0, size=n), 2),
        "popust": rng.choice([0.0, 0.05, 0.1, 0.2], size=n),
        "tarifa_id": rng.integers(0, len(NAZIVI_TARIFA), size=n),
    }


def nizovi_u_listu(nizovi: dict[str, np.ndarray]) -> list[dict]:
    """Isti podaci kao lista dict-ova – ulaz za sporu verziju."""
    return [
        {
            "noci": int(n),
            "cijena_noci": float(c),
            "popust": float(p),
            "tarifa": NAZIVI_TARIFA[int(t)],
        }
        for n, c, p, t in zip(
            nizovi["noci"], nizovi["cijena_noci"], nizovi["popust"], nizovi["tarifa_id"]
        )
    ]


def napravi_parquet(folder: str, broj_fajlova: int, redova_po_fajlu: int) -> list[Path]:
    """Upiše broj_fajlova Parquet fajlova; svaki ima drugi seed da podaci ne budu isti."""
    putanja = Path(folder)
    putanja.mkdir(parents=True, exist_ok=True)
    fajlovi = []
    for i in range(broj_fajlova):
        nizovi = napravi_nizove(redova_po_fajlu, seed=SEED + i)
        df = pd.DataFrame(
            {
                "tarifa": np.array(NAZIVI_TARIFA)[nizovi["tarifa_id"]],
                "noci": nizovi["noci"],
                "cijena_noci": nizovi["cijena_noci"],
                "popust": nizovi["popust"],
            }
        )
        fajl = putanja / f"rezervacije_{i:02d}.parquet"
        df.to_parquet(fajl, index=False)
        fajlovi.append(fajl)
    return fajlovi


if __name__ == "__main__":
    fajlovi = napravi_parquet("podaci", broj_fajlova=8, redova_po_fajlu=500_000)
    print(f"Napravljeno {len(fajlovi)} fajlova u folderu podaci/")
