"""Korak 3 – skaliranje na veći skup podataka pomoću Dask-a.

Isti obračun (iznos po rezervaciji, pa prosjek i zbir po tarifi) nad svim Parquet
fajlovima u folderu podaci/:
  1) pandas – sve učita u memoriju i izračuna (osnova za poređenje)
  2) Dask – lokalni klaster sa 1, 2 i 4 radnika

Rezultat: rezultati/dask.csv, rezultati/dask.png i procjena po Amdahlovom zakonu.

Pokretanje:  python podaci.py   (jednom, pravi fajlove)
             python dask_skaliranje.py
"""

import glob
import time
from pathlib import Path

import dask.dataframe as dd
import matplotlib.pyplot as plt
import pandas as pd
from dask.distributed import Client, LocalCluster

from obracun import TARIFE

FAJLOVI = "podaci/*.parquet"
RADNICI = [1, 2, 4]


def dodaj_iznos(df):
    """Radi i za pandas i za Dask DataFrame – ista vektorska formula kao u obracun.py."""
    faktor = (
        df["tarifa"].map(TARIFE, meta=("tarifa", "f8"))
        if hasattr(df, "npartitions")
        else df["tarifa"].map(TARIFE)
    )
    return df.assign(iznos=df["noci"] * df["cijena_noci"] * faktor * (1 - df["popust"]))


def pandas_verzija() -> tuple[pd.DataFrame, float]:
    t0 = time.perf_counter()
    df = pd.concat(
        (pd.read_parquet(f) for f in sorted(glob.glob(FAJLOVI))), ignore_index=True
    )
    rez = dodaj_iznos(df).groupby("tarifa")["iznos"].agg(["mean", "sum", "count"])
    return rez, time.perf_counter() - t0


def dask_verzija(n_workers: int) -> tuple[pd.DataFrame, float]:
    cluster = LocalCluster(
        n_workers=n_workers,
        threads_per_worker=1,
        processes=True,
        dashboard_address=":0",
    )
    client = Client(cluster)
    try:
        t0 = time.perf_counter()
        df = dd.read_parquet(FAJLOVI)
        rez = (
            dodaj_iznos(df)
            .groupby("tarifa")["iznos"]
            .agg(["mean", "sum", "count"])
            .compute()
        )
        trajanje = time.perf_counter() - t0
    finally:
        client.close()
        cluster.close()
    return rez, trajanje


def amdahl_p(ubrzanje: float, n: int) -> float:
    """Iz izmjerenog ubrzanja S na n radnika procijeni paralelizabilan dio p."""
    return (1 - 1 / ubrzanje) / (1 - 1 / n)


def main() -> None:
    plt.switch_backend("Agg")
    broj_fajlova = len(glob.glob(FAJLOVI))
    if broj_fajlova == 0:
        raise SystemExit("Nema podataka – prvo pokreni: python podaci.py")

    rez_pandas, t_pandas = pandas_verzija()
    print(
        f"pandas ({broj_fajlova} fajlova, {int(rez_pandas['count'].sum()):,} redova): {t_pandas:.2f} s"
    )

    redovi = [
        {
            "verzija": "pandas",
            "radnici": 1,
            "vrijeme_s": round(t_pandas, 2),
            "ubrzanje": 1.0,
        }
    ]
    t_dask_1 = None
    for n in RADNICI:
        rez_dask, t_dask = dask_verzija(n)
        pd.testing.assert_frame_equal(
            rez_pandas.sort_index(),
            rez_dask.sort_index(),
            check_exact=False,
            rtol=1e-6,
            check_dtype=False,
            check_index_type=False,
        )
        if t_dask_1 is None:
            t_dask_1 = t_dask
        redovi.append(
            {
                "verzija": f"dask {n} radnik(a)",
                "radnici": n,
                "vrijeme_s": round(t_dask, 2),
                "ubrzanje": round(t_pandas / t_dask, 2),
            }
        )
        print(
            f"dask {n} radnik(a): {t_dask:.2f} s  (u odnosu na pandas {t_pandas / t_dask:.2f}x)"
        )

    Path("rezultati").mkdir(exist_ok=True)
    tabela = pd.DataFrame(redovi)
    tabela.to_csv("rezultati/dask.csv", index=False)

    # Amdahl: ubrzanje Dask-a sa 4 radnika u odnosu na Dask sa 1 radnikom
    t4 = tabela.loc[tabela["radnici"] == RADNICI[-1], "vrijeme_s"].iloc[-1]
    s = t_dask_1 / t4
    p = amdahl_p(s, RADNICI[-1])
    linije = [
        f"Dask 1 radnik: {t_dask_1:.2f} s, Dask {RADNICI[-1]} radnika: {t4:.2f} s, ubrzanje S = {s:.2f}"
    ]
    if s > 1:
        linije.append(
            f"Amdahl: p = (1 - 1/S) / (1 - 1/n) = {p:.2f} -> paralelizabilan dio oko {p * 100:.0f} %"
        )
        linije.append(f"Maksimalno teorijsko ubrzanje 1/(1-p) = {1 / (1 - p):.1f}x")
    else:
        linije.append(
            "Nema ubrzanja sa vise radnika - rezijski troskovi su veci od dobiti."
        )
    Path("rezultati/amdahl.txt").write_text("\n".join(linije) + "\n", encoding="utf-8")
    print("\n".join(linije))

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(
        tabela["verzija"],
        tabela["vrijeme_s"],
        color=["gray"] + ["tab:blue"] * len(RADNICI),
    )
    for i, v in enumerate(tabela["vrijeme_s"]):
        ax.text(i, v, f"{v:.1f}s", ha="center", va="bottom")
    ax.set_ylabel("vrijeme (s)")
    ax.set_title(
        f"Prosjek/zbir po tarifi nad {int(rez_pandas['count'].sum()):,} redova"
    )
    fig.tight_layout()
    fig.savefig("rezultati/dask.png", dpi=120)
    print("Sačuvano: rezultati/dask.csv, rezultati/dask.png, rezultati/amdahl.txt")


if __name__ == "__main__":
    main()
