"""Obračun iznosa rezervacija – spora i brza verzija.

Spora verzija je ista logika kao u mini projektu 3 (endpoint /cijena),
samo primijenjena na veliki broj rezervacija u Python petlji.
Brza verzija radi isti račun vektorizovano u NumPy-ju.
"""

import numpy as np

TARIFE = {"standardna": 1.0, "sezonska": 1.3, "promotivna": 0.8}
NAZIVI_TARIFA = list(TARIFE)


def obracun_sporo(rezervacije: list[dict]) -> list[float]:
    """Za svaku rezervaciju (dict) vraća iznos, red po red u Python petlji.

    Zaokruživanje je tek na kraju (na ukupnim iznosima), ne po redu – vidi README.
    """
    iznosi = []
    for r in rezervacije:
        kljuc = r["tarifa"].strip().lower()
        if kljuc not in TARIFE:
            raise ValueError(f"Nepoznata tarifa: {r['tarifa']}")
        iznos = r["noci"] * r["cijena_noci"] * TARIFE[kljuc] * (1 - r["popust"])
        iznosi.append(iznos)
    return iznosi


def ukupno_po_tarifi_sporo(rezervacije: list[dict]) -> dict[str, float]:
    """Zbir iznosa po tarifi, takođe u petlji."""
    ukupno = {naziv: 0.0 for naziv in TARIFE}
    for r, iznos in zip(rezervacije, obracun_sporo(rezervacije)):
        ukupno[r["tarifa"].strip().lower()] += iznos
    return {k: round(v, 2) for k, v in ukupno.items()}


def obracun_brzo(
    noci: np.ndarray, cijena_noci: np.ndarray, popust: np.ndarray, tarifa_id: np.ndarray
) -> np.ndarray:
    """Isti račun, ali nad cijelim nizovima odjednom (vektorizacija).

    tarifa_id je niz cijelih brojeva: 0 = standardna, 1 = sezonska, 2 = promotivna.
    """
    faktori = np.array([TARIFE[n] for n in NAZIVI_TARIFA])
    if tarifa_id.min() < 0 or tarifa_id.max() >= len(faktori):
        raise ValueError("Nepoznata tarifa u podacima")
    iznosi = noci * cijena_noci * faktori[tarifa_id] * (1 - popust)
    return iznosi


def ukupno_po_tarifi_brzo(
    iznosi: np.ndarray, tarifa_id: np.ndarray
) -> dict[str, float]:
    """Zbir po tarifi bez petlje: np.bincount sabira iznose po indeksu tarife."""
    zbirovi = np.bincount(tarifa_id, weights=iznosi, minlength=len(NAZIVI_TARIFA))
    return {naziv: round(float(z), 2) for naziv, z in zip(NAZIVI_TARIFA, zbirovi)}
