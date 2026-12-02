import numpy as np
import pytest

from obracun import (
    obracun_brzo,
    obracun_sporo,
    ukupno_po_tarifi_brzo,
    ukupno_po_tarifi_sporo,
)
from podaci import napravi_nizove, nizovi_u_listu


def test_jedna_rezervacija_sporo():
    r = [{"noci": 2, "cijena_noci": 50.0, "popust": 0.1, "tarifa": "sezonska"}]
    assert obracun_sporo(r) == [117.0]  # 2 * 50 * 1.3 * 0.9


def test_jedna_rezervacija_brzo():
    iznos = obracun_brzo(
        np.array([2]), np.array([50.0]), np.array([0.1]), np.array([1])
    )
    assert iznos[0] == pytest.approx(117.0)


def test_sporo_i_brzo_isti_rezultat():
    nizovi = napravi_nizove(5_000)
    sporo = np.array(obracun_sporo(nizovi_u_listu(nizovi)))
    brzo = obracun_brzo(
        nizovi["noci"], nizovi["cijena_noci"], nizovi["popust"], nizovi["tarifa_id"]
    )
    assert np.allclose(sporo, brzo, rtol=1e-9)


def test_ukupno_po_tarifi_isto():
    nizovi = napravi_nizove(5_000)
    sporo = ukupno_po_tarifi_sporo(nizovi_u_listu(nizovi))
    brzo = ukupno_po_tarifi_brzo(
        obracun_brzo(
            nizovi["noci"], nizovi["cijena_noci"], nizovi["popust"], nizovi["tarifa_id"]
        ),
        nizovi["tarifa_id"],
    )
    assert sporo.keys() == brzo.keys()
    for k in sporo:
        assert sporo[k] == pytest.approx(brzo[k], abs=0.01)


def test_nepoznata_tarifa_sporo():
    with pytest.raises(ValueError):
        obracun_sporo(
            [{"noci": 1, "cijena_noci": 10.0, "popust": 0.0, "tarifa": "vikend"}]
        )


def test_nepoznata_tarifa_brzo():
    with pytest.raises(ValueError):
        obracun_brzo(np.array([1]), np.array([10.0]), np.array([0.0]), np.array([7]))


def test_podaci_isti_uz_seed():
    a = napravi_nizove(100)
    b = napravi_nizove(100)
    assert np.array_equal(a["cijena_noci"], b["cijena_noci"])
